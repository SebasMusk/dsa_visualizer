"""Que baste con «python3 app.py»: usa el .venv del proyecto y, si no lo hay, pregunta antes de instalar nada. Y que valga el Python que trae macOS."""
import ast
import io
import sys
import tempfile
import tokenize
import unittest
from pathlib import Path
from unittest import mock

import arranque


class Terminal(io.StringIO):
    def isatty(self):
        return True


@unittest.skipIf(sys.platform == "win32", "en Windows va por WSL")
class Arranque(unittest.TestCase):
    def prepara(self, responde=None, hay_clang=False, en_uno=False, con_venv=False, falla=False):
        """(con qué sigue, qué ha lanzado, si queda la carpeta .venv) al arrancar en un ordenador así."""
        with tempfile.TemporaryDirectory() as d:
            venv, lanza, ordenes = Path(d) / ".venv", mock.Mock(), []

            def corre(orden, check):
                ordenes.append(orden[1:3])
                (venv / "bin").mkdir(parents=True, exist_ok=True)
                (venv / "bin" / "python").touch()
                if falla:
                    raise OSError
            if con_venv:
                corre(["", "", ""], True)
                ordenes.clear()
            entrada = io.StringIO("") if responde is None else Terminal(responde)
            with mock.patch.multiple(arranque, VENV=venv), mock.patch.object(arranque.importlib.util, "find_spec", lambda _: hay_clang or None), mock.patch.object(sys, "stdin", entrada), \
                    mock.patch.object(sys, "stdout", io.StringIO()), mock.patch.object(sys, "prefix", "a" if en_uno else sys.base_prefix), \
                    mock.patch.object(arranque.subprocess, "run", corre), mock.patch.object(arranque.os, "execv", lanza):
                arranque.prepara()
            sigue = lanza.call_args and lanza.call_args[0][0] == str(venv / "bin" / "python") and lanza.call_args[0][1][1:] == sys.argv
            return sigue, len(ordenes), venv.exists()

    def test_si_ya_lo_tiene_no_hace_nada(self):
        for k in ({"hay_clang": True}, {"en_uno": True}):
            self.assertEqual(self.prepara("s\n", **k), (None, 0, False))

    def test_usa_el_del_proyecto_sin_activarlo(self):
        self.assertEqual(self.prepara(con_venv=True), (True, 0, True))

    def test_pregunta_antes_de_instalar(self):
        self.assertEqual(self.prepara("s\n"), (True, 2, True))
        self.assertEqual(self.prepara("\n"), (True, 2, True))
        self.assertEqual(self.prepara("n\n"), (None, 0, False))
        self.assertEqual(self.prepara(None), (None, 0, False), "sin terminal no hay a quién preguntar")

    def test_si_no_puede_no_deja_nada_a_medias(self):
        self.assertEqual(self.prepara("s\n", falla=True), (None, 1, False))


class PythonDeMacOS(unittest.TestCase):
    """Es el 3.9. Casi todo el mundo escribe con uno más nuevo, y ahí lo que no entiende el 3.9 no falla."""
    @staticmethod
    def entre_llaves(codigo):
        """Las líneas en las que, entre las llaves de un f"…", hay una barra, las mismas comillas o un salto de línea: hasta el 3.12 no se podía."""
        abiertas, mal = [], []
        for t in tokenize.generate_tokens(io.StringIO(codigo).readline):
            tipo, comillas = tokenize.tok_name[t.type], t.string.lstrip("rRfFbBuU")
            if tipo == "FSTRING_END":
                abiertas.pop()
            elif tipo == "FSTRING_START":
                mal += [t.start[0]] * (comillas in abiertas)
                abiertas.append(comillas)
            elif abiertas and (tipo != "FSTRING_MIDDLE" or len(abiertas) > 1):
                suyas = tipo == "STRING" and (comillas[:3] if comillas[:3] in ('"""', "\'\'\'") else comillas[0])
                if "\\" in t.string or suyas in abiertas or tipo == "NL" and len(abiertas[-1]) == 1:
                    mal.append(t.start[0])
        return mal

    @unittest.skipIf(sys.version_info < (3, 12), "con este, si algo no se entiende, ni arranca")
    def test_todo_se_entiende_con_el_3_9(self):
        self.assertEqual(self.entre_llaves("a = f'{x}\\n'\nb = f'{\"\\\\n\"}'\nc = f\"{x['a']}\"\nd = f'{x['a']}'\ne = f\"{f'{x}'}\"\n"), [2, 4])
        for f in sorted(p for p in arranque.AQUI.glob("**/*.py") if ".venv" not in p.parts):
            with self.subTest(str(f.relative_to(arranque.AQUI))):
                codigo = f.read_text(encoding="utf-8")
                ast.parse(codigo, feature_version=(3, 9))
                self.assertEqual(self.entre_llaves(codigo), [])


if __name__ == "__main__":
    unittest.main()
