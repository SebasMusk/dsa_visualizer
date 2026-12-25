"""De una entrada de ejemplo, un programa que hace otras parecidas (generador.py)."""
import random
import re
import unittest
from collections import Counter

import contribuir
from generador import FORMAS, NO_SE, agranda, con_forma, deduce
from traza import coincide, corre, prueba, trazar

VECES = 12


def hace(entrada, codigo=""):
    """(el programa, sin la primera línea; unas cuantas entradas de las que hace)"""
    g = deduce(entrada, codigo)
    random.seed(7)
    r = prueba("python", g, [""] * VECES, 1.0)
    fallos = [x["error"] for x in r if x["error"]]
    assert not fallos, f"{fallos[0]}\n{g}"
    return g.split("\n", 2)[2], [x["salida"] for x in r]


class Generador(unittest.TestCase):
    def test_lo_de_siempre(self):
        """Cada forma de entrada, y lo que tiene que haber en el programa que las hace."""
        for entrada, *trozos in (
            ("5\n4 1 7 7 2\n", "n = randint(1, 8)", "[randint(1, 10) for _ in range(n)]"),
            ("4\n3 1 4 2\n", "sample(range(1, n + 1), n)"),                          # una permutación
            ("5\n2 5 1 3\n", "n = randint(2, 8)", "sample(range(1, n + 1), n - 1)"),      # todos menos uno
            ("7\n1 1 2 3 3 3\n", "[randint(1, i - 1) for i in range(2, n + 1)]"),            # el jefe de cada uno
            ("6\n1 2 4 6 9 9\n", "sorted(["),
            ("5 9\n-3 4 -1 8 2\n", "randint(-10, 10)"),
            ("4 4\n1 3\n3 2\n2 4\n4 1\n", "n = randint(2, 8)", "m = randint(1, min(8, n * (n - 1) // 2))", "in sample(aristas, m)"),
            ("3 3\n1 2 9\n2 3 4\n1 3 7\n", "print(u, v, randint(1, 10))"),             # con pesos
            ("5\n1 2\n1 3\n3 4\n3 5\n", "orden[randint(0, i - 1)]"),                       # un árbol
            ("5 2\n1 2\n1 3\n3 4\n3 5\n2 5\n4 1\n", "orden[randint(0, i - 1)]", "for _ in range(m)"),      # y detrás, dos preguntas
            ("5 2\n4 1 7 7 2\n1 3\n2 5\n", "*sorted(sample(range(1, n + 1), 2))"),            # tramos
            ("5 3\n4 1 7 7 2\n2 1 4\n1 3 9\n2 2 5\n", "orden = choice([1, 2])", "if orden == 1", "elif orden == 2"),
            ("4\n+ 3\n+ 5\n- 3\n? 1\n", 'choice(["+", "-", "?"])'),
            ("6 3\n2 1 4\n3 2 5 6\n1 3\n", "sample(range(1, n + 1), j)"),                   # grupos de gente, cada uno con cuántos son
            ("3 5\n#..#.\n.#.#.\n..#..\n", 'choice("#.")', "for _ in range(m)"),
            ("3 4\nA..#\n.#..\n..#B\n", 'zip("AB", sample(range(n * m), 2))'),              # con salida y meta, una de cada
            ("2 3\n1 2 3\n4 5 6\n", "for _ in range(n)", "[randint(1, 10) for _ in range(m)]"),
            ("6\nabcaba\n", 'choice("abc")', "range(n)"),
            ("abcaba\n", "n = randint(1, 8)", 'choice("abc")'),
            ("6\n001011\n", 'choice("01")'),                                               # cifras que son un texto
            ("abcab\n2\n1 3\n2 5\n", "range(1, n + 1)"),                                     # posiciones de ese texto
            ("3\nsol 4\nmar 2\nsol 9\n", 'choice(["mar", "sol"])'),
            ("2\n0.5 1.25\n3.0 2.5\n", "uniform"),
            ("4\n2 3\n0 0\n4 0\n0 0\n", "hijos[padre][lado] = u"),                            # un árbol binario: los dos hijos de cada nodo
            ("5\n0 1 2 2 1\n", "randint(1, i - 1)"),                                          # el padre de cada nodo; la raíz, 0
        ):
            with self.subTest(entrada=entrada):
                g, _ = hace(entrada)
                for t in trozos:
                    self.assertIn(t, g)

    def test_varios_casos(self):
        """El número de casos, y luego cada uno: no tienen por qué ocupar lo mismo."""
        for entrada, trozo in (
            ("2\n3 1\n4 5 6\n5 2\n1 9 1 9 3\n", "print(*[randint(1, 10) for _ in range(n)])"),
            ("2\n3 2\n1 2\n2 3\n4 1\n1 4\n", "in sample(aristas, m)"),
            ("2\n2 3\n#..\n.#.\n1 1\n#\n", 'choice("#.")'),
            ("2\n4\n1 2\n2 3\n2 4\n3\n1 2\n1 3\n", "orden[randint(0, i - 1)]"),
            ("3\n4\n0110\n3\n111\n2\n10\n", 'choice("01")'),
        ):
            with self.subTest(entrada=entrada):
                g, salen = hace(entrada)
                self.assertRegex(g, r"^t = randint\(1, 3\)\nprint\(t\)\nfor _ in range\(t\):\n")
                self.assertIn(trozo, g)
                self.assertTrue(all(1 <= int(s.split()[0]) <= 3 for s in salen))
        self.assertRegex(hace("1\n3 1\n4 5 6\n")[0], r"^print\(1\)\n")                # si solo hay uno, uno

    def test_son_como_el_ejemplo(self):
        """Lo que sale cumple lo que cumplía el ejemplo: los vértices, de 1 a n; el árbol, un árbol; sin aristas repetidas."""
        for s in hace("4 4\n1 3\n3 2\n2 4\n4 1\n")[1]:
            (n, m), *aristas = [tuple(map(int, x.split())) for x in s.strip().split("\n")]
            self.assertEqual((len(aristas), len({frozenset(a) for a in aristas})), (m, m))
            self.assertTrue(all(1 <= x <= n for a in aristas for x in a))
        for s in hace("5\n1 2\n1 3\n3 4\n3 5\n")[1]:
            (n,), *aristas = [tuple(map(int, x.split())) for x in s.strip().split("\n")]
            grupo = {1}
            for _ in aristas:
                grupo |= {x for a in aristas if grupo & set(a) for x in a}
            self.assertEqual((len(aristas), len(grupo)), (n - 1, n))
        for s in hace("6 2 4\n1 2 3 4 5 6\n")[1]:                                    # n a b, con a <= b <= n
            n, a, b = map(int, s.split()[:3])
            self.assertTrue(1 <= a <= b <= n)

    def test_mira_el_codigo(self):
        """Los nombres son los del programa, y si lee cuatro números de una vez no es una matriz."""
        self.assertIn("filas = randint", hace("3 3\n#..\n...\n..#\n", "int filas, columnas; cin >> filas >> columnas;")[0])
        self.assertIn("n, k = ", hace("3 2\n4 5 6\n", "n, k = map(int, input().split())")[0].replace("n = ", "n, k = "))
        self.assertNotIn("from = ", deduce("3 2\n4 5 6\n", "int from, to; cin >> from >> to;"))      # en C++ es un nombre; en Python, no
        cuatro = "4\n1 1 3 3\n2 2 5 4\n0 1 4 2\n3 0 9 9\n"
        self.assertIn("range(n)])", hace(cuatro)[0])
        self.assertIn("print(a, b, c, d)", hace(cuatro, "cin >> n; cin >> x1 >> y1 >> x2 >> y2;")[0])
        self.assertIn('choice("01")', hace("1101\n", "string s; cin >> s;")[0])

    def test_leetcode(self):
        """Los parámetros de un método, cada uno con otro valor de los suyos."""
        c = "class Solution:\n    def f(self, root: Optional[TreeNode], k: int) -> int:\n        return 0\n"
        for entrada, codigo, *trozos in (
            ("nums = [3, 8, 5, 1, 9], target = 6\n", "class Solution {", "nums = [randint(1, 10) for _ in range(n)]", "target = randint(1, "),
            ('grid = [["1","0"],["1","1"]]\n', "class Solution {", "choice(['0', '1'])", """.replace("'", '"')"""),
            ("root = [3,9,20,null,null,15,7], k = 2\n", c, "root = arbol(n)", '.replace("None", "null")'),
            ("n = 4, edges = [[0,1],[1,2],[2,3]]\n", "class Solution:", "sample(range(n), 2)"),
            ('s = "abcb", ok = true\n', "class Solution:", 'choice("abc")', '.replace("True", "true")'),
        ):
            with self.subTest(entrada=entrada):
                g, salen = hace(entrada, codigo)
                for t in trozos:
                    self.assertIn(t, g)
                self.assertEqual([re.findall(r"(\w+) = ", s) for s in salen], [re.findall(r"(\w+) = ", entrada)] * VECES)

    def test_hasta_que_se_acaba(self):
        """Casos sin decir cuántos: hasta el final, un 0, un 0 0, un FIN… Lo dice el código: lo primero que lee, lo lee en un bucle."""
        C = "#include <bits/stdc++.h>\nusing namespace std;\n"
        for entrada, codigo, *trozos in (
            ("3\n1 7 3\n2\n5 6\n0\n", C + "int main() { int n; while (cin >> n && n) { vector<int> a(n); for (int& x : a) cin >> x; } }", "range(randint(1, 3)):\n    n = randint(1, 8)\n    print(n)\n    print(*[", "\nprint(0)\n"),
            ("3 4\n5 6\n1 1\n0 0\n", C + "int main() { int a, b; while (cin >> a >> b && (a || b)) cout << a + b; }", "range(randint(1, 5)):\n    a = ", "    print(a, b)\nprint(0, 0)\n"),
            ("3 4\n5 6\n1 1\n", C + "int main() { int a, b; while (scanf(\"%d %d\", &a, &b) == 2) printf(\"%d\", a + b); }", "range(randint(1, 5)):", "    print(n, m)\n"),
            ("3 5 1 7 0\n2 2 0\n0\n", C + "int main() { int x; while (cin >> x && x) { int s = x; while (cin >> x && x) s += x; cout << s; } }", "for _ in range(n)], 0)\nprint(0)\n"),
            ("3 2\n1 2\n2 3\n4 3\n1 2\n1 3\n3 4\n", C + "bool caso() {\n  int n, m;\n  cin >> n >> m;\n  if (!cin) return false;\n  for (int a, b; m--;) cin >> a >> b;\n  return true;\n}\nint main() { while (caso()); }", "range(randint(1, 3)):\n    n = randint(2, 8)", "    for u, v in sample(aristas, m):"),
            ("2 3\n1 2 3\n4 5 6\n1 2\n7 8\n0 0\n", C + "int main() { int n, m; cin >> n >> m;\n while (n != 0 || m != 0) { for (int i = 0, x; i < n * m; i++) cin >> x;\n cin >> n >> m;\n } }", "    for _ in range(n):\n        print(*[randint(1, 10) for _ in range(m)])\nprint(0, 0)\n"),
            ("4\n1 9 2 7\n0\n", C + "int main() { int n; while (cin >> n, n)\n for (int i = 0, x; i < n; i++)\n cin >> x; }", "range(randint(1, 3)):\n    n = ", "\nprint(0)\n"),
            ("5\n1 9 3 4 5\n2\n4 4\n0\n", "while True:\n    n = int(input())\n    if n == 0:\n        break\n    print(sum(map(int, input().split())) + n)\n", "range(randint(1, 3)):", "\nprint(0)\n"),
            ("5 3\n1 2\n7 7\n", "import sys\nfor linea in sys.stdin:\n    a, b = map(int, linea.split())\n    print(a + b)\n", "range(randint(1, 5)):"),
            ("5 3\n1 2 9\n7\n", "import sys\nfor linea in sys.stdin:\n    print(sum(map(int, linea.split())))\n", "    n = randint(1, 8)\n    print(*[randint(1, 10) for _ in range(n)])\n"),
            ("hola\nadios\nFIN\n", "s = input()\nwhile s != 'FIN':\n    print(s[::-1])\n    s = input()\n", '\nprint("FIN")\n'),
            # Y estos no: los bucles son de otra cosa.
            ("3\n10\n20\n30\n", C + "int main() { int n; cin >> n; vector<int> a(n); for (int& x : a) cin >> x; while (true) { if (n < 2) break; n--; } }", "n = randint(1, 8)\nprint(n)\nfor _ in range(n):\n    print("),
            ("5\n3 1 4 1 5\n", C + "int main() { int n, x; cin >> n; while (cin >> x) cout << x; }", "print(n)\nprint(*[randint(1, n) for _ in range(n)])"),
            ("...\n.#.\n#..\n", C + "int main() { string f; vector<string> g; while (cin >> f) g.push_back(f); }", 'for _ in range(n):\n    print("".join(choice("#.") for _ in range(n)))'),
            ("5\n2 4 0 1 0\n", "n = int(input())\na = list(map(int, input().split()))\ni = 0\nwhile i < n:\n    i += 1\n", "n = randint(1, 8)\nprint(n)\nprint(*["),
        ):
            with self.subTest(entrada=entrada, codigo=codigo[-60:]):
                g, salen = hace(entrada, codigo)
                for t in trozos:
                    self.assertIn(t, "\n" + g)
                if "include" not in codigo:
                    self.assertEqual([x["error"] for x in prueba("python", codigo, salen, 1.0) if x["error"]], [])

    def test_agranda(self):
        """Para ver cuánto tarda: todos los tamaños valen n y los números llegan hasta n; lo que es pequeño por algo se queda."""
        def grande(entrada, codigo="", n=3000):
            r = corre(agranda(deduce(entrada, codigo), n))
            self.assertIsNone(r["error"], r["error"] and agranda(deduce(entrada, codigo), n))
            return [x.split() for x in r["salida"].splitlines()]
        random.seed(5)
        n, a = grande("8\n3 1 4 1 5 9 2 6\n")
        self.assertEqual((n, len(a), max(map(int, a)) > 2900, min(map(int, a))), (["3000"], 3000, True, 1))
        cab, *ar = grande("5 6\n1 2\n1 3\n2 4\n3 4\n4 5\n2 5\n", "n, m = map(int, input().split())\nfor _ in range(m): a, b = map(int, input().split())")      # un grafo
        self.assertEqual((cab, len(ar)), (["3000", "3000"], 3000))
        self.assertTrue(all(0 < int(u) <= 3000 and 0 < int(v) <= 3000 and u != v for u, v in ar))
        n, *ar = grande("5\n1 2\n1 3\n3 4\n3 5\n", "n = int(input())\nfor _ in range(n - 1): a, b = map(int, input().split())")                         # un árbol
        self.assertEqual((n, len(ar)), (["3000"], 2999))
        t, *resto = grande("3\n2\n1 2\n3\n4 5 6\n1\n9\n", "for _ in range(int(input())): n = int(input()); a = list(map(int, input().split()))")        # varios casos: uno, y grande
        self.assertEqual((t, resto[0], len(resto[1])), (["1"], ["3000"], 3000))
        self.assertEqual([len(x) for (x,) in grande("abcab\nab\n", "s = input()\nt = input()")], [3000, 3000])                                         # textos
        filas = grande("3 4\n#..#\n....\n.##.\n", "n, m = map(int, input().split())\nfor _ in range(n): f = input()", 60)                              # un mapa
        self.assertEqual((filas[0], len(filas), {len(f) for f, in filas[1:]}), (["60", "60"], 61, {60}))
        grupos = grande("6 3\n2 1 4\n3 2 3 5\n1 6\n", "n, m = map(int, input().split())\nfor _ in range(m): k, *a = map(int, input().split())")       # muchos grupos, pero no muy grandes: entre todos, unos pocos n
        self.assertEqual((grupos[0], len(grupos), max(len(x) for x in grupos[1:])), (["3000", "3000"], 3001, 6))
        palabras = grande("3\nab\nbca\na\n", "n = int(input())\nfor _ in range(n): s = input()")
        self.assertEqual((len(palabras), max(len(x) for (x,) in palabras[1:])), (3001, 5))
        jefes = grande("5\n-1\n1\n2\n1\n-1\n", "n = int(input())\np = [int(input()) for _ in range(n)]", 100000)                                      # el de cada uno, sin mirar todos los anteriores
        self.assertEqual((len(jefes), jefes[1]), (100001, ["-1"]))
        casos = grande("3\n1 7 3\n2\n5 6\n0\n", "while True:\n    n = int(input())\n    if n == 0: break\n    a = input()")                               # hasta un 0: uno, y grande
        self.assertEqual((casos[0], len(casos[1]), casos[2]), (["3000"], 3000, ["0"]))
        sumas = grande("3 4\n5 6\n1 1\n", "import sys\nfor x in sys.stdin: a, b = map(int, x.split())")
        self.assertEqual((len(sumas), {len(x) for x in sumas}), (3000, {2}))
        self.assertEqual(agranda("print(7)\n", 3000), "print(7)\n")

    def test_formas(self):
        """Los datos que suelen dar problemas. Lo que no se puede poner así, igual que estaba."""
        def con(forma, entrada, codigo="", n=50):
            g = agranda(deduce(entrada, codigo), n)
            otra = con_forma(g, forma)
            r = corre(otra)
            self.assertIsNone(r["error"], otra)
            return None if otra == g else [x.split() for x in r["salida"].splitlines()]
        random.seed(8)
        lista, dos = "6\n3 1 4 1 5 2\n", "n = int(input())\nfor _ in range(n - 1): a, b = map(int, input().split())"
        a, b, c = (list(map(int, con(f, lista)[1])) for f in FORMAS[:3])
        self.assertEqual((a, b, len(set(c)), len(c)), (sorted(a), sorted(b, reverse=True), 1, 50))
        self.assertEqual([con(f, lista) for f in FORMAS[3:]], [None, None])
        self.assertEqual([con(f, "5\n3 1 4 5 2\n")[1] for f in FORMAS[:2]], [[str(x) for x in range(1, 51)], [str(x) for x in range(50, 0, -1)]])      # una permutación
        self.assertEqual(len(set(con("iguales", "abcab\n", "s = input()")[0][0])), 1)
        filas = con("ordenados", "3\n4 1\n2 7\n2 3\n", "n = int(input())\nfor _ in range(n): a, b = map(int, input().split())")[1:]               # filas de números
        self.assertEqual(filas, sorted(filas, key=lambda f: tuple(map(int, f))))
        for f, mas in (("en fila", 2), ("en estrella", 49)):
            aristas = con(f, "5\n1 2\n1 3\n3 4\n3 5\n", dos)[1:]                                                                                  # un árbol
            self.assertEqual((len(aristas), max(Counter(sum(aristas, [])).values())), (49, mas))
            jefes = con(f, "5\n1 1 2 3\n", "n = int(input())\np = list(map(int, input().split()))")[1]                                             # y con el padre de cada uno
            self.assertEqual(jefes, [str(i) for i in range(1, 50)] if mas == 2 else ["1"] * 49)
            cab, *ar = con(f, "5 6\n1 2\n1 3\n2 4\n3 4\n4 5\n2 5\n", "n, m = map(int, input().split())\nfor _ in range(m): a, b = map(int, input().split())")      # un grafo
            self.assertEqual((cab, len(ar), len({tuple(x) for x in ar})), (["50", "50"], 50, 50))
            self.assertTrue(all(1 <= int(u) < int(v) <= 50 for u, v in ar))
        self.assertIsNone(con("ordenados", "7\n", "n = int(input())"))

    def test_si_no_se_sabe(self):
        """Lo que no se entiende se deja como estaba, y se dice; y con nada, por dónde empezar."""
        self.assertIn('print("3+2*4")  # esto no lo sé cambiar', deduce("3+2*4\n"))
        self.assertEqual(deduce(""), NO_SE)
        self.assertEqual(deduce("\n".join(f"{'ab'[i % 2]}{i}" for i in range(500))), NO_SE)
        self.assertLess(len(deduce("200000\n" + " ".join(map(str, range(200000))))), 200)

    def test_con_los_ejercicios(self):
        """Con las entradas que salen del ejemplo de cada ejercicio, su solución no se rompe. No siempre se acierta: aquí van los de Python."""
        suyas = [f for f in contribuir.todas() if f.lenguaje == "python" and f.autor == "ejemplo" and f.entrada.strip()]
        random.seed(3)
        suyas = random.sample(suyas, min(45, len(suyas)))
        bien = 0
        for f in suyas:
            es = [x["salida"] for x in prueba("python", deduce(f.entrada, f.juez or f.codigo), [""] * 4, 1.0)]
            bien += not any(x["error"] or f.juez and x["juez"]["mal"] for x in prueba("python", f.codigo, es, .5, f.juez))
        self.assertGreater(bien / len(suyas), .8)

    def test_encuentra_el_fallo(self):
        """Lo que importa: que con ellas se note que un programa está mal."""
        n = "n = int(input())\na = list(map(int, input().split()))\n"
        for ejemplo, bueno, malo in (
            ("5\n4 1 7 7 2\n", n + "print(max(a))\n", n + "m = 0\nfor i in range(1, n):\n    m = max(m, a[i])\nprint(m)\n"),
            ("4\n-1 3 -2 5\n", n + "print(max(a))\n", n + "m = 0\nfor x in a:\n    m = max(m, x)\nprint(m)\n"),
            ("5\n4 1 7 7 2\n", n + "print(len(set(a)))\n", n + "a.sort()\nprint(sum(a[i] != a[i + 1] for i in range(n - 1)))\n"),
        ):
            trazar("python", bueno, ejemplo)
            es = hace(ejemplo)[1]
            pares = zip(prueba("python", bueno, es), prueba("python", malo, es))
            self.assertTrue(any(not coincide(b["salida"], a["salida"]) for a, b in pares), malo)


if __name__ == "__main__":
    unittest.main()
