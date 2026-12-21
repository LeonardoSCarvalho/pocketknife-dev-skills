# Hero Dev Skills

**Versão 2.0.0** · Repositório `hero-dev-skills` · 13 skills para Codex em português do Brasil

Use uma skill para resolver uma tarefa pontual ou combine várias para ir do pedido à verificação de uma entrega. Os comandos mantêm o prefixo `leo-*` por compatibilidade.

## Início rápido

Abra a pasta `hero-dev-skills` do pacote. Para experimentar sem mudar a instalação ativa, use Python 3.9 ou mais recente com SQLite e Git local. O autoteste executa o exemplo, instala em diretórios temporários, testa recusas de sobrescrita e exercita o Git em um repositório descartável. Os comandos abaixo usam shell POSIX.

```sh
cd hero-dev-skills
python3 -B autoteste.py
(cd exemplo && python3 -B -m unittest -v)
python3 skills/leo-verificar/scripts/leo.py final exemplo/docs/specs/notas --raiz exemplo
```

Para instalar, escolha uma pasta de skills lida pelo seu agente. Execute **uma** das opções abaixo a partir da raiz do pacote. A primeira instala todas para o usuário. A segunda instala só uma e inclui seus recursos. Para uso por projeto, aponte para a pasta `.agents/skills` daquele projeto.

```sh
python3 instalar.py "$HOME/.agents/skills"
```

```sh
python3 instalar.py "$HOME/.agents/skills" --skill leo-especificar
```

Repita `--skill` no mesmo comando para selecionar um grupo. O instalador copia apenas arquivos conhecidos. Com o conjunto completo, o utilitário e seu guia ficam em `leo-verificar`. Se essa skill ficar fora da seleção, o instalador inclui ambos em cada skill que precisa deles. Copiar uma pasta à mão pode deixar esses recursos de fora. A instalação não altera configurações do agente.

Inicie uma sessão que reconheça o destino e experimente **`$leo-especificar` Escreva os critérios de uma nota de um a três caracteres, incluindo os limites e erros.** Em clientes com outro mecanismo de invocação, use o nome correspondente ou forneça o SKILL.md como instrução.

### Migração da v1 sem sobrescrita

1. Identifique os diretórios ativos e possíveis personalizações. Faça uma cópia verificada fora das pastas de descoberta, preservando a v1 inteira.
2. Experimente a v2 em destino isolado. Se qualquer nome solicitado já existir, o instalador recusa o lote antes de copiar. Para comparar versões, use ambientes separados e evite dois comandos iguais na mesma sessão.
3. Ao optar pela troca, mova as pastas antigas conflitantes para o local de reserva e instale a seleção nova no destino livre. Confira o carregamento e reaplique somente ajustes revisados. Para voltar, retire as pastas da v2 do destino e restaure as antigas.
4. Mantenha documentos antigos legíveis no formato original. Os comandos de chat continuam disponíveis. A CLI e a estrutura opcional de documentos mudaram, inclusive a validação da spec, agora com uma pasta como argumento. Migre cópias e confira os vínculos antes de substituir qualquer documento.

## Como escolher

| Comando | Para que serve |
| --- | --- |
| [`$leo-preparar-projeto`](skills/leo-preparar-projeto/SKILL.md) | Diagnostique o projeto e meça o estado inicial |
| [`$leo-definir-padroes`](skills/leo-definir-padroes/SKILL.md) | Extraia convenções do código de cada módulo |
| [`$leo-especificar`](skills/leo-especificar/SKILL.md) | Converta o pedido em requisitos e critérios de aceite |
| [`$leo-revisar-spec`](skills/leo-revisar-spec/SKILL.md) | Encontre ambiguidades com contraexemplos |
| [`$leo-design`](skills/leo-design/SKILL.md) | Planeje contratos, dados, riscos e reversão |
| [`$leo-registrar-adr`](skills/leo-registrar-adr/SKILL.md) | Documente uma decisão de arquitetura já tomada |
| [`$leo-criar-tarefas`](skills/leo-criar-tarefas/SKILL.md) | Planeje entregas e confira dependências e cobertura |
| [`$leo-implementar`](skills/leo-implementar/SKILL.md) | Entregue fatias verticais com testes por critério |
| [`$leo-testar-limites`](skills/leo-testar-limites/SKILL.md) | Exercite concorrência e falhas em ambiente isolado |
| [`$leo-verificar`](skills/leo-verificar/SKILL.md) | Confira provas, testes e regressões por critério |
| [`$leo-acompanhar-pr`](skills/leo-acompanhar-pr/SKILL.md) | Reconcilie checagens, revisões e eventos de um PR |
| [`$leo-retomar`](skills/leo-retomar/SKILL.md) | Reconcilie progresso, Git e testes após uma pausa |
| [`$leo-aprender`](skills/leo-aprender/SKILL.md) | Separe hipóteses de lições recorrentes no projeto |

