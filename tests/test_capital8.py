"""DFP anual é fonte primária de capital independente do FRE e do numerador."""
import unittest,tempfile,hashlib
from unittest.mock import patch,MagicMock
from pathlib import Path
from fcf.cvm_capital import parse_native_capital,parse_official_pdf_capital
from fcf.capital import collect_document_capital,capital_from_native_document,_native_pdf_composition_text
from fcf.storage import read_json
from test_stage6_capital import XML,PDF_TEXT,package

EXPECTED={'cnpj':'12345678000190','cvm':'123456','document_id':'155000',
          'type':'DFP','reference':'2025-12-31','version':'1','name':'Exemplo S.A.'}
DFP_XML=XML.replace('XmlInformacoesTrimestraisFinanceiras','XmlDemonstracoesFinanceiras').replace('<TipoDocumento>3','<TipoDocumento>4').replace('30/09/2026','31/12/2025')
DFP_TEXT=PDF_TEXT.replace('ITR - Informações Trimestrais','DFP - Demonstrações Financeiras Padronizadas').replace('30/09/2026','31/12/2025')


class AnnualPrimaryCapitalTests(unittest.TestCase):
    def test_default_extractor_finds_the_composition_after_issuer_cover_and_summary(self):
        composition=DFP_TEXT.replace('(Unidades)','(Unidade)')
        pages=[MagicMock() for _ in range(9)]
        for page in pages[:-1]:page.get_textpage.return_value.get_text_range.return_value='Capa e sumário oficial'
        pages[-1].get_textpage.return_value.get_text_range.return_value=composition
        pdf=MagicMock();pdf.__len__.return_value=len(pages);pdf.__getitem__.side_effect=pages.__getitem__
        with patch('pypdfium2.PdfDocument',return_value=pdf):
            value,physical_page=_native_pdf_composition_text(b'%PDF-1.4 primary-fixture')
        self.assertEqual(physical_page,9)
        self.assertEqual(value,composition)

    def test_singular_unit_and_column_heading_preserve_the_explicit_position_date(self):
        text=DFP_TEXT.replace('(Unidades) 31/12/2025','(Unidade)\nÚltimo Exercício Social\n31/12/2025')
        result=parse_official_pdf_capital(b'%PDF-1.4 primary-fixture',EXPECTED,text,text)
        self.assertEqual(result['position_date'],'2025-12-31')
        self.assertEqual(result['issued']['ON'],'9007199254740993')
        invalid=text.replace('(Unidade)\nÚltimo Exercício Social\n31/12/2025','(Unidade)\nÚltimo Exercício Social\n31/12/2024')
        with self.assertRaisesRegex(ValueError,'referencia_pdf_incompativel'):
            parse_official_pdf_capital(b'%PDF-1.4 primary-fixture',EXPECTED,invalid,invalid)

    def test_quarter_column_heading_does_not_turn_the_year_into_the_position(self):
        text=PDF_TEXT.replace('(Unidades) 30/09/2026','(Unidade)\nTrimestre Atual\n30/09/2026')
        expected=dict(EXPECTED,type='ITR',reference='2026-09-30')
        result=parse_official_pdf_capital(b'%PDF-1.4 primary-fixture',expected,text,text)
        self.assertEqual(result['position_date'],'2026-09-30')
        with self.assertRaises(ValueError):
            parse_official_pdf_capital(b'%PDF-1.4 primary-fixture',dict(expected,reference='2026-11-13'),text,text)

    def test_total_preferred_shares_cannot_be_assigned_to_the_only_known_pna_ticker(self):
        xml=DFP_XML.replace('<Preferenciais>0</Preferenciais>','<Preferenciais>7</Preferenciais>',1)
        xml=xml.replace('<QtdeTotalAcoes>9007199254740993</QtdeTotalAcoes>','<QtdeTotalAcoes>9007199254741000</QtdeTotalAcoes>')
        text=DFP_TEXT.replace('Preferenciais 0','Preferenciais 7',1).replace('Total 9.007.199.254.740.993','Total 9.007.199.254.741.000')
        raw=package(xml,'123456DFP31-12-2025v1.xml','155000_123456.pdf')
        annual={'CNPJ_CIA':EXPECTED['cnpj'],'CD_CVM':EXPECTED['cvm'],'ID_DOC':'selected-annual','DT_REFER':'2025-12-31','VERSAO':'1'}
        assets=[{'cnpj':EXPECTED['cnpj'],'cvm':EXPECTED['cvm'],'kind':kind,'class_id':class_id,'ticker':ticker,
                 'valid_from':'2025-01-01','valid_to':'2025-12-31','source':'https://official.test/identity'}
                for kind,class_id,ticker in [('ON','ON','TEST3'),('PN','PNA','TEST5')]]
        with self.assertRaisesRegex(ValueError,'quantidade_agregada_sem_decomposicao_subclasse:PN'):
            capital_from_native_document(raw,EXPECTED,text,[annual],{'assets':assets},'https://official.test/dfp','physical2')

    def test_annual_native_package_with_explicit_units_is_sufficient_without_fre(self):
        raw=package(DFP_XML,'123456DFP31-12-2025v1.xml','155000_123456.pdf')
        result=parse_native_capital(raw,EXPECTED,DFP_TEXT)
        self.assertEqual(result['source_document']['type'],'DFP')
        self.assertEqual(result['issued']['ON'],'9007199254740993')
        self.assertEqual(result['treasury']['ON'],'3')
        self.assertEqual(result['position_date'],'2025-12-31')
        self.assertFalse(result['latest_validity_proven'])

    def test_wrong_type_and_version_do_not_relabel_a_quarter_as_an_annual(self):
        with self.assertRaises(ValueError):parse_native_capital(package(),EXPECTED,DFP_TEXT)
        raw=package(DFP_XML,'123456DFP31-12-2025v1.xml','155000_123456.pdf')
        with self.assertRaises(ValueError):parse_native_capital(raw,dict(EXPECTED,version='2'),DFP_TEXT)

    def test_official_primary_annual_pdf_does_not_require_second_representation(self):
        result=parse_official_pdf_capital(b'%PDF-1.4 primary-fixture',EXPECTED,DFP_TEXT,DFP_TEXT)
        self.assertEqual(result['source_document']['type'],'DFP')
        self.assertEqual(result['issued']['ON'],'9007199254740993')
        self.assertEqual(result['treasury']['ON'],'3')

    def test_thousands_or_mixed_reference_never_become_exact_share_counts(self):
        for invalid in [DFP_TEXT.replace('(Unidades)','(Mil)'),DFP_TEXT.replace('31/12/2025','31/12/2024')]:
            with self.assertRaises(ValueError):parse_official_pdf_capital(b'%PDF-1.4 primary-fixture',EXPECTED,DFP_TEXT,invalid)

    def test_collection_accepts_one_primary_pdf_and_keeps_independent_source_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);p=root/'annual.pdf';raw=b'%PDF-1.4 primary-fixture';p.write_bytes(raw)
            source={'path':str(p),'source':'https://official.test/annual.pdf','sha256':hashlib.sha256(raw).hexdigest(),
                    'format':'official_pdf','expected':EXPECTED}
            annual={'CNPJ_CIA':EXPECTED['cnpj'],'CD_CVM':EXPECTED['cvm'],'ID_DOC':'selected-annual',
                    'DT_REFER':'2025-12-31','VERSAO':'2'}
            bundle={'capital':[],'assets':[{'cnpj':EXPECTED['cnpj'],'cvm':EXPECTED['cvm'],'class_id':'ON','kind':'ON',
                        'ticker':'TEST3','valid_from':'2025-01-01','valid_to':'2025-12-31','source':'https://official.test/identity'}]}
            report=collect_document_capital(root/'output',[source],[annual],bundle,pdf_extractor=lambda _: (DFP_TEXT,1))
            self.assertEqual(report['diagnostics'],[])
            rows=read_json(root/'output/bundle.json')['capital']
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]['document_id'],'selected-annual')
            self.assertEqual(rows[0]['capital_document_id'],EXPECTED['document_id'])
            self.assertEqual(rows[0]['unit_evidence']['method'],'official_primary_pdf_units')
            self.assertFalse(rows[0]['unit_evidence']['numerator_changed'])
            self.assertEqual(rows[0]['unit_evidence']['role'],'market_capital_position_only')
            self.assertEqual(rows[0]['valid_to'],'2025-12-31')
