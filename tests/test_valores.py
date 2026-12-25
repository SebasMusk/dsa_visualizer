"""Lo que se lee junto a cada línea del código: qué ha cambiado, qué ha decidido cada if y qué devuelve cada función."""
import shutil
import unittest

from cpp import falta
from tests.test_visor import dibuja
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Valores(unittest.TestCase):
    def junto_a(self, lenguaje, codigo, entrada=""):
        """{línea sin espacios: texto que lleva al lado}, al acabar el programa."""
        t = trazar(lenguaje, codigo, entrada)
        self.assertIsNone(t["error"])
        return {t["codigo"][int(k) - 1].strip(): v for k, v in dibuja({"t": t})["t"]["valores"].items()}

    def en_los_dos(self, python, cpp, esperado, entrada=""):
        """`esperado`: (línea de Python, línea de C++, texto en Python, texto en C++ si no es el mismo)."""
        p = self.junto_a("python", python, entrada)
        c = self.junto_a("cpp", H + cpp, entrada) if not falta() else None
        for de_python, de_cpp, *texto in esperado:
            with self.subTest(de_python):
                self.assertEqual(p.get(de_python, ""), texto[0])
                if c is not None:
                    self.assertEqual(c.get(de_cpp, ""), texto[-1])

    def test_bucle_e_if(self):
        self.en_los_dos("a = [5, 2, 8]\nmejor = 0\nfor i in range(3):\n    if a[i] > mejor:\n        mejor = a[i]\n    else:\n        a[i] = 0\nprint(mejor)\n",
                        "int main() {\nvector<int> a = {5, 2, 8};\nint mejor = 0;\nfor (int i = 0; i < 3; i++) {\nif (a[i] > mejor)\nmejor = a[i];\nelse\na[i] = 0;\n}\ncout << mejor << endl;\n}", [
                            ("a = [5, 2, 8]", "vector<int> a = {5, 2, 8};", "a = [5 2 8]"),
                            ("for i in range(3):", "for (int i = 0; i < 3; i++) {", "i = 0 1 2"),
                            ("if a[i] > mejor:", "if (a[i] > mejor)", "✓ ✗ ✓"),
                            ("mejor = a[i]", "mejor = a[i];", "mejor = 5 8"),
                            ("a[i] = 0", "a[i] = 0;", "a[1] = 0"),
                            ("print(mejor)", "cout << mejor << endl;", "escribe 8⏎"),
                        ])

    def test_llamadas(self):
        """Al volver de una llamada, las variables de antes reaparecen: eso no es un cambio."""
        self.en_los_dos("def fib(n):\n    if n < 2:\n        return n\n    x = fib(n - 1)\n    return x + fib(n - 2)\nk = fib(3)\n",
                        "int fib(int n) {\nif (n < 2)\nreturn n;\nint x = fib(n - 1);\nreturn x + fib(n - 2);\n}\nint main() {\nint k = fib(3);\n}", [
                            ("def fib(n):", "int fib(int n) {", "n = 3 2 1 0 1"),
                            ("if n < 2:", "if (n < 2)", "✗ ✗ ✓ ✓ ✓"),
                            ("return n", "return n;", "→ 1 0 1"),
                            ("x = fib(n - 1)", "int x = fib(n - 1);", "x = 1 1"),
                            ("return x + fib(n - 2)", "return x + fib(n - 2);", "→ 1 2"),
                            ("k = fib(3)", "int k = fib(3);", "k = 2"),
                        ])

    def test_listas_con_el_mismo_nombre(self):
        """Cada llamada tiene su `a`: se ve la de la llamada que está corriendo."""
        self.en_los_dos("def da(a):\n    if len(a) == 1:\n        return a\n    a.pop()\n    return da(a[:1])\nda([7, 8, 9])\n",
                        "vector<int> da(vector<int> a) {\nif (a.size() == 1)\nreturn a;\na.pop_back();\nreturn da(vector<int>(a.begin(), a.begin() + 1));\n}\nint main() {\nda({7, 8, 9});\n}", [
                            ("def da(a):", "vector<int> da(vector<int> a) {", "a = [7]"),
                            ("a.pop()", "a.pop_back();", "a −9"),
                            ("return a", "return a;", "→ [7]"),
                            ("return da(a[:1])", "return da(vector<int>(a.begin(), a.begin() + 1));", "→ [7]"),
                        ])

    @unittest.skipIf(falta(), "no hay compilador de C++")
    def test_iteradores(self):
        c = self.junto_a("cpp", H + "int main() {\nset<int> s = {4, 9};\nmap<string, int> m;\nm[\"ana\"] = 7;\nfor (int x : {5, 1, 12}) {\nauto it = s.lower_bound(x);\ns.insert(x);\n}\nauto q = m.find(\"ana\");\nq->second++;\n}")
        self.assertEqual((c["auto it = s.lower_bound(x);"], c["s.insert(x);"]), ("it → 9 4 end()", "s +5 +1 +12"))
        self.assertEqual((c['auto q = m.find("ana");'], c["q->second++;"]), ("q → ana: 7", "m[ana] = 8"))

    def test_que_indice_ha_fallado(self):
        """Además de la línea, qué índice se ha salido y cuánto mide lo que se indexa."""
        for lenguaje, codigo, dice in (
                ("python", "a = [1, 2, 3]\nfor i in range(3):\n    if a[i] > a[i + 1]:\n        print(i)\n", "a[i+1]: i+1 vale 3, y a tiene 3 (del 0 al 2)"),
                ("python", "def f(v, k):\n    return v[k]\nx = [4, 5]\nf(x, 7)\n", "v[k]: k vale 7, y v tiene 2 (del 0 al 1)"), ("python", "a = []\nprint(a[0])\n", "a está vacía"),
                ("cpp", H + "int main() {\nvector<vector<int>> g(2, vector<int>(3));\nfor (int i = 0; i < 2; i++)\nfor (int j = 0; j < 4; j++)\ng[i][j] = 1;\n}\n", "g[i][j]: j vale 3, y g[i] tiene 3 (del 0 al 2)"),
                ("cpp", H + "int a[5];\nint main() {\nint s = 0;\nfor (int i = 0; i <= 5; i++) s += a[i];\n}\n", "a[i]: i vale 5, y a tiene 5 (del 0 al 4)")):
            if lenguaje == "python" or not falta():
                with self.subTest(codigo):
                    t = trazar(lenguaje, codigo)
                    self.assertIsNotNone(t["error"])
                    if dice.startswith("g[i][j]") or "rango" in t["error"]["mensaje"] or "ndice" in t["error"]["mensaje"] or "lista" in t["error"]["mensaje"]:
                        self.assertEqual(dibuja({"t": t})["t"]["pista"], dice)

    def test_grafo(self):
        self.en_los_dos("from collections import deque\ng = [[1, 2], [], []]\nvis = [False] * 3\nq = deque([0])\nwhile q:\n    u = q.popleft()\n    for v in g[u]:\n        if not vis[v]:\n            vis[v] = True\n            q.append(v)\n",
                        "int main() {\nvector<vector<int>> g = {{1, 2}, {}, {}};\nvector<bool> vis(3);\nqueue<int> q;\nq.push(0);\nwhile (!q.empty()) {\nint u = q.front();\nq.pop();\nfor (int v : g[u])\nif (!vis[v]) {\nvis[v] = true;\nq.push(v);\n}\n}\n}", [
                            ("u = q.popleft()", "int u = q.front();", "u = 0 1 2   q −0 −1 −2", "u = 0 1 2"),
                            ("for v in g[u]:", "for (int v : g[u])", "v = 1 2"),
                            ("vis[v] = True", "vis[v] = true;", "vis[1] = True   vis[2] = True", "vis[1] = true   vis[2] = true"),
                            ("q.append(v)", "q.push(v);", "q +1 +2"),
                        ])

    def test_nodos(self):
        self.en_los_dos("class Nodo:\n    def __init__(self, v):\n        self.v = v\n        self.sig = None\ncabeza = None\nfor x in (1, 2):\n    n = Nodo(x)\n    n.sig = cabeza\n    cabeza = n\n",
                        "struct Nodo {\nint v;\nNodo* sig = nullptr;\nNodo(int v) : v(v) {}\n};\nint main() {\nNodo* cabeza = nullptr;\nfor (int x : {1, 2}) {\nNodo* n = new Nodo(x);\nn->sig = cabeza;\ncabeza = n;\n}\n}", [
                            ("n = Nodo(x)", "Nodo* n = new Nodo(x);", "n → Nodo(1) Nodo(2)"),
                            ("cabeza = n", "cabeza = n;", "cabeza → Nodo(1) Nodo(2)"),
                        ])

    def test_columnas(self):
        """Si «a, b = …» cambia solo una, se escriben las dos: cada columna es una vuelta."""
        self.en_los_dos("for _ in range(3):\n    a, b = map(int, input().split())\n", "int main() {\nint a, b;\nfor (int i = 0; i < 3; i++)\ncin >> a >> b;\n}",
                        [("a, b = map(int, input().split())", "cin >> a >> b;", "a = 1 1 2   b = 5 6 6")], "1 5\n1 6\n2 6\n")

    @unittest.skipIf(falta(), falta() or "")
    def test_nombres_de_cada_funcion(self):
        """En una función, la lista se llama como su parámetro; y si hay un número que se llama igual, es otra cosa."""
        c = self.junto_a("cpp", H + "void pon(vector<int>& t, int v) {\nt[v] = 1;\n}\nint main() {\nvector<int> v(3);\npon(v, 2);\n}")
        self.assertEqual((c["void pon(vector<int>& t, int v) {"], c["t[v] = 1;"], c["vector<int> v(3);"]), ("v = 2", "t[2] = 1", "v = [0 0 0]"))


