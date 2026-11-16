"""Pacote oficial de posição acionária: precisão e associação documental."""
import io
import unittest
import zipfile
from pathlib import Path

from fcf.cvm_capital import parse_native_capital, parse_official_pdf_capital


EXPECTED = {'cnpj':'12345678000190','cvm':'123456','document_id':'162000',
            'type':'ITR','reference':'2026-09-30','version':'1'}
XML = '''<XmlInformacoesTrimestraisFinanceiras>
<DadosEmpresa><CodigoCvm>123456</CodigoCvm><RazaoSocialEmpresa>Exemplo S.A.</RazaoSocialEmpresa><CnpjEmpresa>12345678000190</CnpjEmpresa></DadosEmpresa>
<Documento><TipoDocumento>3</TipoDocumento><VersaoDocumento>1</VersaoDocumento></Documento>
<Formulario><DataReferencia>30/09/2026</DataReferencia><EscalaQtdAcoes>1</EscalaQtdAcoes><ComposicaoCapital>
<CaptalIntegralizado><Ordinarias>9007199254740993</Ordinarias><Preferenciais>0</Preferenciais><QtdeTotalAcoes>9007199254740993</QtdeTotalAcoes></CaptalIntegralizado>
<Tesouraria><Ordinarias>3</Ordinarias><Preferenciais>0</Preferenciais><QtdeTotalAcoes>3</QtdeTotalAcoes></Tesouraria>
</ComposicaoCapital></Formulario></XmlInformacoesTrimestraisFinanceiras>'''
PDF_TEXT = '''ITR - Informações Trimestrais - 30/09/2026 - Exemplo S.A. Versão : 1
Dados da Empresa / Composição do Capital
Número de Ações Trimestre Atual
(Unidades) 30/09/2026
Do Capital Integralizado
Ordinárias 9.007.199.254.740.993
Preferenciais 0
Total 9.007.199.254.740.993
Em Tesouraria
Ordinárias 3
Preferenciais 0
Total 3'''


def package(xml=XML, xml_name='123456ITR30-09-2026v1.xml', pdf_name='162000_123456_14112026.pdf'):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as archive:
        archive.writestr(xml_name,xml)
        archive.writestr(pdf_name,b'%PDF-1.4 synthetic envelope; extracted composition text supplied by adapter')
    return stream.getvalue()


