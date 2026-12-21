---
name: pocketknife-definir-padroes
description: Extrair e registrar convenções reais de um projeto ou módulo a partir de código, testes e ferramentas. Use ao alinhar práticas divergentes ou orientar contribuições.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Definir padrões

Delimite o módulo antes de generalizar. Para uma dúvida pontual, responda com a convenção, a fonte e uma exceção relevante.

1. Localize instruções hierárquicas, formatadores, regras de CI e testes. Compare implementações recentes e mantidas do mesmo tipo em áreas distintas. Desconte código gerado, migrações antigas e trechos copiados da mesma origem.
2. Classifique cada prática como exigida por ferramenta ou contrato, recorrente com evidências, ou proposta. Cite caminhos relativos e indique onde a regra deixa de valer. Um único exemplo em módulo novo sustenta uma hipótese.
3. Se regras e uso divergirem, reproduza a diferença com uma checagem local segura, quando possível. Priorize contratos e instruções aplicáveis. Registre a divergência e peça decisão se a escolha alterar compatibilidade. Evite padronizar outros módulos por associação.
4. Para documentação solicitada, atualize o guia mais próximo ou use `docs/guidelines/<modulo>.md`. Inclua âmbito, motivo, exemplo curto, exceção, fonte verificável e como conferir. Referencie regras automáticas em vez de transcrevê-las.

Por exemplo, se um módulo converte preços na borda e outro guarda valores inteiros desde a entrada, documente os contratos de cada um antes de recomendar uma única conversão. Não altere lint ou código durante o levantamento.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
