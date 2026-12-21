#!/usr/bin/env bash
# Segundo commit: um "refactor" que removeu a regra de desconto sem atualizar progress.md.
set -eu
cat > carrinho.py <<'PY'
def total(precos):
    """Soma simples; regras de preço vão para outro módulo."""
    return sum(precos)
PY
git add carrinho.py
git commit -qm "refactor: simplifica carrinho"
