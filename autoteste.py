"""Exercita Pocketknife Dev Skills em diretórios temporários, sem dependências de terceiros."""

import hashlib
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
FERRAMENTA = Path("scripts/pocketknife.py")


class Pacote(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="pocketknife-dev-skills ")
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name).resolve()
        self.casa = self.temp / "pessoal"
        self.casa.mkdir()
        self.projeto = self.temp / "notas"
        shutil.copytree(RAIZ / "exemplo", self.projeto)
        self.pasta = self.projeto / "docs/specs/notas"
        self.versao = RAIZ / "skills/pocketknife-verificar" / FERRAMENTA
        self.ambiente = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.ambiente.update(HOME=str(self.casa), USERPROFILE=str(self.casa),
                             GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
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
        self.assertNotIn(str(self.temp), self.executar(*instalar))
        self.assertNotIn(str(self.temp), self.executar(*instalar, codigo=1))
        self.assertEqual(len(SKILLS), 13)
        self.assertEqual({d.name for d in alvo.iterdir()}, set(SKILLS))
        for nome in SKILLS:
            for item in ("SKILL.md", "agents/openai.yaml"):
                self.assertEqual((alvo / nome / item).read_bytes(),
                                 (RAIZ / "skills" / nome / item).read_bytes())
        self.versao = alvo / "pocketknife-verificar" / FERRAMENTA
        self.executar(*PYTHON, "-m", "unittest", "-v")
        for comando in ("spec", "tarefas", "base", "provas", "final"):
            self.validar(comando)
        self.validar("licoes", "docs/lessons.md")

    def test_migracao(self):
        alvo = self.temp / "skills"
        anterior = alvo / "anterior-verificar/SKILL.md"
        anterior.parent.mkdir(parents=True)
        anterior.write_bytes(b"original")
        instalar = [*PYTHON, RAIZ / "instalar.py", alvo]
        self.executar(*instalar, "--skill", anterior.parent.name, codigo=2)
        self.executar(*instalar)
        self.assertEqual(anterior.read_bytes(), b"original")
        self.assertEqual({d.name for d in alvo.iterdir()}, {*SKILLS, anterior.parent.name})
        self.assertEqual(len(set(SKILLS)), 13)
        for nome in SKILLS:
            self.assertTrue(nome.startswith("pocketknife-"))
            pasta = alvo / nome
            self.assertIn(f"name: {nome}", (pasta / "SKILL.md").read_text(encoding="utf-8").splitlines())
            self.assertIn(f"${nome}", (pasta / "agents/openai.yaml").read_text(encoding="utf-8"))

    def test_individual(self):
        for nome in sorted(FERRAMENTAS):
            alvo = self.temp / nome
            self.executar(*PYTHON, RAIZ / "instalar.py", alvo, "--skill", nome)
            self.versao = alvo / nome / FERRAMENTA
            self.validar("final")
            self.assertTrue((alvo / nome / "references/formato.md").is_file())

    def test_preserva_anterior(self):
        antigo = self.temp / "skills/pocketknife-verificar/SKILL.md"
        antigo.parent.mkdir(parents=True)
        antigo.write_bytes(b"v1")
        self.executar(*PYTHON, RAIZ / "instalar.py", antigo.parent.parent, codigo=1)
        self.assertEqual(antigo.read_bytes(), b"v1")
        self.assertEqual(list(antigo.parent.parent.iterdir()), [antigo.parent])

    def test_agentes_sem_fonte(self):
        fonte = self.temp / "fonte"
        shutil.copytree(RAIZ / "skills", fonte / "skills")
        shutil.copy2(RAIZ / "instalar.py", fonte)
        cmd = [*PYTHON, fonte / "instalar.py", "--agente"]
        for agente in ("codex", "claude", "antigravity"):
            self.executar(*cmd, agente, "--pessoal")
        self.executar(*cmd, "todos", "--projeto", self.projeto)
        self.executar(*cmd, "todos", "--projeto", self.projeto, codigo=1)
        shutil.rmtree(fonte)
        for pasta in [self.casa / ".agents", self.casa / ".claude",
                      self.casa / ".gemini/config", self.projeto / ".claude",
                      self.projeto / ".agents"]:
            destino = pasta / "skills"
            self.assertEqual({p.name for p in destino.iterdir()}, set(SKILLS))
            for nome in FERRAMENTAS:
                self.assertTrue((destino / nome / "references/formato.md").is_file())
                self.versao = destino / nome / FERRAMENTA
                self.validar("final")

    def test_conflito_em_lote(self):
        antigo = self.casa / ".gemini/config/skills/pocketknife-implementar/SKILL.md"
        antigo.parent.mkdir(parents=True)
        antigo.write_bytes(b"v1")
        cmd = [*PYTHON, RAIZ / "instalar.py"]
        self.executar(*cmd, "--agente", "todos", codigo=1)
        self.assertEqual(antigo.read_bytes(), b"v1")
        self.assertEqual(list(self.casa.iterdir()), [self.casa / ".gemini"])
        self.executar(*cmd, "--agente", "claude", self.temp, codigo=2)
        self.executar(*cmd, "--agente", "claude", "--projeto", "ausente", codigo=2)
        self.executar(*cmd, codigo=2)
        for args in [("--agente", self.temp), (f"--projetoo={self.temp}",)]:
            self.assertNotIn(str(self.temp), self.executar(*cmd, *args, codigo=2))

    def test_links_na_instalacao(self):
        cmd = [*PYTHON, RAIZ / "instalar.py", "--agente", "todos"]
        for caminho in [".claude", ".claude/skills", ".claude/skills/pocketknife-design"]:
            raiz = self.temp / caminho.replace("/", "-")
            link = raiz / caminho
            link.parent.mkdir(parents=True)
            for destino in [self.casa, self.casa / "inexistente"]:
                try:
                    link.symlink_to(destino, target_is_directory=True)
                except OSError:
                    self.skipTest("Sem suporte a links")
                self.executar(*cmd, "--projeto", raiz, codigo=1)
                self.assertEqual(list(self.casa.iterdir()), [])
                self.assertFalse((raiz / ".agents").exists())
                self.assertTrue(link.is_symlink())
                link.unlink()

    def test_inconsistencias(self):
        casos = [
            ("spec", "spec", "R2 | Se", "R1 | Se"),
            ("spec", "spec", "CA1 | R1", "CA1 | R4"),
            ("spec", "spec", "F1 | CA1", "F1 | CA2"),
            ("spec", "spec", "## Decisões", "## Limites"),
            ("tarefas", "tasks", "CA1 | -", "CA1 | T2"),
            ("tarefas", "tasks", "CA3 | T1", "CA3 | T5"),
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

    def test_argumentos_privados(self):
        for alvo in [self.temp, self.projeto.name + "-reservado"]:
            for args in [(str(alvo),), ("final", ".", "--raizz", alvo),
                         ("final", ".", f"--raizz={alvo}")]:
                saida = self.executar(*PYTHON, self.versao, *args, codigo=2)
                self.assertNotIn(str(alvo), saida)

    def test_finais_de_linha(self):
        for arquivo in self.projeto.rglob("*"):
            if arquivo.is_file():
                dados = arquivo.read_bytes().replace(b"\r\n", b"\n")
                arquivo.write_bytes(dados.replace(b"\n", b"\r\n"))
        self.validar("final")

    def test_mudanca_e_regressao(self):
        self.alterar("../../../notas.py", "<= 3", "< 3")
        self.validar("final", codigo=1)
        self.assertIn("test_ca1_validas", self.executar(*PYTHON, "-m", "unittest", codigo=1))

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

    def recalcular_resumos(self):
        self.alterar("proofs.md", self.validar_base_anterior(), self.validar("base").strip())
        # Simula um relatório recalculado por fora, inclusive para provas inválidas.
        prova = (self.pasta / "proofs.md").read_text(encoding="utf-8").encode()
        resumo = hashlib.sha256(b"provas\0" + hashlib.sha256(prova).digest()).hexdigest()
        anterior = (self.pasta / "verification.md").read_text(encoding="utf-8").splitlines()[3]
        self.alterar("verification.md", anterior, resumo)

    def test_troca_com_resumos_atuais(self):
        self.alterar("proofs.md", "test_notas.py:23", "test_notas.py:30")
        self.recalcular_resumos()
        for acao in ("provas", "final"):
            self.assertIn("CA1 — teste declara CA2", self.validar(acao, codigo=1))

    def test_compatibilidade_e_marcador(self):
        self.alterar("../../../test_notas.py", "test_ca1_validas", "test_validas")
        self.recalcular_resumos()
        self.assertIn("CA1 — vínculo não verificado", self.validar("final"))
        self.validar("final", self.pasta, "--estrito", codigo=1)
        self.alterar("../../../test_notas.py", '("ABC",)])', '("ABC",)])  # criterios: CA2')
        self.recalcular_resumos()
        self.assertIn("CA1 — teste declara CA2", self.validar("final", codigo=1))
        self.alterar("../../../test_notas.py", "criterios: CA2", "criterios: CA1, CA2")
        self.recalcular_resumos()
        self.assertIn("vínculo compartilhado", self.validar("final"))
        self.validar("provas", self.pasta, "--estrito", codigo=1)

    def test_vinculo_estrito(self):
        self.validar("final", self.pasta, "--estrito")
        self.alterar("../../../test_notas.py", "test_ca1_validas", "test_ca1_ca2_validas")
        self.recalcular_resumos()
        self.assertIn("compartilhado", self.validar("final", self.pasta, "--estrito", codigo=1))
        self.alterar("../../../test_notas.py", '("ABC",)])', '("ABC",)])  # criterios: CA1')
        self.recalcular_resumos()
        self.validar("final", self.pasta, "--estrito")
        self.alterar("../../../notas.py", "(texto,))", "(texto,))  # criterios: CA2")
        self.recalcular_resumos()
        self.assertIn("implementação declara CA2", self.validar("final", codigo=1))

    def test_linha_sem_assercao(self):
        self.alterar("proofs.md", "test_notas.py:23", "test_notas.py:22")
        self.recalcular_resumos()
        self.assertIn("asserção Python", self.validar("final"))
        self.assertIn("asserção Python", self.validar("final", self.pasta, "--estrito", codigo=1))
        self.alterar("../../../test_notas.py", "            guardar(self.banco, texto)",
                     "            # criterios: CA1\n            guardar(self.banco, texto)")
        self.recalcular_resumos()
        for opcoes in ([], ["--estrito"]):
            self.assertIn("comentário", self.validar("final", self.pasta, *opcoes, codigo=1))

    def test_assercao_literal_e_auxiliar(self):
        anterior = 'self.assertEqual(self.ler(), [("A",), ("AB",), ("ABC",)])'
        for atual in ["assert True", "assertAux()", "self.assertAux()"]:
            self.alterar("../../../test_notas.py", anterior, atual)
            self.recalcular_resumos()
            self.assertIn("asserção Python", self.validar("final"))
            self.validar("final", self.pasta, "--estrito", codigo=1)
            anterior = atual
        self.alterar("../../../test_notas.py", anterior, "assert len(self.ler()) == 3")
        self.recalcular_resumos()
        self.validar("final", self.pasta, "--estrito")

    def conferir_assercao_ca1(self, linha, aceita):
        original = 'self.assertEqual(self.ler(), [("A",), ("AB",), ("ABC",)])'
        self.alterar("../../../test_notas.py", original, linha)
        try:
            self.recalcular_resumos()
            for etapa in ("provas", "final"):
                padrao = self.validar(etapa)
                estrito = self.validar(etapa, self.pasta, "--estrito", codigo=0 if aceita else 1)
                for saida in (padrao, estrito):
                    if aceita:
                        self.assertNotIn("CA1 — asserção Python", saida)
                    else:
                        self.assertIn("CA1 — asserção Python", saida)
        finally:
            self.alterar("../../../test_notas.py", linha, original)

    def test_comparacoes_constantes(self):
        for linha in [
            "assert 1 == 1",
            "assert 1 == 1, self.ler()",
            "assert 1 == 1, self.assertEqual(len(self.ler()), 999)",
            'assert f"fixo" == "fixo"',
            "assert -2 < 0 < 2",
            "assert not False and 'a' in ['a']",
            "self.assertTrue(True)",
            "self.assertTrue(True, self.ler())",
            'self.assertTrue(True, **{"msg": self.ler()})',
            'self.assertEqual(1, 1, msg=self.assertTrue(self.banco.exists()))',
            "self.assertFalse(expr=False, msg=self.ler())",
            "self.assertEqual(1, 1, self.ler())",
            "self.assertEqual(second=3, first=1 + 2, msg='soma')",
            "self.assertIsNone(None, 'ausente')",
            "self.assertIn('a', {'a': 1})",
        ]:
            with self.subTest(linha=linha):
                self.conferir_assercao_ca1(linha, False)

    def test_comparacoes_com_estado(self):
        for linha in [
            "assert len(self.ler()) == 3, 'quantidade'",
            "assert self.ler()[0] == ('A',)",
            "self.assertTrue(self.banco.exists(), 'arquivo')",
            "self.assertEqual(3, len(self.ler()), 'quantidade')",
            "self.assertEqual(first=self.ler()[0], second=('A',))",
            'self.assertTrue(**{"expr": self.banco.exists(), "msg": "arquivo"})',
            "self.assertIn(('A',), self.ler())",
        ]:
            with self.subTest(linha=linha):
                self.conferir_assercao_ca1(linha, True)

    def test_id_ausente(self):
        for doc, acao in [("verification.md", "final"), ("proofs.md", "provas")]:
            linha = next(l for l in (self.pasta / doc).read_text(encoding="utf-8").splitlines()
                         if l.startswith("- CA1 |"))
            self.alterar(doc, linha, "")
            self.assertIn("faltam CA1", self.validar(acao, codigo=1))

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
