"""Materializa a revisão documental explícita, preservando a proposta original."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fcf.storage import read_json,write_json,digest,now
source=ROOT/'docs/evidencias/etapa8/events/tegma_scope_review_proposal.json'
proposal=read_json(source)
for item in proposal['supporting_sources']:assert digest(ROOT/item['file'])==item['sha256']
proposal.update(status='verified',reviewed_at=now(),
    review_basis='complete_primary_annual_reconciliation_and_own_monthly_ledger',
    original_proposal=source.relative_to(ROOT).as_posix(),
    original_proposal_sha256=digest(source),
    location='DMPL física12; notas19a/c físicas64–65; nota25 física72; informe próprio mensal IPE992212v1p1',
    reason='A revisão considera a demonstração anual completa, não só dois saldos. A DMPL de2025 tem um único movimento de capital: R$21.161MIL de reservas. A nota19a descreve esse aumento como ocorrido em22/11/2025 e informa que não houve emissão de ações nessa operação; portanto ela altera o valor monetário, com contribuição zero à quantidade em qualquer instante de sua eficácia. A composição final é66.002.915ON. Não há outro movimento de capital no rollforward anual; a nota25 conserva a base média ex-tesouraria65.937.772 sem diluição. Para a tesouraria, o informe da própria companhia declara nenhuma operação em dezembro e65.143ON tanto no início quanto no fim, reconciliando a nota19c. O conjunto completo comprova a passagem30–31/12; a conclusão de completude é julgamento documental explicitado, não uma frase literal inventada de ausência de eventos, nem atribuição de vigência a uma aprovação. Dados monetários de capital não foram usados como quantidades.',
    limitations='Revisão exclusiva do intervalo30–31/12/2025 e das quantidades emitidas/tesouraria ON desse documento; não estende vigência para2026 nem usa a média ponderada isoladamente como quantidade emitida.')
write_json(ROOT/'docs/evidencias/etapa8/events/accepted_scope_reviews.json',[proposal])
print(json.dumps({'cnpj':proposal['cnpj'],'status':proposal['status'],'source_hashes_verified':len(proposal['supporting_sources'])}))
