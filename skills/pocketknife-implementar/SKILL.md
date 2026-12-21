---
name: pocketknife-implementar
description: Desenvolver uma funcionalidade ou corrigir um defeito a partir de um pedido, tarefa ou spec, testando o comportamento ponta a ponta a cada incremento.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Implementar

Confira instruções, objetivo vigente, módulo, dependências, revisão, índice, arquivos alterados e novos. Compare registros anteriores com o código. Respeite edições de terceiros e isole sobreposições sem limpar a árvore. Se uma regra pendente mudar o resultado, sinalize o bloqueio e prossiga nos critérios independentes.

## Ciclo de entrega

1. Selecione a menor fatia com efeito observável. Para cada CA, defina entrada, efeito esperado, o que deve permanecer intacto e teste correspondente. Para um defeito, reproduza-o primeiro e observe a regressão falhar pela razão certa quando viável.
2. Implemente o percurso pelas camadas necessárias, seguindo os exemplos do módulo. Evite refatoração sem relação com o pedido. Confira valores, erros e efeitos reais, inclusive releitura fora da sessão quando necessário.
3. Inspecione os comandos locais e seus efeitos antes de executar em ambiente seguro. Rode o teste focado, depois integração e checagens pertinentes. Compare com a linha de base. Investigue falhas, corrija dentro do escopo e repita sem enfraquecer asserções. Se não houver teste automatizado viável, registre a razão e a prova manual ou lacuna por CA.
4. Revise o diff de código e testes, inclusões, remoções e itens ignorados. Continue até o limite do pedido. Em ajuste pequeno, um ciclo basta.

Para trabalho longo autorizado, atualize o registro existente ou `docs/specs/<nome>/progress.md` com IDs, decisões, desvios, provas e próximo teste. Entregue resultados e lacunas por fatia. Se houver autorização de commit, confira os trechos preparados um a um, separe trabalho alheio, agrupe por entrega verificada e confira o commit criado. Se não for possível isolar, deixe o commit pendente.

## Apoio local

Para o formato do pacote, consulte `references/formato.md` e use `scripts/pocketknife.py` (testes) em relação à pasta do SKILL.md instalado. No código-fonte, procure na pasta vizinha `pocketknife-verificar`. Se faltarem ou o projeto usar outro formato, confira manualmente e indique a limitação.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
