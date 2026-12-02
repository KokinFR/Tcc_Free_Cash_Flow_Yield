"""Gera o artigo corrigido a partir do texto e das evidências preservadas."""
import argparse
import json
from pathlib import Path
import re
from xml.sax.saxutils import escape

from PIL import Image as PillowImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
AUTHOR = 'Francisco Rafael Batista Vieira'
TITLE = 'Desenvolvimento de uma ferramenta para avaliação de ações com base no Free Cash Flow Yield'
ADVISOR = 'Prof. Me. Renê Nóbrega de Sousa Gadelha'
WIDTH = A4[0] - 5 * cm
HEIGHT = A4[1] - 5 * cm
FIRST_TEXT_PAGE = 6
SCREENSHOT = DOCS / 'evidencias/integracao_metodologia/browser_20261118T022755390318/overview.png'
AUDIT = DOCS / 'evidencias/estabilizacao/auditoria_final_20261117T183424874324.json'
CASES = {
    'Petrobras': '33000167000101', 'WEG': '84429695000111', 'TIM': '02421421000111',
    'Vale': '33592510000154', 'Magazine Luiza': '47960950000121', 'Allied': '20247322000147',
    'Unifique': '02255187000108', 'Suzano': '16404287000155',
}


def fonts(directory):
    for name, file in [('Text', 'times.ttf'), ('Text-Bold', 'timesbd.ttf'),
                       ('Text-Italic', 'timesi.ttf'), ('Text-BoldItalic', 'timesbi.ttf')]:
        pdfmetrics.registerFont(TTFont(name, str(directory / file)))
    pdfmetrics.registerFontFamily('Text', normal='Text', bold='Text-Bold', italic='Text-Italic', boldItalic='Text-BoldItalic')


def markup(value):
    value = escape(str(value))
    value = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', value)
    return re.sub(r'https?://[^\s<]+', lambda m: f'<link href="{m[0].rstrip(".")}">{m[0].rstrip(".")}</link>' + ('.' if m[0].endswith('.') else ''), value)


STYLES = {
    'body': ParagraphStyle('body', fontName='Text', fontSize=12, leading=14, alignment=TA_JUSTIFY, firstLineIndent=1.25*cm, spaceAfter=6),
    'h1': ParagraphStyle('h1', fontName='Text-Bold', fontSize=12, leading=15, spaceAfter=14, keepWithNext=True),
    'h2': ParagraphStyle('h2', fontName='Text-Bold', fontSize=12, leading=15, spaceBefore=12, spaceAfter=12, keepWithNext=True),
    'title': ParagraphStyle('title', fontName='Text-Bold', fontSize=12, leading=16, alignment=TA_CENTER, spaceAfter=8),
    'center': ParagraphStyle('center', fontName='Text', fontSize=12, leading=15, alignment=TA_CENTER, spaceAfter=6),
    'note': ParagraphStyle('note', fontName='Text', fontSize=12, leading=14, leftIndent=WIDTH*0.48, alignment=TA_JUSTIFY, spaceAfter=12),
    'abstract': ParagraphStyle('abstract', fontName='Text', fontSize=12, leading=14, alignment=TA_JUSTIFY, spaceAfter=10),
    'refs': ParagraphStyle('refs', fontName='Text', fontSize=12, leading=14, spaceAfter=11),
    'caption': ParagraphStyle('caption', fontName='Text', fontSize=10, leading=12, spaceAfter=5),
    'source': ParagraphStyle('source', fontName='Text', fontSize=10, leading=12, spaceBefore=5, spaceAfter=10),
    'cell': ParagraphStyle('cell', fontName='Text', fontSize=10, leading=12),
    'number': ParagraphStyle('number', fontName='Text', fontSize=10, leading=12, alignment=TA_RIGHT),
}


def p(value, style='body'):
    return Paragraph(markup(value), STYLES[style])


def folio(canvas, doc):
    if doc.page >= FIRST_TEXT_PAGE:
        canvas.setFont('Text', 10)
        canvas.drawRightString(A4[0] - 2*cm, A4[1] - 2*cm, str(doc.page - 1))


class Article(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and self.page >= FIRST_TEXT_PAGE and flowable.style.name in {'h1', 'h2'}:
            title = flowable.getPlainText()
            level = 0 if flowable.style.name == 'h1' else 1
            key = re.sub(r'[^a-zA-Z0-9]+', '_', title)
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=level)
            self.notify('TOCEntry', (level, title, self.page - 1, key))


