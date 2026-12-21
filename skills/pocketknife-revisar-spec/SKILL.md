---
name: pocketknife-revisar-spec
description: Examinar uma especificação ou história antes de desenvolver, confrontando regras e exemplos para detectar contradições e decisões de produto ausentes.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Revisar especificação

Faça uma revisão de leitura. Com autorização para delegar e contexto novo disponível, forneça ao revisor somente o pedido, a spec vigente e os contratos pertinentes. Peça primeiro sua interpretação e casos que a refutem, sem antecipar o parecer do autor. Se já participou da escrita e revisar no mesmo contexto, declare autorrevisão.

1. Reconstrua os atores, permissões, estados e invariantes a partir da fonte original. Confronte o que a spec exige, exclui ou deixa aberto.
2. Para cada requisito, tente satisfazer todos os exemplos com duas soluções que o usuário conseguiria distinguir. Reduza a diferença a um contraexemplo. Se o corte é à meia-noite, compare fusos e teste o instante exato, inclusive em registros antigos.
3. Percorra requisitos → critérios → fatias e volte. Procure critérios órfãos, condições incompatíveis, exemplos que sempre passam, efeitos sem prova e dependências circulares. Compare UI, API e dados persistidos onde interagem.
4. Separe conflito com fonte confirmada, ambiguidade e sugestão. Não decida uma regra em aberto pelo responsável.

Ordene por impacto. Para cada achado, mostre ID e trecho, estado inicial, ação, resultados divergentes, consequência e pergunta mínima ou ajuste de critério. Diga o que pode avançar, o que fica bloqueado e quais limites foram examinados mesmo se nenhum defeito surgir.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