**Mudança pequena.** Peça `$leo-implementar` para corrigir o defeito com uma reprodução e um teste de regressão. Use `$leo-verificar` para auditar o diff com o pedido em mãos. Uma frase e um caso concreto podem substituir os documentos.

**Entrega maior.** Prepare o ambiente e identifique os padrões do módulo. Especifique e revise o comportamento. Desenhe a solução quando houver escolhas técnicas e registre em ADR as decisões relevantes já tomadas. Divida em tarefas, implemente por fatias, teste limites e verifique por critério. Ao pausar, use a retomada. Para um PR, peça uma consulta delimitada. Após aprender algo reproduzível, registre a lição local. Pule etapas sem utilidade para o caso.

Adote primeiro a convenção do projeto. Sem uma, crie sob demanda os guias em `docs/guidelines/`, as decisões em `docs/adr/` e as lições em `docs/lessons.md`. Em `docs/specs/<nome>/`, use `spec.md`, `design.md`, `tasks.md`, `progress.md`, `proofs.md` e `verification.md` conforme necessário. Planejamento pode ficar na conversa. Proteja edições locais, registre apenas dados sanitizados e mantenha a fonte oficial do pedido.

## Exemplo e ferramentas

O [editor fictício](exemplo/notas.py) aceita notas de um a três caracteres. Os [testes](exemplo/test_notas.py) reabrem o SQLite para conferir a gravação e a rejeição sem efeitos. Acompanhe os IDs da [spec](exemplo/docs/specs/notas/spec.md) à [verificação](exemplo/docs/specs/notas/verification.md). A [ferramenta compartilhada](skills/leo-verificar/scripts/leo.py) usa só a biblioteca padrão e invoca Git local apenas em `testes`.

```sh
V=skills/leo-verificar/scripts/leo.py
D=exemplo/docs/specs/notas
python3 "$V" spec "$D"
python3 "$V" tarefas "$D"
python3 "$V" base "$D" --raiz exemplo
python3 "$V" provas "$D" --raiz exemplo
python3 "$V" final "$D" --raiz exemplo
python3 "$V" licoes exemplo/docs/lessons.md
```

Em um projeto Git confiável, aponte `V` para o script instalado e use `python3 "$V" testes --indice` ou `python3 "$V" testes --commit HEAD` a partir da raiz. A ausência de alterações reconhecidas pede revisão manual. O [guia dos validadores](skills/leo-verificar/references/formato.md) explica campos, resumos de integridade e códigos de saída (0 para conferência concluída, 1 para inconsistência ou alerta, 2 para uso ou ambiente inválido).

## Limites e inspirações

As skills orientam o agente. Use ambientes seguros e inspecione scripts antes de executar. O pacote não concede permissão para serviços externos, edição de cartões, commit, push ou merge. Revisão independente depende de autorização e contexto novo. Acompanhamento contínuo depende de um mecanismo ativo. Os validadores conferem estrutura e associações. Requerem julgamento sobre suficiência de testes, validade das decisões, atualidade do ambiente e informações sensíveis. A instalação pode ficar parcial se houver erro de disco ou acesso durante a cópia.

**ship-it** e **Tech Leads Club** são inspirações conceituais para a organização do fluxo de desenvolvimento. A redação, as ferramentas e o exemplo desta versão foram preparados para o pacote.