def preliminaries(abstract):
    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [ParagraphStyle('toc0', fontName='Text-Bold', fontSize=12, leading=17),
                       ParagraphStyle('toc1', fontName='Text', fontSize=12, leading=16, leftIndent=14)]
    return [p('FACULDADE CATÓLICA DA PARAÍBA', 'title'),
            p('FUNDAÇÃO DE ENSINO SUPERIOR DE CAJAZEIRAS (FESC)', 'title'),
            p('BACHARELADO EM CIÊNCIA DA COMPUTAÇÃO', 'title'),
            Spacer(1, 88), p(AUTHOR.upper(), 'center'), Spacer(1, 109), p(TITLE.upper(), 'title'),
            Spacer(1, 292), p('CAJAZEIRAS - PB', 'center'), p('2026', 'center'), PageBreak(),
            p(AUTHOR.upper(), 'center'), Spacer(1, 154), p(TITLE.upper(), 'title'), Spacer(1, 66),
            p('Trabalho de Conclusão de Curso apresentado em formato de artigo científico à Faculdade Católica da Paraíba como requisito parcial para conclusão do Bacharelado em Ciência da Computação.', 'note'),
            p('Orientador: ' + ADVISOR, 'note'), Spacer(1, 182), p('CAJAZEIRAS - PB', 'center'), p('2026', 'center'), PageBreak(),
            p(AUTHOR.upper(), 'center'), Spacer(1, 80), p(TITLE.upper(), 'title'), Spacer(1, 42),
            p('Trabalho de Conclusão de Curso em formato de artigo científico, Bacharelado em Ciência da Computação, Faculdade Católica da Paraíba.', 'abstract'),
            p('Data de aprovação: ____ / ____ / ________', 'abstract'), Spacer(1, 34), p('BANCA EXAMINADORA', 'title'),
            Spacer(1, 35), p('_______________________________________________', 'center'), p(ADVISOR + ' (orientador)', 'center'),
            Spacer(1, 33), p('_______________________________________________', 'center'), p('Membro da banca', 'center'),
            Spacer(1, 33), p('_______________________________________________', 'center'), p('Membro da banca', 'center'),
            Spacer(1, 35), p('Folha reservada para preenchimento após a defesa.', 'center'), PageBreak(),
            p(TITLE.upper(), 'title'), p(AUTHOR, 'center'), Spacer(1, 22), p('RESUMO', 'title'),
            *(p(block, 'abstract') for block in abstract), PageBreak(), p('SUMÁRIO', 'title'), Spacer(1, 13), toc, PageBreak()]


def table(caption, rows, proportions, source, numeric=()):
    cells = [[p(f'**{v}**' if i == 0 else v, 'number' if j in numeric else 'cell')
              for j, v in enumerate(row)] for i, row in enumerate(rows)]
    grid = Table(cells, colWidths=[WIDTH*n for n in proportions], repeatRows=1)
    grid.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4), ('LINEABOVE', (0, 0), (-1, 0), .6, colors.black),
        ('LINEBELOW', (0, 0), (-1, 0), .5, colors.black), ('LINEBELOW', (0, -1), (-1, -1), .6, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
    ]))
    return KeepTogether([p(caption, 'caption'), grid, p(source, 'source')])


def pretty(number, digits):
    if number is None:
        return '—'
    return f'{number:,.{digits}f}'.translate(str.maketrans(',.', '.,'))


def empirical_tables():
    audit = json.loads(AUDIT.read_text(encoding='utf-8'))
    current = audit['after']['current']
    result_path = ROOT/'data/runs'/current['id']/'results.json'
    run = json.loads(result_path.read_text(encoding='utf-8'))
    companies = {c['cnpj']: c for c in run['companies']}
    case_rows = [('Companhia / DFP', 'FCO', 'CAPEX', 'FCF', 'Mercado', 'Yield (%)')]
    for name, cnpj in CASES.items():
        c = companies[cnpj]
        d, f = c['document'], c['flow']
        amounts = [f['fco'], f['capex'], f['fcf'], c['market']['market_cap']]
        case_rows.append((f'{name} / {d["ID_DOC"]} v{d["VERSAO"]}',
                          *(pretty(v/1e6 if v is not None else None, 3) for v in amounts), pretty(c['yield_percent'], 4)))
    counts = [('Indicador', 'Retrospectivo', 'Último fechamento')]
    for label, field in [('Companhias no catálogo', 'universe'), ('FCFs validados', 'fcf_validated'),
                         ('Capitalizações completas', 'market_complete'), ('Yields elegíveis', 'ranked')]:
        counts.append((label, *(pretty(audit['after'][s][field], 0) for s in ('current', 'latest'))))
    pending = [('Causa principal', 'Retrospectivo', 'Último fechamento')]
    for label, field in [('Elegibilidade', 'eligibility'), ('FCF', 'fcf'), ('Preços', 'prices'),
                         ('Eventos / cobertura temporal', 'events'), ('Quantidades', 'quantities'),
                         ('Documento anual', 'annual_document')]:
        pending.append((label, *(pretty(audit['after'][s]['primary_causes'].get(field, 0), 0) for s in ('current', 'latest'))))
    return {
        'resultados': table('Tabela 1 - Cobertura por cenário', counts, [.54, .20, .26], 'Fonte: execuções preservadas e reprocessamento do autor (2026).', (1, 2)),
        'casos': table('Tabela 2 - Casos selecionados. Valores monetários em R$ milhões.', case_rows,
                       [.30, .14, .14, .14, .15, .13], 'Fonte: memórias retrospectivas (2026). Traço indica valor indisponível. CAPEX parcial em TIM, Vale e Suzano.', (1, 2, 3, 4, 5)),
        'pendencias': table('Tabela 3 - Pendências por causa principal', pending, [.52, .21, .27],
                           'Fonte: auditoria dos requisitos nas execuções preservadas (2026).', (1, 2)),
    }


