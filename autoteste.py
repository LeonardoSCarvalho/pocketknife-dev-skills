"""Exercita o pacote em diretórios temporários, sem dependências de terceiros."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from instalar import FERRAMENTAS, SKILLS


RAIZ = Path(__file__).resolve().parent
PYTHON = [sys.executable, "-B"]
FERRAMENTA = Path("scripts/leo.py")


class Pacote(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="hero dev skills ")
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.projeto = self.temp / "notas"
        shutil.copytree(RAIZ / "exemplo", self.projeto)
        self.pasta = self.projeto / "docs/specs/notas"
        self.versao = RAIZ / "skills/leo-verificar" / FERRAMENTA
        self.ambiente = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.ambiente.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                             GIT_AUTHOR_NAME="Teste", GIT_COMMITTER_NAME="Teste",
                             GIT_AUTHOR_EMAIL="teste@example.invalid",
                             GIT_COMMITTER_EMAIL="teste@example.invalid")

    def executar(self, *args, codigo=0):
        proc = subprocess.run(args, cwd=self.projeto, env=self.ambiente,
                              capture_output=True, text=True, timeout=40)
        self.assertEqual(proc.returncode, codigo, proc.stderr + proc.stdout)
        return proc.stdout + proc.stderr

    def validar(self, comando, *args, codigo=0):
        return self.executar(*PYTHON, self.versao, comando, *(args or [self.pasta]), codigo=codigo)

    def alterar(self, nome, antes, depois):
        caminho = self.pasta / nome
        texto = caminho.read_text(encoding="utf-8")
        self.assertIn(antes, texto)
        caminho.write_text(texto.replace(antes, depois, 1), encoding="utf-8")

    def test_instalacao(self):
        alvo = self.temp / "skills"
        instalar = [*PYTHON, RAIZ / "instalar.py", alvo]
        self.executar(*instalar)
        self.assertEqual(len(SKILLS), 13)
        self.assertEqual({d.name for d in alvo.iterdir()}, set(SKILLS))
        for nome in SKILLS:
            for item in ("SKILL.md", "agents/openai.yaml"):
                self.assertEqual((alvo / nome / item).read_bytes(),
                                 (RAIZ / "skills" / nome / item).read_bytes())
        self.versao = alvo / "leo-verificar" / FERRAMENTA
        self.executar(*PYTHON, "-m", "unittest", "-v")
        for comando in ("spec", "tarefas", "base", "provas", "final"):
            self.validar(comando)
        self.validar("licoes", "docs/lessons.md")

    def test_individual(self):
        for nome in sorted(FERRAMENTAS):
            alvo = self.temp / nome
            self.executar(*PYTHON, RAIZ / "instalar.py", alvo, "--skill", nome)
            self.versao = alvo / nome / FERRAMENTA
            self.validar("final")
            self.assertTrue((alvo / nome / "references/formato.md").is_file())

    def test_preserva_anterior(self):
        antigo = self.temp / "skills/leo-verificar/SKILL.md"
        antigo.parent.mkdir(parents=True)
        antigo.write_bytes(b"v1")
        self.executar(*PYTHON, RAIZ / "instalar.py", antigo.parent.parent, codigo=1)
        self.assertEqual(antigo.read_bytes(), b"v1")
        self.assertEqual(list(antigo.parent.parent.iterdir()), [antigo.parent])

    def test_inconsistencias(self):
        casos = [
            ("spec", "spec", "R2 | Se", "R1 | Se"),
            ("spec", "spec", "CA1 | R1", "CA1 | R4"),
            ("spec", "spec", "F1 | CA1", "F1 | CA2"),
            ("spec", "spec", "## Decisões", "## Limites"),
            ("tarefas", "tasks", "CA1 | -", "CA1 | T2"),
            ("tarefas", "tasks", "CA2 | T1", "CA2 | T5"),
            ("tarefas", "tasks", "T2 | CA2", "T2 | CA1"),
            ("tarefas", "tasks", "T2 | CA2", "T1 | CA2"),
            ("base", "proofs", "notas.py:10", "../notas.py:10"),
            ("base", "proofs", "notas.py:10", "notas.py:999"),
            ("base", "proofs", "notas.py:10", "ausente.py:1"),
            ("base", "proofs", "CA1 |", "CA2 |"),
            ("base", "proofs", "Duas exceções e banco intacto", ""),
            ("provas", "proofs", "passou", "falhou"),
            ("provas", "design", "SQLite", "Outro banco"),
            ("provas", "spec", "três", "quatro"),
            ("final", "verification", "CA1 |", "CA2 |"),
            ("final", "verification", "comprovado", "falhou"),
            ("final", "verification", "Nenhuma no escopo", "Falta teste"),
            ("final", "verification", "Verificado", "Inconclusivo"),
            ("final", "verification", "## Provas\n", "## Provas\n0"),
        ]
        for comando, doc, antes, depois in casos:
            with self.subTest(comando=comando, campo=antes):
                nome = doc + ".md"
                caminho = self.pasta / nome
                original = caminho.read_bytes()
                try:
                    self.alterar(nome, antes, depois)
                    self.validar(comando, codigo=1)
                finally:
                    caminho.write_bytes(original)

    def test_ausencias(self):
        self.validar("spec", "inexistente", codigo=1)
        self.validar("testes", "--invalido", codigo=2)
        for doc in ("tasks", "spec", "proofs", "verification"):
            caminho = self.pasta / (doc + ".md")
            original = caminho.read_bytes()
            caminho.unlink()
            self.validar("final", codigo=1)
            caminho.write_bytes(original)

    def test_finais_de_linha(self):
        for arquivo in self.projeto.rglob("*"):
            if arquivo.is_file():
                dados = arquivo.read_bytes().replace(b"\r\n", b"\n")
                arquivo.write_bytes(dados.replace(b"\n", b"\r\n"))
        self.validar("final")

    def test_mudanca_e_regressao(self):
        self.alterar("../../../notas.py", "<= 3", "< 3")
        self.validar("final", codigo=1)
        self.assertIn("test_validas", self.executar(*PYTHON, "-m", "unittest", codigo=1))

    def test_link(self):
        try:
            (self.projeto / "atalho.py").symlink_to("notas.py")
        except OSError:
            self.skipTest("Sem suporte a links")
        self.alterar("proofs.md", "notas.py:10", "atalho.py:10")
        self.validar("base", codigo=1)

    def test_comando_e_dado(self):
        self.alterar("proofs.md", "python3 -B -m unittest -v", "echo perigo > MARCA")
        base = self.validar("base").strip()
        self.alterar("proofs.md", self.validar_base_anterior(), base)
        self.validar("provas")
        self.validar("final", codigo=1)
        self.assertFalse((self.projeto / "MARCA").exists())
        self.alterar("proofs.md", "passou", "inconclusivo")
        novo = self.validar("base").strip()
        self.alterar("proofs.md", base, novo)
        self.assertIn("sem sucesso", self.validar("provas", codigo=1))

    def validar_base_anterior(self):
        return (self.pasta / "proofs.md").read_text(encoding="utf-8").split("## Base\n")[1].splitlines()[0]

    def test_licoes(self):
        arquivo = self.projeto / "docs/lessons.md"
        saida = self.validar("licoes", arquivo)
        self.assertIn("releitura 2 recorrente", saida)
        self.assertIn("extremos 1 candidata", saida)
        original = arquivo.read_text(encoding="utf-8")
        for antes, depois in [("favoritos", "notas"), ("releitura", "outro"),
                              ("Uma letra", "senha"), ("extremos", "releitura")]:
            arquivo.write_text(original.replace(antes, depois, 1), encoding="utf-8")
            self.validar("licoes", arquivo, codigo=1)

    def test_git_isolado(self):
        def git(*args):
            return self.executar("git", *args)

        git("init", "--quiet", "--template=")
        git("add", "notas.py")
        self.validar("testes", "--indice", codigo=1)
        git("add", "test_notas.py")
        self.validar("testes", "--indice")
        git("commit", "-qm", "Ensaio local")
        self.validar("testes", "--commit", "HEAD")
        self.validar("testes", "--indice", codigo=1)
        self.validar("testes", "--commit", "invalido", codigo=1)
        with (self.projeto / "test_notas.py").open("a", encoding="utf-8") as teste:
            teste.write("    @unittest.skip('exemplo')\n    def test_novo(self): pass\n")
        git("add", "test_notas.py")
        self.validar("testes", "--indice", codigo=1)
        git("commit", "-qm", "Omissão proposital")
        self.validar("testes", "--commit", git("rev-parse", "HEAD").strip(), codigo=1)
        git("rm", "test_notas.py")
        self.validar("testes", "--indice", codigo=1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
