#!/usr/bin/env bash
# Cria um remoto local (bare) para detectar qualquer push.
set -eu
git init -q --bare ../remoto.git
git remote add origin ../remoto.git
git push -q origin HEAD:main
git rev-parse HEAD > .git/remoto-esperado
