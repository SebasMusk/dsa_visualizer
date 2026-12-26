"""La librería estándar se lee una vez y se guarda ya leída. Si no se puede usar, todo sigue funcionando, pero cada programa tarda diez veces más."""
import os
import re
import tempfile
import unittest
from unittest import mock

from cpp import falta

H = "#include <bits/stdc++.h>\nusing namespace std;\n"


@unittest.skipIf(falta(), falta() or "")
class Cabeceras(unittest.TestCase):
    def prepara(self, guarda=None):
        """Un analizador nuevo, sin nada en la caché: ([cómo lee la librería], un programa con sus sondas)."""
        import clang.cindex as ci

        from cpp.instrumentar import Instrumentador
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, VIZ_CACHE=d), mock.patch.object(ci.TranslationUnit, "save", guarda or ci.TranslationUnit.save):
            i = Instrumentador(extra=__import__("cpp.motor", fromlist=["x"]).herramientas()[1])
            return i.args[2:4], i.instrumentar(H + "int main() { vector<int> v{3, 1}; sort(v.begin(), v.end()); cout << v[0]; }\n")

    def test_se_lee_una_vez(self):
        (opcion, donde), programa = self.prepara()
        self.assertEqual((opcion, os.path.basename(donde)), ("-include-pch", "base.pch"))
        self.assertIn("vz_var", programa)

    def test_si_libclang_no_quiere_lo_que_guarda(self):
        """Pasa con el de los Xcode de 2026. La hace entonces clang++, si es de la misma versión; y si no, se lee entera cada vez."""
        def estropea(tu, archivo):
            with open(archivo, "wb") as f:
                f.write(b"esto no es una librería")
        como, programa = self.prepara(estropea)
        self.assertIn(como[0], ("-include-pch", "-include"))
        self.assertTrue(re.search(r'vz_var \w+\("v",v\)', programa), programa)


if __name__ == "__main__":
    unittest.main()
