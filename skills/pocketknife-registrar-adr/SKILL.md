---
name: pocketknife-registrar-adr
description: Criar ou substituir um registro de decisão arquitetural (ADR) quando uma escolha relevante já foi tomada e precisa de contexto histórico.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Registrar decisão

Confirme qual decisão foi efetivamente tomada e a fonte dessa confirmação. Se restar apenas uma proposta, devolva as alternativas e o ponto a decidir. Não atribua aprovação nem invente opções descartadas.

1. Procure a decisão no índice, histórico e registros relacionados. Se já existir com o mesmo alcance, aponte o documento. Diferencie uma correção editorial de uma nova escolha.
2. Siga o esquema local ou use `docs/adr/NNNN-titulo-curto.md`. Considere inclusive registros substituídos e arquivos locais. Use o próximo número após o maior, confira novamente antes de gravar e nunca reutilize um número nem sobrescreva um arquivo concorrente.
3. Registre título, data da decisão quando conhecida, estado, contexto, restrições, escolha e razão. Liste as alternativas realmente consideradas e por que foram recusadas. Assinale informação ausente. Inclua ganhos, custos, risco residual, consequências de migração e sinal que justificaria reavaliar.
4. Se a escolha mudar, crie outro ADR e indique qual substitui. Quando autorizado, marque o anterior como substituído, com link de volta e sem apagar a justificativa histórica. Atualize o índice existente. Confira links, unicidade e ausência de ciclos.

Entregue o registro ou a minuta conforme o pedido, com os vínculos ainda pendentes. Uma decisão documentada não autoriza executar o plano.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
