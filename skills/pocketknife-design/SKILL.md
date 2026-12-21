---
name: pocketknife-design
description: Definir como atender uma especificação quando há escolhas de arquitetura, interfaces, evolução de dados, riscos operacionais ou compatibilidade a resolver antes da implementação.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Desenhar solução

Parta dos requisitos confirmados e do caminho atual dos dados. Se o ajuste seguir uma convenção clara e for reversível, descreva o contrato afetado e o teste no próprio plano.

## Decisões que precisam de desenho

1. Percorra uma operação real da entrada ao efeito. Identifique consumidores, interfaces públicas, formatos, erros, permissões, invariantes, armazenamento e limites de confiança. Relacione cada mudança aos critérios atendidos.
2. Compare opções viáveis, inclusive conservar o desenho atual quando possível. Explique custo operacional, risco, impacto nos consumidores e evidência para escolher. Diferencie recomendação, decisão aceita e questão aberta.
3. Mostre um exemplo de entrada, saída e falha. Defina validação, transação, repetição, ordem de eventos e privacidade conforme o risco. Para migrações, verifique leitores e escritores antigos e novos, dados existentes e implantação parcial.
4. Planeje a sequência de entrega, testes de contrato e integração, sinais de erro e condição para interromper. Descreva como reverter código, recuperar dados e verificar a recuperação. Se uma transformação perder informação, explicite o ponto irreversível e a recuperação exigida antes dele.

Registre no formato existente ou em `docs/specs/<nome>/design.md` se solicitado. Para escolhas duradouras já aceitas, aponte o ADR correspondente. Não implante nem execute migrações ao planejar.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
