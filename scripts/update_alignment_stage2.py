from pathlib import Path
p=Path('docs/ALINHAMENTO_TCC.md');old=p.read_text(encoding='utf-8')
marker='## Demonstra'
start=old.find(marker);end=old.find('## C',start)
if start>=0 and end>start:
 old=old[:start]+'''## Demonstração, período e normalização (revisão da etapa 2)

O seletor separa existência de linhas, conteúdo útil e aplicabilidade. Quadros ausentes, inválidos, integralmente zerados e preenchidos são registrados. Consolidado com evidência útil é preferido; se aplicável mas incompleto, a companhia permanece pendente. A existência de BPA ou DFC inteiramente zerados não comprova consolidação. Na ausência de conteúdo consolidado, a pertinência da individual exige revisão documental específica. Não se usa a demonstração com maior fluxo.

A TIM fornece a regressão real: na identidade154688/2025/v1, o quadro consolidado está integralmente zerado; as notas societárias sustentam a individual, cujo FCO corresponde a13.440.069MIL. Um FCO zero em quadro com outros fluxos úteis continua legítimo. Um quadro todo zero exige prova explícita de sua validade. A decisão é vinculada a CNPJ, referência, versão, identificador, fonte/localização e vigência, com revalidação em reapresentações.

Períodos misturados ou inválidos continuam recusados; durações incomuns são sinalizadas sem anualização. Valores monetários são convertidos por linha, respeitando moeda e escala. FCF aritmético com pendência é exposto como provisório e nunca alimenta o ranking.

'''+old[end:]
p.write_text(old,encoding='utf-8')
