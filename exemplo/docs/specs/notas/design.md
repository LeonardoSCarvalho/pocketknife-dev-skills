# Armazenamento local

A função `guardar(banco, texto)` recebe um caminho de teste e uma string.
Para CA1, insere em SQLite com parâmetro e encerra a conexão após a transação.
Para CA2, rejeita a entrada antes de abrir a conexão.
A base é nova e descartável. Não há migração de consumidores anteriores.
Se a validação falhar, interromper o ensaio e descartar somente a base temporária.