def visual_elements():
    buffer = BytesIO()
    with PillowImage.open(SCREENSHOT) as screenshot:
        screenshot.crop((0, 0, screenshot.width, 660)).save(buffer, format='PNG')
    buffer.seek(0)
    return empirical_tables() | {
        'fontes': table('Quadro 1 - Fontes e funções no processamento', [
            ('Fonte', 'Uso no trabalho'), ('DFP anual / CVM', 'Identidade, DFC anual, composição do capital e notas.'),
            ('FCA e cadastro / CVM', 'Identificação de emissor, ativo e situação cadastral.'),
            ('FRE, ITR e documentos primários', 'Quantidades por classe, tesouraria e eventos.'),
            ('Cotações e registros de negociação', 'Preço bruto, classe, pregão e compatibilidade temporal.'),
            ('Memórias e manifestos do projeto', 'Políticas, fontes, hashes, resultados e impedimentos.')], [.38, .62],
            'Fonte: elaboração do autor a partir dos arquivos e manifestos do projeto (2026).'),
        'modulos': table('Quadro 3 - Componentes e responsabilidades', [
            ('Componente', 'Responsabilidade verificada'),
            ('collection.py e selection.py', 'Ingestão, índice e seleção da entrega anual.'),
            ('statements.py e accounting.py', 'Escopo da DFC, FCO, CAPEX e revisões documentais.'),
            ('capital.py, market.py e eligibility.py', 'Identidade, posições, mercado e elegibilidade.'),
            ('calculations.py, pipeline.py e storage.py', 'Cálculo, filtro público, execução e persistência.'),
            ('api.py e web/', 'Consulta, exportação, navegação e memória de cálculo.')], [.46, .54],
            'Fonte: elaboração do autor a partir do código auditado (2026).'),
        'pipeline': table('Quadro 2 - Encadeamento do processamento', [('1  Entradas', '2  Processamento', '3  Consulta'),
                  ('DFP e fontes complementares', 'Seleção, FCO e CAPEX, classes e elegibilidade', 'Memórias, ranking e exportações')],
                  [1/3, 1/3, 1/3], 'Fonte: elaboração do autor com base no fluxo de processamento (2026).'),
        'interface': KeepTogether([p('Figura 1 - Visão geral do cenário retrospectivo', 'caption'),
            Image(buffer, width=WIDTH, height=WIDTH*660/1440),
            p('Fonte: captura da interface durante a validação automatizada (2026).', 'source')]),
    }


def content(source):
    abstract, body = source.split(':::end', maxsplit=1)
    abstract = abstract.removeprefix(':::resumo').strip().split('\n\n')
    story = preliminaries(abstract)
    elements = visual_elements()
    reference_section = False
    for block in re.split(r'\n\s*\n', body.strip()):
        if block == ':::page':
            story.append(PageBreak())
        elif block.startswith((':::table ', ':::figure ')):
            story.append(elements[block.split()[1]])
        elif block.startswith(':::formula '):
            story.append(p(block.removeprefix(':::formula '), 'center'))
        elif block.startswith('# '):
            heading = block[2:]
            story.append(p(heading, 'h1'))
            reference_section = heading == 'REFERÊNCIAS'
        elif block.startswith('## '):
            story.append(p(block[3:], 'h2'))
        else:
            story.append(p(block, 'refs' if reference_section else 'body'))
    return story


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=Path('C:/Windows/Fonts'))
    parser.add_argument('--output', type=Path, default=ROOT/'output/pdf/Francisco Rafael Batista Vieira - TCC revisado.pdf')
    args = parser.parse_args()
    fonts(args.fonts)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    doc = Article(str(args.output), pagesize=A4, author=AUTHOR, title=TITLE, lang='pt-BR', invariant=True)
    frame = Frame(3*cm, 2*cm, WIDTH, HEIGHT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates(PageTemplate(id='article', frames=frame, onPage=folio))
    doc.multiBuild(content((DOCS/'TCC_TEXTO_REVISADO.md').read_text(encoding='utf-8')))
    print(f'{args.output} ({doc.page} páginas)')


if __name__ == '__main__':
    main()
