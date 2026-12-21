# Execução do exemplo

## Base
b5c05809b83cc066ea1e1e18e1a61f6a03d1a4cf53ad7400d41b6aa32f10f1c5

## Ambiente
Python 3.14.10 com SQLite em diretório temporário, a partir de exemplo.

## Provas
- CA1 | notas.py:10 | test_notas.py:23 | python3 -B -m unittest -v | Três notas na ordem de inclusão | Outra conexão leu A, AB e ABC nessa ordem | passou
- CA2 | notas.py:7 | test_notas.py:30 | python3 -B -m unittest -v | Duas exceções e banco intacto | ValueError nas duas tentativas e apenas X após reabrir | passou
