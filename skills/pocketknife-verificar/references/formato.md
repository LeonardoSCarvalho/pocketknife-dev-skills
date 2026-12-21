# Pocketknife Dev Skills 3.0.0 · Conferências locais

Use Python 3.9+ com biblioteca padrão. A partir da raiz do projeto, defina `V` como caminho do `scripts/pocketknife.py` instalado e `D` como diretório da funcionalidade. O instalador inclui o script e este guia em cada skill que os utiliza. No código-fonte, use os recursos de `pocketknife-verificar`.

```sh
D=docs/specs/notas
python3 "$V" spec "$D"
python3 "$V" tarefas "$D"
python3 "$V" testes --indice
python3 "$V" testes --commit HEAD
python3 "$V" base "$D"
python3 "$V" provas "$D"
python3 "$V" final "$D"
python3 "$V" licoes docs/lessons.md
```

**Saídas** — 0 para conferência estrutural concluída, 1 para ausência de arquivo, inconsistência ou alerta que exige revisão (inclusive consulta Git recusada), 2 para argumentos inválidos, erro de acesso, codificação, tempo excedido ou ferramenta ausente. A primeira inconsistência interrompe a conferência. `base` com saída 0 apenas calcula um resumo, inclusive de um ensaio que falhou. Os comandos não escrevem registros nem executam o conteúdo dos documentos.

## Formato opcional

Markdown UTF-8 com título `#` opcional e as seções `##` indicadas, uma vez cada. Use linhas sem blocos de código. Em registros iniciados por hífen, separe campos por barra vertical, sem barras internas. IDs usam prefixo e inteiro positivo sem zero inicial. Referências múltiplas usam vírgula. Evite marcadores provisórios como TODO, pendente ou reticências. Confira semanticamente regras, decisões pendentes e resultados.

**spec.md** exige Objetivo, Limites, Fora do escopo e Decisões com texto, mais três seções de registros. Cada requisito precisa de critério e cada critério de fatia.

```md
## Requisitos
- R1 | Quando receber uma nota válida, o editor deve guardá-la.
## Critérios
- CA1 | R1 | Banco novo | Salvar A | Outra conexão lê apenas A
## Fatias
- F1 | CA1 | Gravar e reler a primeira nota
```

**tasks.md** usa a seção Tarefas. Cada linha informa ID, critérios, dependências (hífen se nenhuma), resultado e teste. Exemplo de linha para uma tarefa dependente de T1, que precisa existir no mesmo arquivo.

```md
- T2 | CA1, CA2 | T1 | Recusar excesso sem alterar a nota | Reabrir após rejeição
```

`tarefas` confere também a spec, cobre todos os critérios e sugere uma ordem sem ciclos. Os critérios podem participar de várias entregas.

## Evidências e revisão

Para `base`, `provas` e `final`, use `--raiz CAMINHO` se o projeto começar fora do diretório atual. A pasta da funcionalidade precisa estar dentro dele. Só analise material local confiável e não sensível. Referencie arquivos de texto regulares da raiz, sem links ou travessia, com linha positiva não vazia. Nomes aceitam letras, números, espaço interno, ponto, hífen e sublinhado.

1. Execute os ensaios seguros e escreva **proofs.md**. Informe um ambiente e uma prova por CA com implementação, teste, comando para reprodução, esperado, observado e estado (`passou`, `falhou` ou `inconclusivo`). Se faltar prova, registre a lacuna no parecer e mantenha a validação pendente. Não invente referências para preencher a linha.
2. Rode `base` e substitua a linha `calcular` pelo resumo retornado. O cálculo SHA-256 inclui spec, tarefas e desenho quando presentes, arquivos inteiros apontados e texto das provas exceto o próprio resumo. Os documentos precisam refletir a versão realmente testada. Se algo mudar, investigue e repita os testes afetados antes de recalcular.
3. Rode `provas`. Só uma base atual com vínculos sem contradições explícitas e todos os estados positivos produz o segundo resumo. Cole-o em **verification.md** após a revisão, na seção Provas.
4. Execute `final`. Este comando repete as conferências de provas, verifica o segundo resumo e exige resultados completos. Identifique Revisão como `autorrevisão` ou `independente`. Só declare ausência de lacunas e parecer positivo quando sustentados pelas observações. Em caso de falha, substitua os campos por conclusões honestas e espere saída 1.

```md
## Base
calcular
## Ambiente
Teste local com SQLite temporário
## Provas
- CA1 | notas.py:10 | test_notas.py:23 | python3 -B -m unittest | Uma nota | Outra conexão leu apenas A | passou
```

