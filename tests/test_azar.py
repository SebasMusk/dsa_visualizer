"""El mismo programa al azar en C++ y en Python (azar.py): los dos tienen que escribir lo mismo, y la traza, enseñar en cada paso lo que el programa dice que vale."""
import unittest

from avisos.estado import Estado
from cpp import falta
from tests.azar import Programa
from traza import trazar

CUANTOS = 25


def palabras(v):
    """Lo que vale, como lo escribe el programa: [[1, 2], [3]] es 1 2 3."""
    if isinstance(v, dict):
        return [y for k in sorted(v, key=int) for y in (k, *palabras(v[k]))]
    return [y for x in v for y in palabras(x)] if isinstance(v, list) else [str(v)]


class Azar(unittest.TestCase):
    def revisa(self, lenguaje, codigo):
        """Lo que escribe. «#x=3» dice que en ese paso x vale 3."""
        t = trazar(lenguaje, codigo)
        self.assertEqual((t["error"], t.get("a_ciegas")), (None, None), codigo)
        dice, escrito = {}, 0                              # cuánto llevaba escrito al decirlo → qué ha dicho
        for linea in t["salida"].splitlines(keepends=True):
            escrito += len(linea)
            dice[escrito] = linea[1:].strip().split("=")
        e = Estado(t, 0)
        for p in t["pasos"][:-1] if t["truncada"] else t["pasos"]:
            e.pasa(p)
            nombre, vale = dice.pop(p["salida"], ("", ""))
            if nombre:
                aqui = e.nombre(nombre)
                hay = palabras(e.v[aqui]) if aqui else [y for c in ("x", "y") for y in palabras(e.v.get(e.nombre(f"{nombre}.{c}")))]
                mide = e.mide.get(aqui) if aqui else None              # de una lista muy larga solo viaja el principio
                self.assertEqual(hay[:mide or None], vale.split()[:len(hay) if mide else None], f"{nombre}, detrás de la línea {p.get('tras')} de\n{codigo}")
        return [x.split() for x in t["salida"].splitlines()]

    def test_lo_mismo_en_los_dos_y_lo_que_se_ve_es_verdad(self):
        for semilla in range(CUANTOS):
            with self.subTest(semilla):
                en_cpp, en_python = Programa(semilla)()
                sale = self.revisa("python", en_python)
                if not falta():
                    self.assertEqual(self.revisa("cpp", en_cpp), sale, en_cpp)


if __name__ == "__main__":
    unittest.main()