class NativeCapitalTests(unittest.TestCase):
    def test_position_preserves_exact_integers_beyond_float_precision(self):
        result=parse_native_capital(package(),EXPECTED,PDF_TEXT)
        self.assertEqual(result['issued']['ON'],'9007199254740993')
        self.assertEqual(result['treasury']['ON'],'3')
        self.assertEqual(result['position_date'],'2026-09-30')
        self.assertEqual(result['valid_to'],'2026-09-30')
        self.assertEqual(result['scale'],'1')
        self.assertFalse(result['latest_validity_proven'])

    def test_rejects_wrong_company_document_reference_version_and_member_identity(self):
        for changed in [dict(EXPECTED,cnpj='22345678000190'),dict(EXPECTED,cvm='123455'),
                        dict(EXPECTED,document_id='162001'),dict(EXPECTED,reference='2026-06-30'),
                        dict(EXPECTED,version='2'),dict(EXPECTED,type='DFP')]:
            with self.subTest(changed=changed),self.assertRaises(ValueError):
                parse_native_capital(package(),changed,PDF_TEXT)
        with self.assertRaises(ValueError):
            parse_native_capital(package(xml_name='123455ITR30-09-2026v1.xml'),EXPECTED,PDF_TEXT)

    def test_pdf_unit_values_and_document_must_corroborate_the_xml(self):
        for text in [PDF_TEXT.replace('(Unidades)','(Milhares)'),
                     PDF_TEXT.replace('30/09/2026 - Exemplo','30/06/2026 - Exemplo'),
                     PDF_TEXT.replace('Versão : 1','Versão : 2'),
                     PDF_TEXT.replace('Exemplo S.A.','Outra S.A.'),
                     PDF_TEXT.replace('Ordinárias 3','Ordinárias 4'),
                     PDF_TEXT.replace('Em Tesouraria','Texto sem seção de tesouraria'),None]:
            with self.subTest(text=text),self.assertRaises(ValueError):
                parse_native_capital(package(),EXPECTED,text)

    def test_rejects_consistent_pdf_when_totals_or_treasury_are_financially_impossible(self):
        bad_total_xml=XML.replace('<QtdeTotalAcoes>9007199254740993</QtdeTotalAcoes>','<QtdeTotalAcoes>9007199254740994</QtdeTotalAcoes>')
        bad_total_pdf=PDF_TEXT.replace('Total 9.007.199.254.740.993','Total 9.007.199.254.740.994')
        bad_treasury_xml=XML.replace('<Ordinarias>3</Ordinarias>','<Ordinarias>9007199254740994</Ordinarias>').replace('<QtdeTotalAcoes>3</QtdeTotalAcoes>','<QtdeTotalAcoes>9007199254740994</QtdeTotalAcoes>')
        bad_treasury_pdf=PDF_TEXT.replace('Ordinárias 3','Ordinárias 9.007.199.254.740.994').replace('Total 3','Total 9.007.199.254.740.994')
        for xml,text in [(bad_total_xml,bad_total_pdf),(bad_treasury_xml,bad_treasury_pdf)]:
            with self.subTest(xml=xml),self.assertRaises(ValueError):
                parse_native_capital(package(xml),EXPECTED,text)

    def test_missing_negative_and_duplicate_xml_are_not_silently_accepted(self):
        capital=XML[XML.index('<ComposicaoCapital>'):XML.index('</ComposicaoCapital>')+len('</ComposicaoCapital>')]
        for xml in [XML.replace('<Preferenciais>0</Preferenciais>','<Preferenciais/>'),
                    XML.replace('<Preferenciais>0</Preferenciais>','<Preferenciais>-1</Preferenciais>'),
                    XML.replace('<Preferenciais>0</Preferenciais>','<Preferenciais>0</Preferenciais><Preferenciais>0</Preferenciais>'),
                    XML.replace('</Formulario>','<DataReferencia>30/09/2026</DataReferencia></Formulario>'),
                    XML.replace('</Formulario>',capital+'</Formulario>')]:
            with self.subTest(xml=xml),self.assertRaises(ValueError):
                parse_native_capital(package(xml),EXPECTED,PDF_TEXT)

    def test_html_and_ambiguous_document_identity_return_a_rejection(self):
        with self.assertRaises(ValueError):parse_native_capital(b'<html>HTTP 200: service unavailable</html>',EXPECTED,PDF_TEXT)
        company=XML[XML.index('<DadosEmpresa>'):XML.index('</DadosEmpresa>')+len('</DadosEmpresa>')]
        for xml in [XML.replace('</DadosEmpresa>','</DadosEmpresa>'+company),
                    XML.replace('<DadosEmpresa>','<OutraSecao>').replace('</DadosEmpresa>','</OutraSecao>'),
                    XML.replace('XmlInformacoesTrimestraisFinanceiras','OutroFormato')]:
            with self.subTest(xml=xml),self.assertRaises(ValueError):
                parse_native_capital(package(xml),EXPECTED,PDF_TEXT)

    def test_real_weg_native_position_has_independent_identity_and_provenance(self):
        evidence=Path(__file__).resolve().parents[1]/'docs/evidencias/etapa6/latest'
        expected={'cnpj':'84429695000111','cvm':'005410','document_id':'161774',
                  'type':'ITR','reference':'2026-09-30','version':'1'}
        result=parse_native_capital((evidence/'native/itr_84429695000111_161774_v1.zip').read_bytes(),
                expected,(evidence/'proofs/capital_pdf_84429695000111.txt').read_text(encoding='utf-8'))
        self.assertEqual(result['issued']['ON'],'4197317998')
        self.assertEqual(result['treasury']['ON'],'1488307')
        self.assertEqual(result['treasury']['PN'],'0')
        self.assertEqual(result['source_document'],expected)
        self.assertEqual(result['provenance']['xml_member'],'005410ITR30-09-2026v1.xml')
        self.assertFalse(result['latest_validity_proven'])
        self.assertNotIn('fco',result)

    def test_identity_fields_cannot_be_duplicated_inside_the_document(self):
        for xml in [XML.replace('</CnpjEmpresa>','</CnpjEmpresa><CnpjEmpresa>22345678000190</CnpjEmpresa>'),
                    XML.replace('</CodigoCvm>','</CodigoCvm><CodigoCvm>123455</CodigoCvm>'),
                    XML.replace('</VersaoDocumento>','</VersaoDocumento><VersaoDocumento>2</VersaoDocumento>')]:
            with self.subTest(xml=xml),self.assertRaises(ValueError):parse_native_capital(package(xml),EXPECTED,PDF_TEXT)

    def test_xml_share_scale_must_explicitly_match_the_pdf_units(self):
        for xml in [XML.replace('<EscalaQtdAcoes>1</EscalaQtdAcoes>','<EscalaQtdAcoes>2</EscalaQtdAcoes>'),
                    XML.replace('<EscalaQtdAcoes>1</EscalaQtdAcoes>',''),
                    XML.replace('<EscalaQtdAcoes>1</EscalaQtdAcoes>','<EscalaQtdAcoes>1</EscalaQtdAcoes><EscalaQtdAcoes>1</EscalaQtdAcoes>')]:
            with self.subTest(xml=xml),self.assertRaises(ValueError):parse_native_capital(package(xml),EXPECTED,PDF_TEXT)

    def test_official_pdf_fallback_checks_identity_version_date_units_and_sums(self):
        expected=dict(EXPECTED,name='Exemplo S.A.')
        composition=PDF_TEXT.replace('ITR - Informações Trimestrais - 30/09/2026 - Exemplo S.A. Versão : 1',
                                     'ITR - Informações Trimestrais Ano: 2026 Versão: 1')
        result=parse_official_pdf_capital(b'%PDF-1.4 official fixture',expected,'Exemplo S.A.',composition)
        self.assertEqual(result['issued']['ON'],'9007199254740993')
        self.assertEqual(result['treasury']['PN'],'0')
        self.assertEqual(result['valid_to'],'2026-09-30')
        self.assertFalse(result['latest_validity_proven'])
        for identity,text in [('Outra S.A.',composition),('Exemplo S.A.',composition.replace('Versão: 1','Versão: 2')),
                              ('Exemplo S.A.',composition.replace('(Unidades)','(Mil)')),
                              ('Exemplo S.A.',composition.replace('30/09/2026','30/06/2026')),
                              ('Exemplo S.A.',composition.replace('Total 3','Total 4'))]:
            with self.subTest(identity=identity,text=text),self.assertRaises(ValueError):
                parse_official_pdf_capital(b'%PDF-1.4 official fixture',expected,identity,text)

    def test_native_table_date_and_integer_grouping_cannot_contradict_the_header(self):
        for text in [PDF_TEXT.replace('(Unidades) 30/09/2026','(Unidades) 30/06/2026'),
                     PDF_TEXT.replace('9.007.199.254.740.993','9..007.199.254.740.993')]:
            with self.subTest(text=text),self.assertRaises(ValueError):parse_native_capital(package(),EXPECTED,text)

    def test_real_issuer_pdf_fallback_and_native_eztec_scale_conflict(self):
        evidence=Path(__file__).resolve().parents[1]/'docs/evidencias/etapa6/latest'
        for cnpj,cvm,doc,name,file,issued,treasury in [
            ('16590234000176','022349','162339','AZZAS 2154 S.A.','azzas_itr_3t26.pdf','206489813','4312870'),
            ('90441460000148','022780','162429','UNICASA INDÚSTRIA DE MÓVEIS S.A.','unicasa_itr_3t26.pdf','66086364','0')]:
            expected={'cnpj':cnpj,'cvm':cvm,'document_id':doc,'name':name,'type':'ITR','reference':'2026-09-30','version':'1'}
            result=parse_official_pdf_capital((evidence/'issuer'/file).read_bytes(),expected,
                (evidence/'proofs'/f'identity_pdf_{cnpj}.txt').read_text(encoding='utf-8'),
                (evidence/'proofs'/f'capital_pdf_{cnpj}.txt').read_text(encoding='utf-8'))
            self.assertEqual(result['issued']['ON'],issued);self.assertEqual(result['treasury']['ON'],treasury)
        import json
        meta=json.loads((evidence/'native/meta_08312229000173.json').read_text(encoding='utf-8'))
        expected={'cnpj':'08312229000173','cvm':'020770','document_id':meta['document_id'],'type':'ITR',
                  'reference':'2026-09-30','version':'1'}
        with self.assertRaisesRegex(ValueError,'escala_acoes_xml_nao_unitaria'):
            parse_native_capital((evidence/meta['file']).read_bytes(),expected,
                (evidence/'proofs/capital_pdf_08312229000173_pending.txt').read_text(encoding='utf-8'))


if __name__=='__main__':unittest.main()