```md
## Provas
Cole aqui o resumo retornado por provas
## Revisão
autorrevisão
## Resultados
- CA1 | comprovado | A lista relida contém exatamente a nota inserida
## Lacunas
Nenhuma no escopo
## Parecer
Verificado
```

### Vínculo entre critério e teste

Em Python, inclua o ID separado por sublinhados no nome do teste, como `test_ca1_reserva` ou `test_ca1_ca2`. Aponte para a asserção dentro da função. Em qualquer linguagem, também é possível terminar a linha indicada com `# criterios: CA1` ou `// criterios: CA1, CA2` conforme a sintaxe local.

`provas` e `final` recusam um ID que contradiz qualquer dessas declarações, mesmo com resumos novos. O mesmo marcador no fim da linha de implementação também é conferido quando presente. `base` apenas calcula o primeiro resumo. A análise Python usa a sintaxe aceita pelo interpretador local.

Sem ID reconhecido no teste ou com vários IDs sem distinção da asserção, a conferência padrão emite um aviso em stderr e pode terminar com código 0 para compatibilidade. Com `--estrito`, ambos os casos retornam 1. Para diferenciar as asserções de um teste compartilhado, marque cada linha referenciada com um único CA. O exemplo abaixo imprime o resumo em stdout e separa os diagnósticos em um arquivo local. Use um nome livre e revise o arquivo antes de compartilhá-lo.

```sh
python3 "$V" provas "$D" --estrito 2>avisos-locais.txt
python3 "$V" final "$D" --estrito
```

Linhas de teste iniciadas por `#` ou `//` são recusadas. Em Python, o verificador reconhece `assert` e chamadas com nomes de métodos de asserção de `unittest.TestCase`. Em condições e comparações simples, descarta expressões formadas apenas por literais, coleções literais e operadores. A mensagem opcional não conta como valor testado. Asserções de exceções, avisos e logs podem verificar efeitos do bloco.

- `assert 1 == 1` e `self.assertTrue(True, msg=detalhe)` geram aviso no modo padrão e recusa no estrito.
- `assert saldo() == 0` e `self.assertEqual(resposta.status, 200)` contêm uma chamada ou leitura de estado, por isso passam por esse filtro.

A análise lê a sintaxe sem executar expressões. Pode ignorar aliases legítimos ou aceitar uma chamada que sempre devolve o mesmo valor. Uma asserção não reconhecida gera aviso no modo padrão e recusa no estrito. Outras linguagens dependem da marcação de IDs e da inspeção manual.

Mesmo no modo estrito, compare cada observação e justificativa à execução real. O significado de texto livre e o vínculo de uma linha de implementação sem marcador ficam para a revisão humana.

Os resumos detectam mudanças no texto, tratando CRLF e LF como equivalentes e ignorando o BOM inicial. Use linhas distintas para implementação e teste. Os resumos não autenticam autoria ou execução e não cobrem dependências não referenciadas, ambiente real, mudanças só de revisão Git ou o significado das asserções. Compare esses itens manualmente.

## Testes em Git

Use Git local atualizado em repositório confiável. `--indice` examina só o preparado, inclusive antes do primeiro commit. `--commit` aceita HEAD ou hash hexadecimal local de pelo menos sete caracteres. Revise merges manualmente. A comparação desabilita diffs externos e conversores de texto. Não use em repositório parcial com objetos ausentes ou filtros locais não confiáveis.

A heurística reconhece extensões comuns e nomes como `test_notas.py`, `x.test.ts`, `x_test.go` e diretórios tests ou specs. Sinaliza falta de alterações reconhecidas, remoções, desativação aparente e ausência de adições úteis. Pode sinalizar uma refatoração legítima ou aceitar um auxiliar como teste. Leia o diff e confronte cada CA com as asserções. Testes existentes podem bastar, documente a justificativa. Este comando não prepara arquivos nem cria commit.

## Lições

`licoes` lê um registro no formato abaixo e agrupa por chave. Use identificadores genéricos em minúsculas separados por hífen. Mantenha a mesma formulação para a mesma chave. O utilitário rejeita pares repetidos, textos normalizados duplicados em chaves distintas e alguns padrões sensíveis. Não detecta todos os segredos nem sinônimos. Remova dados sensíveis antes de gravar. Duas funcionalidades diferentes indicam recorrência para revisão humana.

```md
## Ocorrências
- releitura | notas | Reabrir para testar a gravação | Nova conexão leu a nota
- releitura | favoritos | Reabrir para testar a gravação | Outra sessão revelou perda do favorito
```
