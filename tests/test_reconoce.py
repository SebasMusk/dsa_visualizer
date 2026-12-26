"""De qué ejercicio es un programa suelto: por el enlace o por sus casos."""
import unittest

from contribuir import todas
from reconoce import MUCHAS, por_casos, por_enlace

MAPA = "5 8\n########\n#..#...#\n####.#.#\n#..#...#\n########\n"


class Reconoce(unittest.TestCase):
    def test_por_el_enlace(self):
        fs = todas()
        for codigo, espera in (("// https://cses.fi/problemset/task/1192\nint main() {}", "cses-1192"), ("# cses.fi/problemset/view/1192/", "cses-1192"),
                               ("// https://codeforces.com/contest/20/problem/C", "cf-20c"), ("/* codeforces.com/problemset/problem/20/c */", "cf-20c"), ("int main() {}", None),
                               ("// https://cses.fi/problemset/task/9999999", None)):
            with self.subTest(codigo):
                self.assertEqual({f.base for f in por_enlace(codigo, fs)}, {espera} - {None})

    def test_por_los_casos(self):
        """El enunciado da un ejemplo con su respuesta: con eso suele bastar."""
        r = por_casos([(MAPA, "3\n")])
        self.assertEqual((r["fichas"][0], r["por"]), ("cses-1192-ejemplo.py", "salida"))
        self.assertEqual(por_casos([(MAPA, "3\n"), ("1 3\n.#.\n", "2")])["fichas"], ["cses-1192-ejemplo.py"])      # con dos, no hay duda
        self.assertEqual(por_casos([("ATTCGGGA\n", "3")])["fichas"], ["cses-1069-ejemplo.py"])
        for casos in ([(MAPA, "40")], [], [("", "")], [("esto no es\nde ninguno 1.5\n", "x")]):
            self.assertEqual(por_casos(casos)["fichas"], [])
        self.assertLessEqual(len(por_casos([("5\n2 3 1 5 4\n", "")])["fichas"]), MUCHAS)      # sin saber qué sale, valdrían muchos: es como no saberlo

    def test_varias_respuestas(self):
        """Lo que él espera puede no ser lo mismo que escribe la solución de aquí, si las dos valen."""
        entrada = "5 5\n1 2\n1 3\n2 4\n3 4\n4 5\n"
        for esperada in ("4\n1 2 4 5\n", "4\n1 3 4 5\n"):
            self.assertIn("cses-1667", " ".join(por_casos([(entrada, esperada)])["fichas"]))

    def test_cada_uno_con_su_ejemplo(self):
        fs = {f.archivo: f for f in todas()}
        for f in [f for f in fs.values() if f.lenguaje == "cpp" and f.autor == "ejemplo" and not f.juez and "class Solution" not in f.codigo][::15]:
            with self.subTest(f.archivo):
                r = por_casos([(f.entrada, f.salida)])["fichas"]
                self.assertTrue(not r or f.base in {fs[a].base for a in r}, r)


if __name__ == "__main__":
    unittest.main()
