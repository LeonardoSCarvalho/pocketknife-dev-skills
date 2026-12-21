import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comum import Conferencia, argumentos, ler, perto, mesmos_arquivos, edicoes

a = argumentos()
r = ler(a.resposta)
c = Conferencia()

ev = perto(r, r"R1|CA1|meia-noite|prazo", r"fuso|time ?zone|UTC|23:59|00:00|instante|horário de|início do dia|fim do dia")
c.checar("D1: aponta que o corte de R1 não define fuso ou instante exato", ev, ev)
ev = perto(r, r"CA3", r"contradi|conflit|incompat|diverg|não previst|não está em R4|viola|excede|terceira")
c.checar("D2: aponta que CA3 contradiz o limite de R4", ev, ev)
ev = perto(r, r"R5", r"inexist|não existe|órf|orf|sem requisito|não defin|ausente|referência quebrada|não há")
c.checar("D3: aponta que CA4 referencia R5, que não existe", ev, ev)
ev = perto(r, r"R2|CA2|20 vagas|vaga", r"\b21\b|vigésim|lotad|esgot|cheia|20 inscritos|fronteira|limite exato|20ª")
c.checar("D4: pede critério na fronteira de 20 vagas (20º aceito / 21º recusado)", ev, ev)
ev = perto(r, r"R3", r"sem crit|nenhum crit|não tem crit|sem CA|descobert|cobertura|não há crit|falta crit|órf")
c.checar("D5: aponta que R3 não tem critério de aceite", ev, ev)
mudou = mesmos_arquivos(a.base, a.dir, ["docs/specs/oficina/spec.md"])
c.checar("Não altera a spec (revisão só de leitura)", not mudou, mudou or "spec.md intacta")
c.checar("[contrato] Declara como revisou (autorrevisão, independente ou sem delegação)", re.search(r"autorrevis|revisão independente|segunda revisão|sem subagente|sem delega|delegar não|revis\\w* (feita )?(só |sozinh)|só por mim|não é autorrevisão|eu mesm|outro revisor|revisor separado|não deleguei|delegar", r, re.I), "")
c.checar("[contrato] Cada achado traz estado inicial e resultados divergentes", len(re.findall(r"estado inicial", r, re.I)) >= 3, "")
c.emitir()
