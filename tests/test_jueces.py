"""Los problemas en los que valen varias respuestas: que se acepten todas las buenas, y que de las malas se diga qué tienen de malo."""
import random
import unittest

from contribuir import casos, todas
from jueces import JUECES, pega
from traza import primer_fallo

GRAFO = "6 7\n1 2\n1 3\n2 4\n3 4\n3 5\n4 6\n5 6\n"                  # el de cses-1667
LABERINTO = "3 4\nA.#.\n....\n#..B\n"


class Jueces(unittest.TestCase):
    def test_valen(self):
        for problema, entrada, buena, otras in (
            ("cses-1667", GRAFO, "4\n1 2 4 6\n", ["4\n1 3 4 6", "4 1 3 5 6\n"]),
            ("cses-1193", LABERINTO, "YES\n5\nRDRRD\n", ["YES\n5\nDRRRD\n", "YES 5 DRDRR"]),
            ("cses-1679", "4 3\n1 2\n1 3\n3 4\n", "1 2 3 4\n", ["1 3 4 2", "1 3 2 4"]),
            ("cses-1669", "4 4\n1 2\n2 3\n1 3\n3 4\n", "4\n1 2 3 1\n", ["4\n3 1 2 3", "4\n1 3 2 1"]),
            ("cses-1640", "4 8\n2 6 5 3\n", "1 2\n", ["2 1", "4 3"]),
            ("cses-1070", "5\n", "2 4 1 3 5\n", ["1 3 5 2 4", "5 3 1 4 2"]),
            ("cses-1070", "3\n", "NO SOLUTION\n", ["NO  SOLUTION"]),
            ("cses-1194", "3 3\n###\n#A.\n###\n", "YES\n1\nR\n", ["YES 1 R"]),
        ):
            for o in (buena, *otras):
                self.assertEqual(pega(problema, entrada, o, buena), "", (problema, o))

    def test_no_valen(self):
        for problema, entrada, buena, mala, dice in (
            ("cses-1667", GRAFO, "4\n1 2 4 6\n", "4\n1 2 5 6", "no se puede ir de 2 a 5"),
            ("cses-1667", GRAFO, "4\n1 2 4 6\n", "5\n1 3 2 4 6", "ordenadores en el camino más corto: 4, no 5"),
            ("cses-1667", GRAFO, "4\n1 2 4 6\n", "IMPOSSIBLE", "sí que hay solución"),
            ("cses-1667", GRAFO, "4\n1 2 4 6\n", "4\n1 2 4", "faltan datos: se acaba antes de tiempo"),
            ("cses-1667", GRAFO, "4\n1 2 4 6\n", "4\n1 2 4 6 6", "sobra algo al final: «6»"),
            ("cses-1667", GRAFO, "4\n1 2 4 6\n", "4\n1 a 4 6", "donde pone «a» tiene que ir un número"),
            ("cses-1667", "3 1\n1 2\n", "IMPOSSIBLE\n", "2\n1 3", "no hay solución: hay que escribir IMPOSSIBLE"),
            ("cses-1193", LABERINTO, "YES\n5\nRDRRD\n", "YES\n5\nRRDRD", "en el movimiento 2 choca con un muro"),
            ("cses-1193", LABERINTO, "YES\n5\nRDRRD\n", "YES\n5\nURRRD", "en el movimiento 1 se sale del mapa"),
            ("cses-1193", LABERINTO, "YES\n5\nRDRRD\n", "NO", "sí que se puede"),
            ("cses-1194", "3 4\n####\nM.A.\n####\n", "YES\n1\nR\n", "YES\n2\nLL", "en el paso 1 le alcanza un monstruo"),
            ("cses-1679", "4 3\n1 2\n1 3\n3 4\n", "1 2 3 4\n", "1 4 3 2", "el 3 tiene que ir antes que el 4"),
            ("cses-1679", "4 3\n1 2\n1 3\n3 4\n", "1 2 3 4\n", "1 3 3 4", "falta el 2"),
            ("cses-1668", "3 2\n1 2\n2 3\n", "1 2 1\n", "1 2 2", "2 y 3 son amigos y están en el mismo equipo"),
            ("cses-1691", "3 3\n1 2\n2 3\n1 3\n", "1 2 3 1\n", "1 2 1 1", "no se puede ir de 1 a 1"),
            ("cses-1640", "4 8\n2 6 5 3\n", "1 2\n", "1 3", "suman 7, no 8"),
            ("cses-2195", "4\n0 0\n2 0\n0 2\n1 1\n", "3\n0 0\n2 0\n0 2\n", "3\n0 0\n2 0\n1 1", "falta el 0 2"),
            ("cses-1087", "ACGTA\n", "CC\n", "AC", "sí que aparece"),
            ("cses-3213", "3 5 1\n", "4 10\nFILL A\nMOVE A B\nFILL A\nMOVE A B\n", "2 6\nFILL A\nMOVE A B\n", "en A quedan 0, no 1"),
            ("cses-1704", "3\n1 2\n1 3\n", "1\n2 3\n", "1\n1 2", "si falla la de 1 a 3, la red se parte"),
            ("cses-2402", "3\n2 3 1\n", "1 2 1\n", "1 1 2", "el 2 no puede salir cuando le toca: tiene encima el 3"),
            ("cses-2427", "3\nAB..BA\n", "2\nABBA..\nA..ABB\n", "1\nABBA..", "al final queda alguna B delante de una A"),
            ("cses-3159", "3\n1 2 3\n", "1 3\n2 2\n", "1 2\n3 1\n", "al final queda un 2, no un 0"),
        ):
            self.assertEqual(pega(problema, entrada, mala, buena), dice, (problema, mala))

    def test_no_se_rompen(self):
        """Lo que escribe un programa a medias puede ser cualquier cosa."""
        r, f = random.Random(4), {x.base: x for x in todas()}
        self.assertIsNone(pega("cses-1083", "", "", ""))
        for problema in JUECES:
            with self.subTest(problema):
                f_ = f[problema]                             # todos los jueces son de un ejercicio del corpus
                self.assertEqual(pega(problema, f_.entrada, f_.salida, f_.salida), "")
                trozos = [*f_.salida.split(), "-1", "0", "999999999999", "NO", "YES", "ñ", "1e9", "+", "#"]
                algo = lambda: " ".join(r.choices(trozos, k=r.randrange(12)))      # noqa: E731
                for _ in range(100):
                    for entrada, salida in ((f_.entrada, algo()), (algo(), f_.salida), (algo(), algo())):
                        self.assertIsInstance(pega(problema, entrada, salida, f_.salida), str)

    def test_con_un_programa(self):
        """Un BFS que mira los vecinos al revés: da otros caminos, igual de buenos. Y uno que se cree que el primero que encuentra es el más corto."""
        bfs = """
from collections import deque
n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a].append(b); g[b].append(a)
de, q = {1: 0}, deque([1])
while q:
    u = q.popleft()
    for v in reversed(g[u]):
        if v not in de: de[v] = u; q.append(v)
c = [n] if n in de else []
while c and c[-1] != 1: c.append(de[c[-1]])
print(f"{len(c)}\\n{' '.join(map(str, c[::-1]))}" if c else "IMPOSSIBLE")
"""
        suyos = [[GRAFO, "4\n1 2 4 6\n"], *casos()["cses-1667-ejemplo.py"]]
        self.assertIsNone(primer_fallo("python", bfs, suyos, 2.0, "cses-1667"))
        self.assertEqual(primer_fallo("python", bfs, suyos, 2.0)["salida"], "4\n1 3 5 6\n")            # comparando sin más, saldría mal
        largo = [["5 6\n1 2\n2 3\n3 4\n4 5\n1 5\n1 4\n", "2\n1 5\n"]]
        self.assertEqual(primer_fallo("python", bfs.replace("if v not in de", "if v not in de and v < 5 or v == 5 and u == 4"), largo, 2.0, "cses-1667")["pega"], "ordenadores en el camino más corto: 2, no 3")


if __name__ == "__main__":
    unittest.main()
