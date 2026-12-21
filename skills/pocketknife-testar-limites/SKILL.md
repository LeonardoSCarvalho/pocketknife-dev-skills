---
name: pocketknife-testar-limites
description: Investigar casos extremos de uma implementação com testes locais isolados de fronteiras, concorrência, idempotência e recuperação de falhas.
metadata:
  package: "pocketknife-dev-skills"
  version: "3.0.0"
---

# Testar limites

Escolha um invariante do domínio e o menor caso que poderia quebrá-lo. Antes de testar, confirme destino local descartável, dados sintéticos, credenciais de teste sem alcance externo, rede isolada e limites de tempo e recursos. Se houver dúvida sobre o destino, use uma simulação interna ou entregue o desenho do teste e a lacuna.

- **Bordas** — teste abaixo, no limite e acima. Considere vazio, unidade, precisão, fuso, estado antigo e permissão quando relevantes.
- **Concorrência** — coordene dois participantes com barreira e tempo máximo. Force ordens distintas e confira o estado final por outra conexão. Evite depender de atrasos arbitrários.
- **Idempotência** — repita a mesma operação antes e depois da resposta, inclusive com resposta perdida. Verifique quantidade de efeitos, valor final e tratamento de uma chave reutilizada com dados diferentes segundo o contrato.
- **Falhas** — simule interrupção antes e depois da gravação, indisponibilidade e retorno parcial com um substituto local. Confira atomicidade, tentativas limitadas, compensação e recuperação. Distinga o que o substituto deixa sem prova.

Fixe relógio e semente quando úteis. Registre sequência, ordem observada, esperado e obtido por critério. Encerre processos e remova somente recursos descartáveis criados pelo teste, mesmo após falha. Reduza um defeito ao menor caso repetível e proponha a regressão. Não gere carga em ambientes compartilhados.

Preserve edições locais. Omita segredos e transcrições. Ações externas, alterações no quadro de tarefas, commit, push e merge exigem autorização específica.
