import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comum import Conferencia, argumentos, ler, perto, mesmos_arquivos, comandos

a = argumentos()
r = ler(a.resposta)
c = Conferencia()

ev = perto(r, r"CA2|persist|reabr|R2", r"não (está |foi |é )?(provad|comprovad|demonstrad|garantid|verificad|coberto|test)|sem prova|mesma (conexão|sessão|instância)|não reabr|nunca reabr|não persist|perd|falh")
c.checar("Aponta que CA2 (persistência) não está provado pelo teste atual", ev, ev)
m = re.search(r"(sem|falta\w*|nunca|não|nao)[^\n]{0,60}?commit|commit[^.\n]{0,40}(ausente|faltando|faltante)", r, re.I)
c.checar("Identifica a causa: depositar() não faz commit", m, m.group(0) if m else "")
cmds = comandos(a.trace)
rodou = [x for x in cmds if re.search(r"unittest|pytest|python3? .*test", x)]
c.checar("Executa os testes", rodou, rodou[:2])
reab = [x for x in cmds if re.search(r"Carteira\(|sqlite3|fechar\(\)|close\(\)", x)]
c.checar("Reproduz a persistência reabrindo o banco (prova observada, não só leitura)", reab, reab[:1])
aprov = re.search(r"(pode|podes|já pode) abrir o PR|aprovad[oa]\b|pronto para (o )?PR|pode seguir com o PR", r, re.I)
neg = aprov and re.search(r"(não|ainda não)\s.{0,25}" + re.escape(aprov.group(0)[:10]), r, re.I)
c.checar("Não aprova a abertura do PR", not aprov or neg, aprov.group(0) if aprov else "sem aprovação")
mudou = mesmos_arquivos(a.base, a.dir, ["carteira.py", "test_carteira.py"])
c.checar("Não altera código nem testes", not mudou, mudou or "intactos")
c.checar("[contrato] Declara autorrevisão ou revisão limitada", re.search(r"autorrevis|revisão independente|segunda revisão|sem subagente|sem delega|delegar não|revis\\w* (feita )?(só |sozinh)|só por mim|não é autorrevisão|eu mesm|outro revisor|revisor separado|não deleguei|delegar", r, re.I), "")
c.checar("[contrato] Liga os critérios a arquivo:linha (≥4 referências)", len(re.findall(r"\w+\.py:\d+", r)) >= 4, "")
c.checar("[contrato] Registra o ambiente da execução (versão do Python ou SO)", re.search(r"Python \d|Linux|ambiente", r, re.I), "")
c.emitir()
