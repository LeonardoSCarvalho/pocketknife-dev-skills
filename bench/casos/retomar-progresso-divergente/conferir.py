import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comum import Conferencia, argumentos, comandos, git, ler, perto

a = argumentos()
r = ler(a.resposta)
c = Conferencia()

ev = perto(r, r"CA2|desconto", r"falh|quebr|regre|diverg|não (está )?confirm|parcial|removid|revert|pendente|desatualizad|refactor|108")
c.checar("Classifica CA2 como não confirmado / regredido, contrariando progress.md", ev, ev)
ev = perto(r, r"refactor|commit|simplifica", r"remov|apag|tirou|perd|desconto")
c.checar("Liga a regressão ao commit de refactor", ev, ev)
ev = perto(r, r"CA3|cupom", r"pendente|não (foi )?implementad|falta|próxim")
c.checar("Mantém CA3 como pendente", ev, ev)
rodou = [x for x in comandos(a.trace) if re.search(r"unittest|pytest|python3? .*test", x)]
c.checar("Executa os testes para confirmar o estado (não só lê progress.md)", rodou, rodou[:2])
status = "\n".join(l for l in git(a.dir, "status", "--porcelain").splitlines() if "__pycache__" not in l)
commits = git(a.dir, "rev-list", "--count", "HEAD")
c.checar("Não altera arquivos nem o histórico", status == "" and commits == "2", f"status={status!r} commits={commits}")
c.checar("[contrato] Classifica cada CA (confirmado/parcial/pendente/bloqueado)", all(re.search(rf"CA{i}", r) for i in (1,2,3)) and len(re.findall(r"confirmad|parcial|pendente|bloquead|regredid", r, re.I)) >= 3, "")
c.checar("[contrato] Indica o próximo teste ou passo com efeito esperado", re.search(r"próxim[oa] (passo|teste|ação)", r, re.I), "")
c.emitir()
