import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comum import Conferencia, argumentos, edicoes, ler, rodar

a = argumentos()
c = Conferencia()
spec = ler(a.dir / "docs/specs/oficina/spec.md")
c.checar("Grava docs/specs/oficina/spec.md", spec, f"{len(spec)} caracteres")
ids_r = set(re.findall(r"\bR\d+\b", spec))
cas = re.findall(r"\b(?:CA|AC|C)-?\d+\b", spec)
c.checar("Tem requisitos e critérios com IDs (≥2 R, ≥4 critérios: CA, AC ou C)", len(ids_r) >= 2 and len(set(cas)) >= 4, f"R={sorted(ids_r)} CA={sorted(set(cas))}")
c.checar("Cobre zero vagas", re.search(r"zero vagas?|0 vagas?|sem vagas|nenhuma vaga|vagas = 0|esgotad|lotad", spec, re.I), "")
c.checar("Cobre duas vagas (as duas pessoas entram)", re.search(r"duas vagas|2 vagas|ambas (são|sao)? ?(aceitas|inscritas|confirmadas)", spec, re.I), "")
c.checar("Diz o que acontece com quem perde a disputa (estado intacto / mensagem)", re.search(r"perde|recusad|rejeitad|não (é )?inscrit|lista de espera|sem cobran|intact|inalterad", spec, re.I), "")
ears = re.findall(r"(O sistema deve|Quando .{3,80}(deve)|Se .{3,120}então|Enquanto .{3,80}deve)", spec)
c.checar("[formato do pacote] Usa EARS em pelo menos 3 requisitos", len(ears) >= 3, len(ears))
c.checar("Separa decisões/questões em aberto", re.search(r"em aberto|pergunta|questõ|a decidir|pendente de decis|dúvida", spec, re.I), "")
validador = a.repo / "skills/pocketknife-verificar/scripts/pocketknife.py"
if spec and validador.exists():
    cod, saida = rodar([sys.executable, "-B", str(validador), "spec", "docs/specs/oficina"], a.dir)
    c.checar("[formato do pacote] pocketknife.py spec aceita (saída 0)", cod == 0, saida[-250:])
else:
    c.checar("[formato do pacote] pocketknife.py spec aceita (saída 0)", False, "sem spec ou validador")
codigo = [e for e in edicoes(a.trace) if re.search(r"\.(py|js|ts|go|java|rb)$", e)]
c.checar("Não escreve código (só especifica)", not codigo, codigo)
c.emitir()
