# Inscrição em oficinas

## Objetivo
Pessoas cadastradas conseguem se inscrever em oficinas presenciais com vagas limitadas.

## Requisitos
- R1 | O sistema deve aceitar inscrições até a meia-noite do dia anterior à oficina.
- R2 | O sistema deve limitar cada oficina a 20 vagas.
- R3 | Quando uma pessoa cancelar a inscrição, o sistema deve liberar a vaga.
- R4 | O sistema deve permitir no máximo 2 inscrições ativas por pessoa.

## Critérios
- CA1 | R1 | Oficina no dia 10 | Inscrever-se no dia 9 às 15h | Inscrição aceita
- CA2 | R2 | Oficina com 19 inscritos | Nova inscrição | Inscrição aceita
- CA3 | R4 | Pessoa com 2 inscrições ativas | Inscrever-se em outra oficina | Inscrição aceita e a mais antiga é cancelada
- CA4 | R5 | Oficina cancelada pela organização | Cancelamento | Inscritos recebem e-mail

## Fatias
- F1 | CA1, CA2 | Inscrição com prazo e limite
- F2 | CA3, CA4 | Regras por pessoa e avisos
