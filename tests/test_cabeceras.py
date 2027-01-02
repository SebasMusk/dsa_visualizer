"""La librería estándar se lee una vez y se guarda ya leída. Si no se puede usar, todo sigue funcionando, pero cada programa tarda diez veces más."""
import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from cpp import falta

H = "#include <bits/stdc++.h>\nusing namespace std;\n"


@unittest.skipIf(falta(), falta() or "")
class Cabeceras(unittest.TestCase):
    def prepara(self, guarda=None):
        """Un analizador nuevo, sin nada en la caché: ([cómo lee la librería], un programa con sus sondas)."""
        import clang.cindex as ci

        from cpp.instrumentar import Instrumentador
        d = tempfile.mkdtemp()                           # en Windows no se puede borrar mientras lo tiene abierto libclang
        self.addCleanup(shutil.rmtree, d, True)
        with mock.patch.dict(os.environ, VIZ_CACHE=d), mock.patch.object(ci.TranslationUnit, "save", guarda or ci.TranslationUnit.save):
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
                f.write(b"nada que se pueda leer")
        como, programa = self.prepara(estropea)
        self.assertIn(como[0], ("-include-pch", "-include"))
        self.assertTrue(re.search(r'vz_var \w+\("v",v\)', programa), programa)

    def test_una_libreria_mas_nueva_que_libclang(self):
        """El libclang de PyPI, el 18, no entiende la de g++ 16: se le enseña retocada. Aquí, con sus quejas de mentira."""
        from types import SimpleNamespace as Cosa

        from cpp.cabeceras import _remienda
        with tempfile.TemporaryDirectory() as d:
            suya = Path(d) / "include/c++/16/bits/stl_iterator.h"
            suya.parent.mkdir(parents=True)
            suya.write_text("friend constexpr auto\noperator-(const __normal_iterator& __lhs, const I& __rhs) noexcept\n-> decltype(__lhs.base() - __rhs.base())\n", encoding="utf-8")
            queja = lambda archivo, dice: Cosa(spelling=dice, location=Cosa(file=archivo and Cosa(name=str(archivo))))      # noqa: E731
            quejas = [queja(suya, "member access into incomplete type 'const __normal_iterator<int *, vector<int>>'")] * 3 + [queja(suya.parent / "atomic_wait.h", "use of undeclared identifier '__builtin_popcountg'")]
            opciones = _remienda(quejas, Path(d))
            self.assertEqual(opciones, ["-isystem", str(Path(d) / "remiendos"), "-D__builtin_popcountg=__builtin_popcountll"])
            self.assertIn("-> difference_type\n", (Path(d) / "remiendos/bits/stl_iterator.h").read_text(encoding="utf-8"))
            self.assertEqual(_remienda(quejas[:1], Path(d)), [], "ya se ha hecho, y no ha servido")
            self.assertEqual(_remienda([queja(None, "otra cosa")], Path(d)), [])


if __name__ == "__main__":
    unittest.main()
