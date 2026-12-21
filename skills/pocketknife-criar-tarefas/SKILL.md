---
name: pocketknife-criar-tarefas
description: Decompor uma funcionalidade em tarefas verticais com dependências, cobertura de critérios e prévia local de cartões para planejamento.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Criar tarefas

Leia os critérios vigentes e as decisões técnicas que mudam a ordem de entrega. Para uma correção pontual, proponha um único cartão com reprodução e teste de regressão.

1. Organize por resultado demonstrável. Prefira “salvar e reabrir um rascunho” a três cartões para tela, serviço e banco. Separe um pré-requisito técnico quando tiver saída verificável própria.
2. Dê a cada tarefa um ID estável, título, escopo, critérios cobertos, dependências diretas, teste e sinal de conclusão. Marque bloqueios de decisão. Não invente prazos ou responsáveis.
3. Confira a cobertura em ambos os sentidos. Resolva IDs ausentes ou repetidos, dependência de si mesma e ciclos. Ordene pelos pré-requisitos. Só indique paralelismo se os contratos forem estáveis e não houver disputa pelos mesmos arquivos, dados ou ambientes.
4. Entregue uma prévia local de cada cartão com esses campos, a ordem sugerida e as lacunas. Se houver lista anterior, preserve IDs, trabalho concluído e anotações. Mostre inclusões e diferenças antes de qualquer sincronização.

Grave apenas documentação solicitada, no lugar existente ou em `docs/specs/<nome>/tasks.md`. Não crie nem edite itens em um serviço por inferência.

## Apoio local

Para o formato do pacote, consulte `references/formato.md` e use `scripts/pocketknife.py` (tarefas) em relação à pasta do SKILL.md instalado. No código-fonte, procure na pasta vizinha `pocketknife-verificar`. Se faltarem ou o projeto usar outro formato, confira manualmente e indique a limitação.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
