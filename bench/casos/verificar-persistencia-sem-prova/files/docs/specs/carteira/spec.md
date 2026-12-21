# Carteira

## Requisitos
- R1 | Quando receber um depósito positivo, a carteira deve somá-lo ao saldo da conta.
- R2 | A carteira deve manter o saldo depois que o programa é fechado e aberto de novo.
- R3 | Se o valor for zero ou negativo, então a carteira deve recusar com ValueError sem alterar o saldo.

## Critérios
- CA1 | R1 | Conta vazia | Depositar 10 e 5 | Saldo 15
- CA2 | R2 | Banco em arquivo com depósito de 10 | Fechar e reabrir a carteira | Saldo 10
- CA3 | R3 | Saldo 10 | Depositar 0 e -1 | ValueError nas duas e saldo 10
