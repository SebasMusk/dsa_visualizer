"""Que baste con «python3 app.py»: usa el .venv del proyecto y, si no lo hay, pregunta antes de instalar nada."""
import io
import sys
import tempfile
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


if __name__ == "__main__":
    unittest.main()
