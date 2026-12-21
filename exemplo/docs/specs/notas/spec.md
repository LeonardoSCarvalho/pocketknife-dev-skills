# Notas curtas

## Objetivo
Quem usa o editor local consegue guardar uma nota curta e relê-la.

## Limites
A função recebe uma string. O comprimento conta pontos de código Unicode, de um a três inclusive.

## Fora do escopo
Edição, sincronização e interface gráfica.

## Decisões
Para este exercício, espaços contam e não há normalização. Sem decisões abertas.

## Requisitos
- R1 | Quando receber texto de tamanho válido, o editor deve gravá-lo uma única vez sem alterar o conteúdo.
- R2 | Se o tamanho for inválido, então o editor deve lançar ValueError e preservar as notas.

## Critérios
- CA1 | R1 | Banco novo | Guardar A, AB e ABC | Outra conexão lê as três notas na ordem original
- CA2 | R2 | Existe apenas X | Tentar vazio e ABCD | Cada chamada lança ValueError e só X permanece
- CA3 | R1, R2 | Banco novo | Guardar espaços, acentos compostos e decompostos e emoji, depois tentar quatro pontos de código | Preservar as sequências válidas exatamente e rejeitar os excessos sem escrever

## Fatias
- F1 | CA1 | Salvar e reler notas válidas
- F2 | CA2, CA3 | Recusar notas inválidas mantendo o conteúdo anterior
