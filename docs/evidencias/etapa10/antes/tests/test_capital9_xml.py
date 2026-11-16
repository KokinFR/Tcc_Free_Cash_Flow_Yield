"""Pacotes DFP legados: envelope e composição interna devem concordar com o PDF."""
import copy
import hashlib
import io
import json
from pathlib import Path
import unittest
import zipfile

from fcf.cvm_capital import parse_native_capital


EXPECTED = {'cnpj': '12345678000190', 'cvm': '123456', 'document_id': '162000',
            'type': 'DFP', 'reference': '2019-12-31', 'version': '1'}
COMPANY = '''<CompanhiaAberta><NumeroSequencialRegistroCvm>23</NumeroSequencialRegistroCvm><CodigoCvm>12345-6</CodigoCvm>
<NomeRazaoSocialCompanhiaAberta>Exemplo S.A.</NomeRazaoSocialCompanhiaAberta>
<NumeroCnpjCompanhiaAberta>12.345.678/0001-90</NumeroCnpjCompanhiaAberta></CompanhiaAberta>'''


def identity(document_id='162000'):
    return f'''<Documento>{COMPANY}<NumeroSequencialDocumento>{document_id}</NumeroSequencialDocumento>
<CodigoTipoDocumento>4</CodigoTipoDocumento><DataReferenciaDocumento>2019-12-31T00:00:00</DataReferenciaDocumento>
<NumeroVersaoDocumento>1</NumeroVersaoDocumento><CodigoEscalaQuantidade>1</CodigoEscalaQuantidade></Documento>'''


CAPITAL = '''<ArrayOfComposicaoCapitalSocialDemonstracaoFinanceira>
<ComposicaoCapitalSocialDemonstracaoFinanceira>
<PeriodoDemonstracaoFinanceira><NumeroIdentificacaoPeriodo>1</NumeroIdentificacaoPeriodo></PeriodoDemonstracaoFinanceira>
<QuantidadeAcaoOrdinariaCapitalIntegralizado>9007199254740993</QuantidadeAcaoOrdinariaCapitalIntegralizado>
<QuantidadeAcaoPreferencialCapitalIntegralizado>0</QuantidadeAcaoPreferencialCapitalIntegralizado>
<QuantidadeTotalAcaoCapitalIntegralizado>9007199254740993</QuantidadeTotalAcaoCapitalIntegralizado>
<QuantidadeAcaoOrdinariaTesouraria>3</QuantidadeAcaoOrdinariaTesouraria>
<QuantidadeAcaoPreferencialTesouraria>0</QuantidadeAcaoPreferencialTesouraria>
<QuantidadeTotalAcaoTesouraria>3</QuantidadeTotalAcaoTesouraria>
</ComposicaoCapitalSocialDemonstracaoFinanceira></ArrayOfComposicaoCapitalSocialDemonstracaoFinanceira>'''
PDF = '''Dados da Empresa / Composição do Capital
Número de Ações
(Unidades)
Último Exercício Social
31/12/2019
Do Capital Integralizado
Ordinárias 9.007.199.254.740.993
Preferenciais 0
Total 9.007.199.254.740.993
Em Tesouraria
Ordinárias 3
Preferenciais 0
Total 3
DFP - Demonstrações Financeiras Padronizadas - 31/12/2019 - Exemplo S.A. Versão : 1'''
GENERIC = 'FormularioDemonstracaoFinanceiraDFP.xml'
INNER = '123456201912310401.dfp'
CAPITAL_MEMBER = 'ComposicaoCapitalSocialDemonstracaoFinanceiraNegocios.xml'