class Traza(unittest.TestCase):
    """Lo mismo, sin JavaScript: lo que la traza dice de cada línea."""

    def test_nombres_que_chocan(self):
        for lenguaje, codigo in (("python", "v = [1, 2]\ndef f(v):\n    v += 1\n    return v\nf(5)\nv[0] = 3\n"),
                                 ("cpp", H + "int f(int v) { v++; return v; }\nint main() { vector<int> v = {1, 2}; f(5); v[0] = 3; }")):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                t = trazar(lenguaje, codigo)
                vistos = {}
                for p in t["pasos"]:
                    for n, x in p.get("cambia", {}).items():
                        vistos.setdefault(n, []).append(x)
                self.assertEqual(vistos, {"v[]": [[1, 2], [3, 2]], "v": [5, 6]})
                self.assertIn("v[]", t["variables"])

    def test_una_lista_que_antes_era_texto(self):
        """No chocan si no se ven a la vez."""
        t = trazar("python", "a = '1 2'\na = a.split()\n")
        self.assertEqual([p["cambia"] for p in t["pasos"] if "cambia" in p], [{"a": "1 2"}, {"a": ["1", "2"]}])
        self.assertFalse(any("quita" in p for p in t["pasos"]))

    def test_lista_por_comprension(self):
        """Mientras se construye b, a no desaparece (en Python 3.12 lo hacía)."""
        t = trazar("python", "a = [1, 2]\nb = [x * 2 for x in a]\n")
        self.assertFalse([p for p in t["pasos"] if "a" in p.get("quita", ())])

    def test_global_que_cambia_dentro_de_una_funcion(self):
        t = trazar("python", "reloj = 0\ndef tic():\n    global reloj, nueva\n    reloj += 1\n    nueva = [reloj]\ntic()\ntic()\n")
        cambios = [(p["tras"], p["cambia"]) for p in t["pasos"] if p.get("cambia") and "tras" in p]
        self.assertEqual(cambios, [(1, {"reloj": 0}), (4, {"reloj": 1}), (5, {"nueva": [1]}), (4, {"reloj": 2}), (5, {"nueva": [2]})])

    @unittest.skipIf(falta(), falta() or "")
    def test_filas_estrechas(self):
        """int up[200005][3]: las tres columnas, aunque la última acabe en ceros."""
        t = trazar("cpp", H + "int up[200005][3];\nint main() { up[1][0] = 4; up[2][1] = 5; }")
        self.assertEqual({len(f) for p in t["pasos"] for f in p.get("cambia", {}).get("up", [])}, {3})

    @unittest.skipIf(falta(), falta() or "")
    def test_bucles_e_if_raros(self):
        """Los cambios de la condición son de la línea de la condición, también al salir del bucle."""
        t = trazar("cpp", H + "int main() {\nint q = 2, x = 0;\nwhile (q--)\nif (q) x++; else if (x > 5) x = 0;\ndo {\nx += 2;\n} while (x++ < 5);\nif (x == 9) ;\nfor (; x > 6; x--) { }\n}")
        cambios = [(p["tras"], p["cambia"]) for p in t["pasos"] if "cambia" in p]
        self.assertEqual(cambios, [(4, {"q": 2, "x": 0}), (5, {"q": 1}), (6, {"x": 1}), (5, {"q": 0}), (5, {"q": -1}), (8, {"x": 3}), (9, {"x": 4}), (8, {"x": 6}), (9, {"x": 7}), (11, {"x": 6})])
        self.assertEqual([x for p in t["pasos"] for x in p.get("si", [])], [[6, True], [6, False], [6, False]])


if __name__ == "__main__":
    unittest.main()
