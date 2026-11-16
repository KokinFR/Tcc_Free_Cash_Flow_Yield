"""Extrai fatos do formulário próprio mensal; não certifica capital emitido.

Somente o formulário individual da própria emissora pode provar sua tesouraria.
Um mês fechado não é estendido até o pregão, nem igualdade de saldos substitui
a declaração de ausência de operações. Formatos não reconhecidos ficam abertos.
"""
from calendar import monthrange
from datetime import date
import re
from .normalization import text


def _name(value):
    return re.sub(r'[^A-Z0-9]','',text(value))


def _holdings(section):
    result={}
    for match in re.finditer(r'\bACOES?\s+(ON|PNA|PNB|PNC|PN)\s+([0-9][0-9.]*)\b',section):
        klass,raw=match.groups()
        if not re.fullmatch(r'(?:0|[1-9][0-9]*|[1-9][0-9]{0,2}(?:\.[0-9]{3})+)',raw):
            raise ValueError('Quantidade mensal com agrupamento inválido')
        # Uma vírgula imediatamente seguinte seria decimal, não contagem exata.
        if section[match.end():].startswith(','):
            raise ValueError('Quantidade mensal fracionária ou ambígua')
        amount=int(raw.replace('.',''))
        if klass in result:
            raise ValueError('Classe repetida no mesmo saldo; não somar titulares')
        result[klass]=amount
    return result


def _individual_blocks(content):
    """Páginas de outros titulares podem omitir a repetição do cabeçalho."""
    result=[]
    for form in re.split(r'FORMULARIO\s+INDIVIDUAL',content)[1:]:
        parts=re.split(r'(?=DENOMINACAO\s+DA\s+COMPANHIA\s*:)',form)
        prefix=parts[0]
        month=re.search(r'\bEM\s*\d{1,2}\s*/\s*\d{4}\b',prefix)
        for i,holder in enumerate(parts[1:]):
            # O mês pertence ao formulário. A declaração de operações do
            # primeiro titular não é copiada aos demais titulares.
            inherited=prefix if i==0 else month.group(0)+'\n' if month else ''
            result.append(inherited+holder)
    return result


def parse_own_monthly(pages,issuer_cnpj,issuer_names,reference_month=None):
    """Retorna fatos e limites, sem gerar posição de emitidas ou evento ativo."""
    expected=re.sub(r'\D','',str(issuer_cnpj))
    if len(expected)!=14 or not issuer_names:
        raise ValueError('Identidade esperada incompleta')
    names={_name(n) for n in issuer_names if n}
    content='\n'.join(text(p['text']) for p in pages)
    chunks=_individual_blocks(content)
    forms=[]
    for index,chunk in enumerate(chunks):
        row={'form_index':index,'issuer_cnpj':expected,'issues':[],
             'issued_supported':False,'market_interval_verified':False}
        month=re.search(r'\bEM\s*(\d{1,2})\s*/\s*(\d{4})\b',chunk)
        holder=re.search(r'CPF\s*/\s*CNPJ\s*:\s*([0-9./-]+)',chunk)
        denom=re.search(r'DENOMINACAO\s+DA\s+COMPANHIA\s*:\s*(.*?)\s+NOME\s*:',chunk,re.S)
        row['holder_cnpj']=re.sub(r'\D','',holder.group(1)) if holder else None
        row['denomination']=denom.group(1).strip() if denom else None
        row['own_issuer']=row['holder_cnpj']==expected and bool(denom and _name(denom.group(1)) in names)
        if not row['own_issuer']:row['issues'].append('titular_ou_emissora_nao_conciliados')
        if month:
            mm,yy=map(int,month.groups())
            try:
                start=date(yy,mm,1);end=date(yy,mm,monthrange(yy,mm)[1])
                row.update(period_start=start.isoformat(),period_end=end.isoformat())
                if reference_month and start.isoformat()[:7]!=reference_month:
                    row['issues'].append('mes_do_pdf_diverge_da_referencia')
            except ValueError:row['issues'].append('mes_mensal_invalido')
        else:row['issues'].append('mes_nao_declarado_no_pdf')
        no_ops=bool(re.search(r'\(\s*X\s*\)\s*NAO\s*FORAM',chunk))
        has_ops=bool(re.search(r'\(\s*X\s*\)\s*OCORRERAM',chunk))
        row['declares_no_operations']=no_ops and not has_ops
        row['declares_operations']=has_ops and not no_ops
        if no_ops and has_ops:row['issues'].append('declaracoes_de_operacao_conflitantes')
        sections=re.search(r'SALDO\s+INICIAL(.*?)MOVIMENTAC.*?SALDO\s+FINAL(.*)',chunk,re.S)
        try:
            row['opening']=_holdings(sections.group(1)) if sections else {}
            row['closing']=_holdings(sections.group(2)) if sections else {}
        except ValueError as exc:
            row.update(opening={},closing={});row['issues'].append(str(exc))
        if not row['opening'] or not row['closing']:row['issues'].append('saldos_por_classe_nao_extraidos')
        if set(row['opening'])!=set(row['closing']):row['issues'].append('classes_de_abertura_e_fechamento_divergem')
        if no_ops and row['opening']!=row['closing']:row['issues'].append('sem_operacoes_com_saldos_divergentes')
        row['treasury_month_invariance_supported']=bool(not row['issues'] and row['declares_no_operations'])
        forms.append(row)
    # O arquivo pode conter vários titulares e vários formulários próprios.
    # Não escolher o primeiro/último saldo quando dois próprios divergem.
    groups={}
    for form in forms:
        if form['own_issuer'] and form.get('period_start'):
            groups.setdefault((form['period_start'],form['period_end']),[]).append(form)
    for group in groups.values():
        classes={k for f in group for k in set(f['opening'])|set(f['closing'])}
        conflict=any(len({(f['opening'].get(k),f['closing'].get(k)) for f in group if k in f['opening'] or k in f['closing']})>1 for k in classes)
        operation_conflict=any(f['declares_operations'] for f in group) and any(f['declares_no_operations'] for f in group)
        if conflict or operation_conflict:
            for form in group:
                if conflict:form['issues'].append('saldos_proprios_conflitantes_no_documento')
                if operation_conflict:form['issues'].append('declaracoes_proprias_de_operacao_conflitantes')
                form['treasury_month_invariance_supported']=False
    return {'forms':forms,'source_scope':'monthly_issuer_treasury_only',
            'issued_supported':False,'automatic_capital_transport':False,
            'issues':[] if forms else ['formulario_individual_nao_reconhecido']}


def covers_treasury_invariance(form,class_id,from_date,to_date):
    """Cobertura só do mês declarado e da classe reconhecida, nunca de emitidas."""
    try:
        first,last=sorted((date.fromisoformat(from_date),date.fromisoformat(to_date)))
        return bool(form.get('treasury_month_invariance_supported')
                    and class_id in form.get('opening',{})
                    and date.fromisoformat(form['period_start'])<=first<=last<=date.fromisoformat(form['period_end']))
    except (ValueError,KeyError,TypeError):return False
