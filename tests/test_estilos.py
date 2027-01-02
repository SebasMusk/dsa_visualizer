"""Programas correctos en estilos muy distintos (estilos.py): se dibujan, escriben lo que tienen que escribir y no se avisa de nada."""
import unittest

from cpp import falta
from tests.estilos import CPP, MODERNO, PYTHON
from traza import trazar


class Estilos(unittest.TestCase):
    def mira(self, lenguaje, programas, cabeza=""):
        for nombre, codigo, entrada, salida in programas:
            with self.subTest(nombre):
                t = trazar(lenguaje, cabeza + codigo, entrada)
                self.assertEqual((t["salida"], t["error"], t.get("avisos")), (salida, None, None))
                self.assertNotIn("falta", t["lectura"])      # y ha podido leerlo todo

    def test_python(self):
        self.mira("python", PYTHON)

    @unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
    def test_cpp(self):
        self.mira("cpp", CPP + MODERNO, "#include <bits/stdc++.h>\nusing namespace std;\n")


if __name__ == "__main__":
    unittest.main()
