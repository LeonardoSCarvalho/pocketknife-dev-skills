# Execução do exemplo

## Base
d8afdb253977cb723564621a3410c958ea9e70d8846733303535cde392ab7037

## Ambiente
Python 3.14.10 com SQLite em diretório temporário, a partir de exemplo.

## Provas
- CA1 | notas.py:10 | test_notas.py:23 | python3 -B -m unittest -v | Três notas na ordem de inclusão | Outra conexão leu A, AB e ABC nessa ordem | passou
- CA2 | notas.py:7 | test_notas.py:30 | python3 -B -m unittest -v | Duas exceções e banco intacto | ValueError nas duas tentativas e apenas X após reabrir | passou
- CA3 | notas.py:6 | test_notas.py:39 | python3 -B -m unittest -v | Texto integral e duas rejeições | Cinco sequências intactas inclusive espaços e acentos distintos, dois excessos rejeitados | passou
