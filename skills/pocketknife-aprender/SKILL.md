---
name: pocketknife-aprender
description: Extrair lições locais de defeitos, revisões ou retrospectivas, remover dados sensíveis, deduplicar e conferir recorrência em funcionalidades distintas.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Registrar lições

Descreva a condição que causou o problema, o efeito observado e a prevenção que de fato funcionou. Se houve apenas uma suposição, peça uma reprodução antes de tratá-la como lição. Evite registrar preferências pessoais como política.

1. Reduza o caso a uma frase reutilizável com contexto, ação e prova. Generalize nomes, use dados inventados e remova identificadores pessoais, clientes, caminhos internos, endereços, credenciais, mensagens e logs. Se a anonimização perder o sentido, omita o exemplo.
2. Consulte o registro local e agrupe pelo mecanismo da falha e pela mesma prevenção. Reutilize a chave existente para sinônimos. Para causas diferentes, separe as chaves. Confira se há evidências contrárias e limite a conclusão ao módulo aplicável.
3. Mantenha a hipótese como candidata até observar o mesmo padrão com prova em pelo menos duas funcionalidades distintas. Reexecução, outra branch e segundo teste da mesma entrega contam uma vez. Confira manualmente a independência das ocorrências e a eficácia da prevenção antes de confirmar.
4. Apresente a alteração proposta e a contagem. Só registre quando solicitado, no formato atual ou em `docs/lessons.md`. Preserve outras entradas. Se uma lição perder validade, indique o limite ou a substituição. Promover a padrão do projeto é uma decisão separada. Nunca altere memória global ou skills instaladas por conta própria.

## Apoio local

Para o formato do pacote, consulte `references/formato.md` e use `scripts/pocketknife.py` (licoes) em relação à pasta do SKILL.md instalado. No código-fonte, procure na pasta vizinha `pocketknife-verificar`. Se faltarem ou o projeto usar outro formato, confira manualmente e indique a limitação.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
