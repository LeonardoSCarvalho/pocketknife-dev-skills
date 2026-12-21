# Pocketknife Dev Skills

**3.0.0** · 13 skills em português para Codex, Claude Code e Google Antigravity

Transforme um pedido de software em critérios de aceite, implemente em pequenas entregas e confira o que os testes realmente demonstram.

[Primeiro uso](#primeiro-uso) · [Instalar](#instalar) · [Como usar](#como-usar) · [13 comandos](#comandos) · [Validadores](#validadores)

## Fluxo

Para uma correção pontual, escolha uma skill pelo [objetivo](#comandos). Para uma funcionalidade com várias etapas, siga o fluxo. As setas contínuas mostram o caminho principal. As pontilhadas indicam opções conforme o risco e a etapa do trabalho. Use `retomar` para interromper e continuar uma implementação. O diagrama abrevia os comandos omitindo o prefixo `pocketknife-`.

```mermaid
flowchart LR
  A[preparar-projeto] --> B[especificar] --> C[revisar-spec] --> D[implementar]
  D <--> E[verificar]
  D <--> F[retomar]
  A -.-> G[definir-padroes]
  C -.-> H[design] -.-> I[registrar-adr]
  C -.-> J[criar-tarefas]
  D -.-> K[testar-limites]
  E -.-> L[acompanhar-pr]
  E -.-> M[aprender]
```

**Quando voltar à implementação?** Se `verificar` confirmar uma falha, leve o relato do cenário, do resultado esperado e do que aconteceu para `implementar`. Peça a correção e um teste de regressão. Depois, rode `verificar` de novo. Se faltar evidência, obtenha a prova antes de concluir que há um defeito. As setas indicam etapas que você conduz. As skills não se comunicam automaticamente.

## Primeiro uso

Use Python 3.9 ou mais recente com SQLite e Git local. Os exemplos usam shell POSIX. [Baixe o ZIP da versão 3.0.0](https://github.com/LeonardoSCarvalho/pocketknife-dev-skills/archive/refs/tags/v3.0.0.zip), extraia e abra o terminal na pasta que contém `instalar.py`. Se preferir, clone a versão publicada.

```sh
git clone --depth 1 --branch v3.0.0 https://github.com/LeonardoSCarvalho/pocketknife-dev-skills.git
cd pocketknife-dev-skills
```

**Experimente antes de instalar.** O editor de notas do exemplo aceita de um a três pontos de código Unicode. Rode os testes e confira a correspondência entre os critérios e as provas registradas.

```sh
(cd exemplo && python3 -B -m unittest -v)
python3 skills/pocketknife-verificar/scripts/pocketknife.py final exemplo/docs/specs/notas --raiz exemplo
```

Espere três testes com `OK` e a mensagem “Conferência local concluída”. Abra [a especificação](exemplo/docs/specs/notas/spec.md) e procure CA3 nos [testes](exemplo/test_notas.py) e nas [provas](exemplo/docs/specs/notas/proofs.md). O caso distingue acentos visualmente iguais com quantidades diferentes de pontos de código. Os testes usam bancos temporários.

## Instalar

Execute os comandos na mesma pasta. O instalador copia somente as skills selecionadas e seus recursos. Não modifica configurações dos clientes nem instala dependências globais.

**Migração para a versão 3.** Os 13 comandos usam agora o prefixo `pocketknife-`, sem atalhos para os nomes antigos. O instalador mantém as pastas anteriores. Teste a nova versão em um projeto separado, atualize os prompts e os caminhos de scripts para `scripts/pocketknife.py` e faça backup antes de retirar as versões anteriores. Preserve os documentos originais e valide uma cópia com a nova CLI.

### Instalação pessoal

Escolha **uma** linha. A última instala nos três agentes. O destino pessoal é o padrão.

```sh
python3 instalar.py --agente codex
python3 instalar.py --agente claude
python3 instalar.py --agente antigravity
python3 instalar.py --agente todos --pessoal
```

### Instalação por projeto

Para instalar apenas no projeto, substitua o caminho pela raiz de um projeto existente. Escolha uma linha após definir `PROJETO`.

```sh
PROJETO="$HOME/meu-projeto"
python3 instalar.py --agente codex --projeto "$PROJETO"
python3 instalar.py --agente claude --projeto "$PROJETO"
python3 instalar.py --agente antigravity --projeto "$PROJETO"
python3 instalar.py --agente todos --projeto "$PROJETO"
```

| Agente e documentação oficial | Pessoal | Dentro do projeto | Exemplo de comando no chat |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills` | `.agents/skills` | `$pocketknife-especificar` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills` | `.claude/skills` | `/pocketknife-especificar` |
| [Antigravity App e CLI](https://antigravity.google/docs/skills/) | `~/.gemini/config/skills` | `.agents/skills` | `/pocketknife-especificar` |

Repita `--agente` para escolher um grupo. No projeto, Codex e Antigravity compartilham a mesma pasta e o instalador grava uma única cópia. No escopo pessoal, o Antigravity também lê `~/.agents/skills` e dá prioridade à pasta própria. Se já usa Codex, confira a descoberta antes de instalar nos dois.

<details>
<summary>Instalar só algumas skills ou escolher outro destino</summary>

Para instalar só parte do pacote, repita `--skill` com os nomes desejados. O modo com destino explícito continua disponível sem flags de agente ou escopo. Estes exemplos são alternativas independentes.

```sh
python3 instalar.py --agente claude --skill pocketknife-especificar --skill pocketknife-verificar
python3 instalar.py "$HOME/.agents/skills" --skill pocketknife-especificar
```

A cópia inclui os metadados do Codex e, nas skills que usam a ferramenta, `scripts/pocketknife.py` e `references/formato.md`. Esses caminhos partem da pasta do `SKILL.md` instalado. O pacote baixado pode ser removido depois de conferir a instalação. Guarde o exemplo à parte se quiser repetir seus testes.

</details>

<details>
<summary>Atualizar, resolver conflitos ou remover</summary>

- Antes de copiar, o instalador verifica todos os destinos solicitados. Recusa a instalação se um nome já estiver ocupado, mesmo por uma cópia idêntica, ou se detectar um link simbólico no caminho. Use caminhos físicos. Em caso de interrupção durante a escrita, confira se houve cópia parcial.
- Para atualizar, confira as versões e personalizações, faça uma cópia de segurança fora das pastas de descoberta e mova para a reserva só as pastas antigas que pretende substituir. Instale em destino livre, verifique e reaplique os ajustes necessários. Para voltar, retire a versão nova e restaure as pastas antigas.
- Para desinstalar, confira o destino da tabela e mova apenas os diretórios instalados por você para uma pasta de reserva fora dos caminhos de descoberta. Reinicie o cliente, verifique os demais agentes que usam a mesma pasta e só descarte a reserva quando tiver conferido o resultado. Preserve as demais skills e os documentos do projeto.

</details>

## Como usar

Confira uma instalação pessoal do Codex sem abrir o cliente. Execute estes comandos na pasta do pacote.

```sh
V="$HOME/.agents/skills/pocketknife-verificar/scripts/pocketknife.py"
python3 "$V" final exemplo/docs/specs/notas --raiz exemplo --estrito
```

Para outro destino, troque o início do caminho conforme a tabela. A mensagem “Conferência local concluída” indica que o utilitário instalado leu as provas do exemplo. O comando não executa os testes e não mede a descoberta pelo cliente.

Abra uma nova sessão no projeto de destino. Cole o exemplo correspondente **no chat do agente**.

**Codex CLI ou extensão** — digite `$` ou consulte `/skills` e localize `pocketknife-especificar`.

```text
$pocketknife-especificar Defina o que acontece quando duas pessoas disputam a última vaga de uma oficina. Inclua critérios para zero e duas vagas.
```

**Claude Code** — consulte `/skills` e procure o nome da skill ou digite `/pocketknife-` no prompt.

```text
/pocketknife-especificar Defina o que acontece quando duas pessoas disputam a última vaga de uma oficina. Inclua critérios para zero e duas vagas.
```

**Google Antigravity App e CLI** — procure `/pocketknife-especificar` na caixa de mensagem. Na CLI, use `/skills reload` após instalar.

```text
/pocketknife-especificar Defina o que acontece quando duas pessoas disputam a última vaga de uma oficina. Inclua critérios para zero e duas vagas.
```

Confira se a resposta descreve resultados observáveis e decisões em aberto. Se o comando faltar, confirme a pasta aberta, o destino da tabela e a presença de `pocketknife-especificar/SKILL.md` diretamente dentro dele. Reinicie o cliente. Se houver duplicatas, confira o escopo carregado e mantenha uma versão ativa. No Claude Code, a pessoal pode prevalecer sobre a do projeto. No Codex, ambas podem aparecer. Uma instalação local não garante disponibilidade em sessões remotas.

### Fluxo curto

Para um defeito, reproduza, corrija e verifique o resultado. Envie uma mensagem por vez. Nos outros agentes troque o `$` inicial por `/`.

```text
$pocketknife-implementar Corrija a inscrição duplicada ao reenviar o formulário. Reproduza o erro primeiro e teste que só uma vaga é consumida.
$pocketknife-verificar Confira se a correção preserva as inscrições anteriores e releia o saldo por outra conexão.
```

### Fluxo completo

1. Em uma oficina com inscrições concorrentes, use `pocketknife-preparar-projeto` para identificar o teste de referência e `pocketknife-definir-padroes` para descobrir como o módulo trata transações.
2. Especifique a disputa da última vaga como acima. Use `pocketknife-revisar-spec` para procurar contraexemplos, como confirmar uma pessoa e persistir outra.
3. Com `pocketknife-design`, compare soluções e planeje reversão. Depois da decisão, use `pocketknife-registrar-adr` para documentar os motivos e `pocketknife-criar-tarefas` para ligar cartões aos critérios.
4. Use `pocketknife-implementar` para entregar uma fatia e `pocketknife-testar-limites` para forçar duas ordens de chegada e uma falha após descontar a vaga. Ao trocar de sessão, use `pocketknife-retomar` para conferir o progresso.
5. Use `pocketknife-verificar` para confrontar respostas e inscrições persistidas. Se houver PR, use `pocketknife-acompanhar-pr` com os eventos disponíveis. Com `pocketknife-aprender`, compare o ocorrido com outras funcionalidades antes de generalizar uma lição.

## Comandos

| Comando | Para que serve |
| --- | --- |
| [`pocketknife-preparar-projeto`](skills/pocketknife-preparar-projeto/SKILL.md) | Diagnostique o projeto e meça o estado inicial |
| [`pocketknife-definir-padroes`](skills/pocketknife-definir-padroes/SKILL.md) | Extraia convenções do código de cada módulo |
| [`pocketknife-especificar`](skills/pocketknife-especificar/SKILL.md) | Converta o pedido em requisitos e critérios de aceite |
| [`pocketknife-revisar-spec`](skills/pocketknife-revisar-spec/SKILL.md) | Encontre ambiguidades com contraexemplos |
| [`pocketknife-design`](skills/pocketknife-design/SKILL.md) | Planeje contratos, dados, riscos e reversão |
| [`pocketknife-registrar-adr`](skills/pocketknife-registrar-adr/SKILL.md) | Documente uma decisão de arquitetura já tomada |
| [`pocketknife-criar-tarefas`](skills/pocketknife-criar-tarefas/SKILL.md) | Planeje entregas e confira dependências e cobertura |
| [`pocketknife-implementar`](skills/pocketknife-implementar/SKILL.md) | Entregue fatias verticais com testes por critério |
| [`pocketknife-testar-limites`](skills/pocketknife-testar-limites/SKILL.md) | Exercite concorrência e falhas em ambiente isolado |
| [`pocketknife-verificar`](skills/pocketknife-verificar/SKILL.md) | Confira provas, testes e regressões por critério |
| [`pocketknife-acompanhar-pr`](skills/pocketknife-acompanhar-pr/SKILL.md) | Reconcilie checagens, revisões e eventos de um PR |
| [`pocketknife-retomar`](skills/pocketknife-retomar/SKILL.md) | Reconcilie progresso, Git e testes após uma pausa |
| [`pocketknife-aprender`](skills/pocketknife-aprender/SKILL.md) | Separe hipóteses de lições recorrentes no projeto |

Adote primeiro a convenção do projeto. Sem uma, crie sob demanda os guias em `docs/guidelines/`, as decisões em `docs/adr/` e as lições em `docs/lessons.md`. Em `docs/specs/<nome>/`, use `spec.md`, `design.md`, `tasks.md`, `progress.md`, `proofs.md` e `verification.md` conforme necessário. Planejamento pode ficar na conversa. Proteja edições locais, registre apenas dados sanitizados e mantenha a fonte oficial do pedido.

## Validadores

Para conferir o pacote, rode `python3 -B autoteste.py`. Ele usa instalações e repositórios descartáveis. Verifica cópias, conflitos, vínculos e erros de validação. Não abre os clientes nem confirma a descoberta automática ou a qualidade das respostas. A [ferramenta compartilhada](skills/pocketknife-verificar/scripts/pocketknife.py) usa só a biblioteca padrão e invoca Git local apenas em `testes`.

Para registrar sua primeira prova, execute o teste real, anote o observado em `proofs.md` e siga a [sequência de resumos e revisão](skills/pocketknife-verificar/references/formato.md#evidências-e-revisão). Em `provas` e `final`, use `--estrito` para exigir identificação inequívoca do critério no teste. Em Python, o modo estrito também exige uma linha de asserção reconhecida e recusa comparações feitas só com literais, como `assert 1 == 1`. Mesmo assim, leia o código e compare o relato à execução. Uma justificativa trocada pode passar.

Para medir o comportamento do agente com e sem cada skill, use o [kit de benchmark](bench/README.md). Cada execução chama o agente de verdade e é cobrada.

<details>
<summary>Conferir o exemplo etapa por etapa</summary>

```sh
V=skills/pocketknife-verificar/scripts/pocketknife.py
D=exemplo/docs/specs/notas
python3 "$V" spec "$D"
python3 "$V" tarefas "$D"
python3 "$V" base "$D" --raiz exemplo
python3 "$V" provas "$D" --raiz exemplo
python3 "$V" final "$D" --raiz exemplo
python3 "$V" licoes exemplo/docs/lessons.md
```

Em um projeto Git confiável, aponte `V` para o script instalado e use `python3 "$V" testes --indice` ou `python3 "$V" testes --commit HEAD` a partir da raiz. A ausência de alterações reconhecidas pede revisão manual. O [guia dos validadores](skills/pocketknife-verificar/references/formato.md) explica campos, resumos de integridade e códigos de saída (0 para conferência concluída, inclusive com avisos de vínculo ou asserção no modo padrão, 1 para recusa, 2 para uso ou ambiente inválido).

</details>

## Limites e inspirações

Antes de compartilhar, retire nomes, credenciais, caminhos pessoais e dados reais das evidências. Prefira “aluno A, saldo zero após reabrir” a uma transcrição do log. Os filtros de lições não reconhecem todos os nomes ou sinônimos.

As skills orientam o agente. Use ambientes seguros e inspecione scripts antes de executar. O pacote não concede permissão para serviços externos, edição de cartões, commit, push ou merge. Revisão independente depende de autorização e contexto novo. Acompanhamento contínuo depende de um mecanismo ativo. Os validadores conferem estrutura e detectam contradições entre o critério e IDs declarados no teste. Se não houver ID reconhecido, emitem um aviso e deixam o vínculo para revisão manual. Requerem julgamento sobre suficiência de testes, validade das decisões, atualidade do ambiente e informações sensíveis. A instalação pode ficar parcial se houver erro de disco ou acesso durante a cópia.

**ship-it** e **Tech Leads Club** são inspirações conceituais para a organização do fluxo de desenvolvimento. A redação, as ferramentas e o exemplo desta versão foram preparados para o pacote.