def package(envelope=None, inner_identity=None, capital=CAPITAL, missing=None,
            duplicate=None, extra_outer=None, form_identity=None):
    nested = io.BytesIO()
    content = {'Documento.xml': inner_identity or identity('17'),
               GENERIC: '<FormularioDemonstracaoFinanceira>' + (form_identity or inner_identity or identity('17')) + '</FormularioDemonstracaoFinanceira>',
               CAPITAL_MEMBER: capital}
    with zipfile.ZipFile(nested, 'w') as archive:
        for name, data in content.items():
            if name != missing: archive.writestr(name, data)
    outer = io.BytesIO()
    with zipfile.ZipFile(outer, 'w') as archive:
        for name, data in {GENERIC: envelope or identity(), INNER: nested.getvalue(),
                           '162000_123456_15112026.pdf': b'%PDF-1.4 legacy synthetic fixture'}.items():
            if name != missing: archive.writestr(name, data)
        if duplicate == 'inner': archive.writestr('another.dfp', nested.getvalue())
        if extra_outer:
            for name, data in extra_outer.items(): archive.writestr(name, data)
    return outer.getvalue()


class LegacyCapitalTests(unittest.TestCase):
    def test_authoring_document_ids_are_positive_and_cannot_be_missing_in_both_members(self):
        for identifier in ['', '0', '-1', 'authoring-17']:
            with self.subTest(identifier=identifier), self.assertRaises(ValueError):
                parse_native_capital(package(inner_identity=identity(identifier)), EXPECTED, PDF)

    def test_capital_member_populated_identity_cannot_contradict_the_bound_document(self):
        def with_document(document):
            return CAPITAL.replace('<PeriodoDemonstracaoFinanceira>',
                '<FormularioDemonstracaoFinanceira>' + document + '</FormularioDemonstracaoFinanceira><PeriodoDemonstracaoFinanceira>', 1)
        matching = identity('17')
        self.assertEqual(parse_native_capital(package(capital=with_document(matching)), EXPECTED, PDF)['source_document'], EXPECTED)
        mutations = [('12.345.678/0001-90', '22.345.678/0001-90'), ('12345-6', '12345-5'),
                     ('Exemplo S.A.', 'Outra S.A.'), ('<NumeroSequencialDocumento>17', '<NumeroSequencialDocumento>999'),
                     ('2019-12-31T00:00:00', '2018-12-31T00:00:00'),
                     ('<NumeroVersaoDocumento>1', '<NumeroVersaoDocumento>2'),
                     ('<CodigoTipoDocumento>4', '<CodigoTipoDocumento>3'),
                     ('<CodigoEscalaQuantidade>1', '<CodigoEscalaQuantidade>2'),
                     ('<NumeroSequencialRegistroCvm>23', '<NumeroSequencialRegistroCvm>24')]
        for before, after in mutations:
            with self.subTest(field=before), self.assertRaises(ValueError):
                parse_native_capital(package(capital=with_document(matching.replace(before, after))), EXPECTED, PDF)

    def test_capital_member_current_period_rejects_contradictory_or_duplicate_metadata(self):
        for replacement in ['<NumeroIdentificacaoPeriodo>2</NumeroIdentificacaoPeriodo>',
                            '<NumeroIdentificacaoPeriodo>1</NumeroIdentificacaoPeriodo>' * 2,
                            '<NumeroIdentificacaoPeriodo>1</NumeroIdentificacaoPeriodo><DataFimPeriodo>2018-12-31T00:00:00</DataFimPeriodo>',
                            '<NumeroIdentificacaoPeriodo>1</NumeroIdentificacaoPeriodo><DataInicioPeriodo>2020-01-01T00:00:00</DataInicioPeriodo>',
                            '<NumeroIdentificacaoPeriodo>1</NumeroIdentificacaoPeriodo><DataFimPeriodo>not-a-date</DataFimPeriodo>',
                            '<NumeroIdentificacaoPeriodo>1</NumeroIdentificacaoPeriodo>' + '<DataFimPeriodo>2019-12-31T00:00:00</DataFimPeriodo>' * 2]:
            bad = CAPITAL.replace('<NumeroIdentificacaoPeriodo>1</NumeroIdentificacaoPeriodo>', replacement)
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                parse_native_capital(package(capital=bad), EXPECTED, PDF)

    def test_capital_placeholders_do_not_replace_complete_public_and_authoring_identity(self):
        placeholder = identity('0').replace('12.345.678/0001-90', '').replace('12345-6', '').replace('Exemplo S.A.', '')
        for field in ['NumeroSequencialRegistroCvm', 'CodigoTipoDocumento', 'NumeroVersaoDocumento', 'CodigoEscalaQuantidade']:
            import re
            placeholder = re.sub('<' + field + '>[^<]*', '<' + field + '>0', placeholder)
        placeholder = placeholder.replace('2019-12-31T00:00:00', '0001-01-01T00:00:00')
        disclosed = CAPITAL.replace('<PeriodoDemonstracaoFinanceira>',
            '<FormularioDemonstracaoFinanceira>' + placeholder + '</FormularioDemonstracaoFinanceira><PeriodoDemonstracaoFinanceira>', 1)
        self.assertEqual(parse_native_capital(package(capital=disclosed), EXPECTED, PDF)['source_document'], EXPECTED)
        missing_company = identity('17').replace('12.345.678/0001-90', '')
        for raw in [package(capital=disclosed, envelope=missing_company), package(capital=disclosed, inner_identity=missing_company)]:
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                parse_native_capital(raw, EXPECTED, PDF)
        contradicted = disclosed.replace('<NumeroCnpjCompanhiaAberta></NumeroCnpjCompanhiaAberta>',
                                         '<NumeroCnpjCompanhiaAberta>22.345.678/0001-90</NumeroCnpjCompanhiaAberta>')
        with self.assertRaises(ValueError):parse_native_capital(package(capital=contradicted), EXPECTED, PDF)

    def test_public_registry_key_is_preserved_separately_from_authoring_registry_key(self):
        # The real public71923 uses registry1349, while both authoring members use3379.
        # These are database keys, not the CVM code; CNPJ/CVM/name still match in full.
        raw = package(envelope=identity().replace('<NumeroSequencialRegistroCvm>23', '<NumeroSequencialRegistroCvm>24'))
        result = parse_native_capital(raw, EXPECTED, PDF)
        self.assertEqual(result['provenance']['legacy_registry_ids'],
                         {'public_envelope': '24', 'authoring_document': '23', 'authoring_form': '23'})

    def test_legacy_nested_position_preserves_exact_six_counts_and_document_binding(self):
        raw = package()
        result = parse_native_capital(raw, EXPECTED, PDF)
        self.assertEqual(result['issued'], {'ON': '9007199254740993', 'PN': '0', 'total': '9007199254740993'})
        self.assertEqual(result['treasury'], {'ON': '3', 'PN': '0', 'total': '3'})
        self.assertEqual(result['source_document'], EXPECTED)
        self.assertEqual(result['position_date'], '2019-12-31')
        self.assertEqual(result['valid_to'], '2019-12-31')
        self.assertEqual(result['scale'], '1')
        self.assertFalse(result['latest_validity_proven'])
        self.assertEqual(result['provenance']['package_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(result['provenance']['xml_member'], GENERIC)
        self.assertEqual(result['provenance']['legacy_document_member'], INNER)
        self.assertEqual(result['provenance']['capital_xml_member'], CAPITAL_MEMBER)
        # The local authoring ID17 is not the public delivery ID162000.
        self.assertEqual(result['provenance']['legacy_local_document_id'], '17')

    def test_real_cosans_use_the_original_preserved_package_and_pdf_page(self):
        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / 'docs/evidencias/etapa9/coverage/cosan_historical/validated_manifest.json').read_text(encoding='utf-8'))
        expected_values = {'91019': ('463224241', '172343'), '71923': ('270687385', '27488204')}
        for row in manifest:
            d = row['document']
            expected = {'cnpj': row['cnpj'], 'cvm': d['CD_CVM'], 'document_id': d['ID_DOC'],
                        'type': 'DFP', 'reference': d['DT_REFER'], 'version': d['VERSAO']}
            raw = (root / row['raw_file']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), row['raw_sha256'])
            text = json.loads((root / row['extracted_pages']).read_text(encoding='utf-8'))[1]['text']
            with self.subTest(document=d['ID_DOC']):
                result = parse_native_capital(raw, expected, text)
                self.assertEqual((result['issued']['ON'], result['treasury']['ON']), expected_values[d['ID_DOC']])
                self.assertEqual(result['source_document'], expected)
                self.assertEqual(result['provenance']['pdf_sha256'], row['sha256'])
                self.assertFalse(result['latest_validity_proven'])

    def test_filename_or_reference_never_bypasses_outer_document_identity(self):
        for field, value in [('cnpj', '22345678000190'), ('cvm', '123455'), ('document_id', '162001'),
                             ('reference', '2018-12-31'), ('version', '2'), ('type', 'ITR')]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                parse_native_capital(package(), dict(EXPECTED, **{field: value}), PDF)
        for envelope in [identity().replace('12.345.678/0001-90', '22.345.678/0001-90'),
                         identity().replace('12345-6', '12345-5'),
                         identity().replace('<NumeroSequencialDocumento>162000', '<NumeroSequencialDocumento>162001'),
                         identity().replace('<CodigoTipoDocumento>4', '<CodigoTipoDocumento>3'),
                         identity().replace('2019-12-31T00:00:00', '2018-12-31T00:00:00'),
                         identity().replace('<NumeroVersaoDocumento>1', '<NumeroVersaoDocumento>2'),
                         identity().replace('</CompanhiaAberta>', '</CompanhiaAberta>' + COMPANY),
                         identity().replace('</NumeroVersaoDocumento>', '</NumeroVersaoDocumento><NumeroVersaoDocumento>1</NumeroVersaoDocumento>')]:
            with self.subTest(envelope=envelope), self.assertRaises(ValueError):
                parse_native_capital(package(envelope=envelope), EXPECTED, PDF)

    def test_nested_identity_must_match_the_envelope_even_with_matching_six_counts(self):
        for inner in [identity('17').replace('12.345.678/0001-90', '22.345.678/0001-90'),
                      identity('17').replace('12345-6', '12345-5'),
                      identity('17').replace('Exemplo S.A.', 'Outra S.A.'),
                      identity('17').replace('2019-12-31T00:00:00', '2018-12-31T00:00:00'),
                      identity('17').replace('<NumeroVersaoDocumento>1', '<NumeroVersaoDocumento>2'),
                      identity('17').replace('<CodigoTipoDocumento>4', '<CodigoTipoDocumento>3')]:
            with self.subTest(inner=inner), self.assertRaises(ValueError):
                parse_native_capital(package(inner_identity=inner), EXPECTED, PDF)

    def test_partial_form_identity_requires_the_same_cvm_registry_and_local_document(self):
        partial = identity('17').replace('12.345.678/0001-90', '').replace('Exemplo S.A.', '')
        result = parse_native_capital(package(form_identity=partial), EXPECTED, PDF)
        self.assertEqual(result['provenance']['legacy_form_company_fields_absent'], ['cnpj', 'name'])
        for form in [partial.replace('<NumeroSequencialRegistroCvm>23', '<NumeroSequencialRegistroCvm>24'),
                     partial.replace('<NumeroSequencialDocumento>17', '<NumeroSequencialDocumento>18'),
                     partial.replace('12345-6', ''), partial.replace('12345-6', '12345-5')]:
            with self.subTest(form=form), self.assertRaises(ValueError):
                parse_native_capital(package(form_identity=form), EXPECTED, PDF)
        for raw in [package(envelope=partial), package(inner_identity=partial)]:
            with self.subTest(raw=len(raw)), self.assertRaises(ValueError): parse_native_capital(raw, EXPECTED, PDF)

    def test_scale_and_pdf_units_and_each_count_still_require_corroboration(self):
        for raw, text in [(package(envelope=identity().replace('<CodigoEscalaQuantidade>1', '<CodigoEscalaQuantidade>2')), PDF),
                          (package(inner_identity=identity('17').replace('<CodigoEscalaQuantidade>1', '<CodigoEscalaQuantidade>2')), PDF),
                          (package(), PDF.replace('(Unidades)', '(Milhares)')),
                          (package(), PDF.replace('Ordinárias 3', 'Ordinárias 4')),
                          (package(), PDF.replace('Exemplo S.A.', 'Outra S.A.')),
                          (package(), PDF.replace('Versão : 1', 'Versão : 2')),
                          (package(), PDF.replace('(Unidades)\nÚltimo Exercício Social\n31/12/2019', '(Unidades)\nÚltimo Exercício Social\n31/12/2018'))]:
            with self.subTest(text=text), self.assertRaises(ValueError): parse_native_capital(raw, EXPECTED, text)

    def test_incomplete_duplicate_negative_or_fractional_capital_is_rejected(self):
        for value in ['', '-1', '3.0', '3,0']:
            bad = CAPITAL.replace('<QuantidadeAcaoOrdinariaTesouraria>3</QuantidadeAcaoOrdinariaTesouraria>',
                                  f'<QuantidadeAcaoOrdinariaTesouraria>{value}</QuantidadeAcaoOrdinariaTesouraria>')
            with self.subTest(value=value), self.assertRaises(ValueError): parse_native_capital(package(capital=bad), EXPECTED, PDF)
        for bad in [CAPITAL.replace('</QuantidadeTotalAcaoTesouraria>', '</QuantidadeTotalAcaoTesouraria><QuantidadeTotalAcaoTesouraria>3</QuantidadeTotalAcaoTesouraria>'),
                    CAPITAL.replace('</ArrayOfComposicaoCapitalSocialDemonstracaoFinanceira>', CAPITAL[CAPITAL.index('<ComposicaoCapitalSocialDemonstracaoFinanceira>'):CAPITAL.index('</ArrayOfComposicaoCapitalSocialDemonstracaoFinanceira>')] + '</ArrayOfComposicaoCapitalSocialDemonstracaoFinanceira>'),
                    CAPITAL.replace('<QuantidadeTotalAcaoTesouraria>3', '<QuantidadeTotalAcaoTesouraria>4')]:
            with self.subTest(bad=bad), self.assertRaises(ValueError): parse_native_capital(package(capital=bad), EXPECTED, PDF)

    def test_metadata_only_or_ambiguous_nested_packages_are_not_accepted(self):
        for raw in [package(missing=INNER), package(missing=CAPITAL_MEMBER), package(missing='Documento.xml'),
                    package(missing=GENERIC), package(duplicate='inner'),
                    package(extra_outer={'123456DFP31-12-2019v1.xml': '<Invalid/>'})]:
            with self.subTest(size=len(raw)), self.assertRaises(ValueError): parse_native_capital(raw, EXPECTED, PDF)

    def test_matching_pdf_cannot_validate_an_impossible_total_or_excess_treasury(self):
        bad_total = CAPITAL.replace('<QuantidadeTotalAcaoCapitalIntegralizado>9007199254740993',
                                    '<QuantidadeTotalAcaoCapitalIntegralizado>9007199254740994')
        bad_total_pdf = PDF.replace('Total 9.007.199.254.740.993', 'Total 9.007.199.254.740.994')
        excess = CAPITAL.replace('Tesouraria>3<', 'Tesouraria>9007199254740994<')
        excess_pdf = PDF.replace('Ordinárias 3', 'Ordinárias 9.007.199.254.740.994').replace('Total 3', 'Total 9.007.199.254.740.994')
        for raw, text in [(package(capital=bad_total), bad_total_pdf), (package(capital=excess), excess_pdf)]:
            with self.subTest(text=text), self.assertRaises(ValueError): parse_native_capital(raw, EXPECTED, text)


if __name__ == '__main__': unittest.main()
