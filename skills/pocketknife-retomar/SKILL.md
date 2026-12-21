---
name: pocketknife-retomar
description: Preparar uma passagem de trabalho, recuperar contexto após pausa ou troca de sessão e reconciliar o progresso relatado com o código e os testes atuais.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Retomar trabalho

Diferencie um pedido de passagem, uma consulta de estado e autorização para prosseguir. Preserve o código nos dois primeiros. Use o registro do projeto, a resposta ou, em trabalho longo com escrita solicitada, `docs/specs/<nome>/progress.md`.

1. Confirme raiz, pasta de trabalho, branch e revisão. Releia o objetivo atual e as instruções aplicáveis. Identifique mudanças de escopo desde o registro.
2. Confronte o progresso e os apontamentos de revisão com histórico recente, índice, diff local e arquivos novos. Sem Git, compare diretamente os artefatos disponíveis. Não restaure uma versão antiga só para coincidir com o relato.
3. Para cada CA, associe implementação e prova à versão que foi testada. Se código, contrato, dados ou ambiente mudaram, repita em isolamento o menor teste que resolva a dúvida. Falta de evidência deixa o item pendente de comprovação. Registre divergências sem descartar trabalho em curso.
4. Classifique por ID em confirmado, parcial, pendente ou bloqueado e indique o motivo. Ao continuar, escolha o primeiro resultado ainda incerto com dependências atendidas. Após reunir mudanças concorrentes, repita a integração.

Deixe um resumo reutilizável com fonte e limites, revisão, alterações a preservar, decisões, comando seguro já conferido e resultado, dúvidas e próximo teste com efeito esperado. Se a próxima ação já estiver autorizada no pedido de continuação, execute-a.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
