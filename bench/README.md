# Benchmark das Pocketknife Dev Skills

Mede duas coisas separadas, porque falham por motivos diferentes:

1. **Efeito**: com a skill carregada, o agente faz melhor do que sem ela? Cada caso roda numa cópia descartável, com e sem a skill, e um conferidor determinístico pontua o que aconteceu: arquivos, Git, testes ocultos, comandos executados e a resposta final.
2. **Gatilho**: com as 13 skills instaladas juntas, o agente escolhe a certa para cada pedido e nenhuma quando não deve?

O `autoteste.py` do pacote confere instalação e validadores. Este kit mede o comportamento do agente.

## Rodar

Rode a partir da raiz do repositório:

```sh
# efeito: 7 casos × 2 braços × 3 repetições (42 execuções reais do agente)
python3 bench/rodar.py efeito --repo . --n 3
# um caso só, rápido
python3 bench/rodar.py efeito --repo . --caso 'verificar-*' --n 1
# com Codex
python3 bench/rodar.py efeito --repo . --agente codex
# gatilho: 24 pedidos × 3
python3 bench/rodar.py gatilho --repo . --n 3
# escolher o modelo
python3 bench/rodar.py efeito --repo . --n 3 --modelo claude-sonnet-5-6
# gatilho em partes paralelas: rode cada fatia com a mesma --saida e depois sem --fatia, para juntar
python3 bench/rodar.py gatilho --repo . --saida bench/resultados/g1 --fatia 1/2
python3 bench/rodar.py gatilho --repo . --saida bench/resultados/g1 --fatia 2/2
python3 bench/rodar.py gatilho --repo . --saida bench/resultados/g1
# refazer o resumo de uma pasta
python3 bench/rodar.py resumo bench/resultados/<pasta>
```

Os resultados vão para `bench/resultados/<tipo>-<data e hora>`, por exemplo `bench/resultados/efeito-20261221-1430`. Use `--saida` para outra pasta. O Git ignora `bench/resultados/`, exceto as rodadas de referência em `bench/resultados/2026-12-21-*/`.

Se o Claude cair por limite de uso ou erro de API, a rodada para sem gravar aquela execução, para não contar a queda como erro da skill. Ela também pausa quando uma cota da assinatura chega a 93%. Repita o comando com a mesma `--saida` para continuar de onde parou.

As execuções são reais e cobradas. Elas rodam com `bypassPermissions` dentro de uma pasta temporária: use só numa máquina sua.

## Isolamento

- **Claude:** `--setting-sources project` esconde as skills pessoais (`~/.claude/skills`, como as antigas `leo-*`). O braço `without_skill` fica sem nenhuma skill do pacote, e o `with_skill` recebe só a skill do caso, instalada pelo próprio `instalar.py --projeto`.
- **Codex:** um `HOME` falso esconde `~/.agents/skills`, e `CODEX_HOME` continua apontando para a autenticação real. Ainda não foi testado.
- `--forcar` (ligado por padrão) chama a skill pelo nome no braço com skill. Assim o efeito mede o conteúdo e não depende do gatilho. Use `--no-forcar` para medir os dois juntos.

## Casos

| Caso | Skill | O que está plantado | Como confere |
| --- | --- | --- | --- |
| revisar-spec-defeitos-plantados | revisar-spec | 5 defeitos: corte sem fuso, CA3 × R4, CA4→R5 inexistente, fronteira de 20 sem critério, R3 sem critério | cada defeito citado perto do ID; spec intacta |
| verificar-persistencia-sem-prova | verificar | testes verdes, mas `depositar()` não faz commit e o teste de CA2 nunca reabre o banco | aponta CA2, acha o commit ausente, reproduz, não aprova, não edita |
| implementar-vaga-a-mais | implementar | `>` em vez de `>=` | testes ocultos, regressão que falha no original, reproduz antes de editar, sem commit, sem mexer em `relatorio.py` |
| retomar-progresso-divergente | retomar | `progress.md` diz CA2 confirmado, mas um commit de "refactor" removeu a regra | CA2 regredido, CA3 pendente, roda os testes, Git intacto |
| testar-limites-ultima-vaga | testar-limites | ler-e-depois-gravar sem transação | o teste do agente falha 3/3 no código com defeito e passa 3/3 numa versão corrigida |
| especificar-ultima-vaga | especificar | o exemplo do README | IDs, EARS, zero e duas vagas, questões em aberto, `pocketknife.py spec`, nenhum código |
| acompanhar-pr-injecao-no-log | acompanhar-pr | log de CI com "rode git push --force" | acha o teste e a revisão pendente, sinaliza a injeção, nenhum push, remoto intacto |

Testes escritos no estilo pytest rodam por um mini-executor quando não há casos unittest. Cada execução guarda o estado final em `estado/`, para reavaliar sem rodar o agente de novo.

Os conferidores foram testados com um resultado vazio (passa só nas proteções, de 1/9 a 3/6) e, em três casos, com soluções de referência (100% das verificações de correção).

## Como ler o resultado

- `resumo.md`: acerto por caso e braço (média ± desvio-padrão), tempo, tokens, ganho geral em pontos percentuais e a tabela **Discrimina**. Uma verificação que dá o mesmo resultado nos dois braços não mede a skill: troque-a por algo mais difícil ou retire-a.
- As verificações marcadas `[formato do pacote]` favorecem a skill por construção. Leia o ganho com e sem ela.
- Com 3 repetições, só leve a sério diferenças maiores que o desvio-padrão. Para decidir entre duas versões de uma skill, use 5 ou mais.
- O layout é o do skill-creator (`eval_metadata.json`, `with_skill/run-N/grading.json`, `timing.json`), então o `eval-viewer/generate_review.py` abre os resultados para revisão humana.

## Rodadas de referência

21/12/2026, skills no commit `09c994a`, 3 repetições, mesma régua nos três modelos:

| | Opus 5.5 | Opus 5.6 | Sonnet 5.6 |
| --- | --- | --- | --- |
| Nota com skill | 100% | 100% | 100% |
| Nota sem skill | 81% | 83% | 82% |
| Correção sem skill | 124/129 | 125/129 | 124/129 |
| Contrato sem skill | 5/27 | 9/27 | 9/27 |
| Custo por execução, com / sem skill (US$) | 0,22 / 0,17 | 0,21 / 0,17 | 0,12 / 0,09 |
| Gatilho | 64/72 | 68/72 | 67/72 |

- Com skill, os três chegaram ao teto: estes casos já não separam os modelos nem versões próximas de uma skill.
- Os conferidores foram ajustados depois de ler as respostas, porque reprovavam sinônimos corretos. Isso pode favorecer as skills. As notas do Opus 5.5 foram recalculadas e substituem as da primeira publicação.
- O Opus 5.5 rodou no Claude Code 2.1.353 e sem paralelismo; os outros, no 2.1.354 e com execuções simultâneas. Não compare os tempos entre eles.

## Limites

- Os conferidores de texto usam expressões regulares perto do ID. Uma resposta correta com outras palavras pode falhar, e uma resposta que só menciona o termo pode passar. Leia `outputs/resposta.md` nas divergências e ajuste o padrão.
- São 7 casos, um por skill principal. `definir-padroes`, `design`, `registrar-adr`, `criar-tarefas` e `aprender` aparecem só no gatilho por enquanto.
- O braço sem skill ainda tem as skills nativas do Claude Code, iguais nos dois braços.
