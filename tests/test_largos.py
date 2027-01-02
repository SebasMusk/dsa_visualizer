"""Programas con constantes de concurso: bucles de un millón de vueltas y arrays de 200005. Lo que sobra no se enseña, y se dice."""
import shutil
import time
import unittest

from cpp import falta
from instrumentor import VUELTAS
from traza import trazar
from vistas.recorte import indice

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
LENGUAJES = ["python"] + ([] if falta() else ["cpp"])


def saltos(t):
    return [p["salta"] for p in t["pasos"] if "salta" in p]


def final(t):
    """Con qué acaba cada variable."""
    res = {}
    for p in t["pasos"]:
        for n in p.get("quita", ()):
            res.pop(n, None)
        res.update(p.get("cambia", {}))
    return res


class Encogen(unittest.TestCase):
    """Una lista que pasa de 64 y luego se queda en menos: se ve lo que hay, y no lo que llegó a haber."""

    def test_colas_pilas_y_vectores(self):
        casos = [("cpp", H + "int main() {\n%s q;\nfor (int i = 0; i < 90; i++) q.%s(i);\nwhile (q.size() > 2) q.%s();\ncout << q.size();\n}\n" % x, y)
                 for x, y in ((("queue<int>", "push", "pop"), [88, 89]), (("stack<int>", "push", "pop"), [0, 1]), (("vector<int>", "push_back", "pop_back"), [0, 1]), (("deque<int>", "push_back", "pop_front"), [88, 89]))]
        casos += [("cpp", H + "int main() {\nvector<int> q(90, 5);\nq[80] = 1;\nq.resize(3);\nq.push_back(7);\n}\n", [5, 5, 5, 7]),
                  ("python", "from collections import deque\nq = deque()\nfor i in range(90):\n    q.append(i)\nwhile len(q) > 2:\n    q.popleft()\nprint(len(q))\n", [88, 89]),
                  ("python", "q = [5] * 90\nq[80] = 1\ndel q[3:]\nq.append(7)\n", [5, 5, 5, 7])]
        for lenguaje, codigo, queda in casos:
            if lenguaje in LENGUAJES:
                with self.subTest(codigo):
                    t = trazar(lenguaje, codigo)
                    self.assertEqual(final(t)["q"], queda)
                    self.assertEqual(t["variables"]["q"].get("n", 90), 90)
                    if "n" in t["variables"]["q"]:                        # si no ha viajado entera, se dice cuánto mide en cada paso
                        self.assertEqual([p["mide"]["q"] for p in t["pasos"] if "q" in p.get("mide", ())][-1], len(queda))

    def test_de_un_array_solo_lo_que_se_usa(self):
        for lenguaje in LENGUAJES:
            t = trazar(lenguaje, "a = [0] * 200\nfor i in range(5):\n    a[i] = i\n" if lenguaje == "python" else H + "int a[200];\nint main() {\nfor (int i = 0; i < 5; i++)\na[i] = i;\n}\n")
            largos = {len(p["cambia"]["a"]) for p in t["pasos"] if "a" in p.get("cambia", {})}
            self.assertEqual((t["variables"]["a"]["n"], len(largos), max(largos) < 10, [p for p in t["pasos"] if "mide" in p]), (200, 1, True, []))


class Bucles(unittest.TestCase):
    def en_los_dos(self, python, cpp, entrada="", **k):
        for lenguaje in LENGUAJES:
            with self.subTest(lenguaje):
                t = trazar(lenguaje, python if lenguaje == "python" else H + cpp, entrada, **k)
                self.assertTrue(t["pasos"][-1]["fin"])
                yield lenguaje, t

    def test_precalcular_un_millon(self):
        """Se ven las primeras vueltas, se salta a la última y se llega a lo que importa."""
        for lenguaje, t in self.en_los_dos(
                "N, M = 10**6, 10**9 + 7\nf = [1] * (N + 1)\nfor i in range(1, N + 1):\n    f[i] = f[i - 1] * i % M\nfor _ in range(int(input())):\n    print(f[int(input())])\n",
                "const int N = 1e6, M = 1e9 + 7;\nlong long f[N + 1];\nint main() {\nf[0] = 1;\nfor (int i = 1; i <= N; i++)\nf[i] = f[i - 1] * i % M;\nint q;\ncin >> q;\nwhile (q--) {\nint n;\ncin >> n;\ncout << f[n] << '\\n';\n}\n}\n",
                "3\n5\n1\n10\n"):
            self.assertEqual((t["error"], t["truncada"], t["salida"].split()), (None, False, ["120", "1", "3628800"]))
            linea = 3 if lenguaje == "python" else 7
            self.assertEqual(saltos(t), [[linea, 10 ** 6 - VUELTAS]])
            self.assertLess(len(t["pasos"]), 100)
            antes = [p["cambia"]["i"] for p in t["pasos"][:[i for i, p in enumerate(t["pasos"]) if "salta" in p][0]] if "i" in p.get("cambia", {})]
            self.assertEqual(antes, list(range(1, VUELTAS + 1)))
            self.assertEqual(final(t)["f"][:6], [1, 1, 2, 6, 24, 120])

    def test_si_caben_no_se_quita_nada(self):
        """Salvo que sean tantas que nadie las vaya a mirar una a una."""
        for n in (200, 201):
            for lenguaje, t in self.en_los_dos(f"s = 0\nfor i in range({n}):\n    s += i\nprint(s)\n", f"int main() {{\nint s = 0;\nfor (int i = 0; i < {n}; i++) {{\ns += i;\n}}\ncout << s;\n}}\n"):
                linea = 2 if lenguaje == "python" else 5
                self.assertEqual((saltos(t), t["truncada"], int(t["salida"])), ([[linea, n - VUELTAS]] if n > 200 else [], False, n * (n - 1) // 2))

    def test_menos_si_estan_unos_dentro_de_otros(self):
        """Llenar una tabla de 505 x 505 se entiende enseguida, y se dibuja solo la parte que se usa luego."""
        for lenguaje, t in self.en_los_dos(
                "N = 505\nd = [[0] * N for _ in range(N)]\nfor i in range(N):\n    for j in range(N):\n        d[i][j] = 0 if i == j else 10**9\nn, m = map(int, input().split())\nfor _ in range(m):\n    a, b, c = map(int, input().split())\n    d[a][b] = d[b][a] = c\n"
                "for k in range(1, n + 1):\n    for i in range(1, n + 1):\n        for j in range(1, n + 1):\n            d[i][j] = min(d[i][j], d[i][k] + d[k][j])\nprint(d[1][n])\n",
                "const int N = 505;\nint d[N][N];\nint main() {\nfor (int i = 0; i < N; i++)\nfor (int j = 0; j < N; j++) d[i][j] = i == j ? 0 : 1e9;\nint n, m;\ncin >> n >> m;\nwhile (m--) {\nint a, b, c;\ncin >> a >> b >> c;\nd[a][b] = d[b][a] = c;\n}\n"
                "for (int k = 1; k <= n; k++)\nfor (int i = 1; i <= n; i++)\nfor (int j = 1; j <= n; j++) d[i][j] = min(d[i][j], d[i][k] + d[k][j]);\ncout << d[1][n];\n}\n",
                "4 4\n1 2 5\n2 3 1\n3 4 2\n1 4 20\n"):
            self.assertEqual((t["salida"].strip(), {k for _, k in saltos(t)} - {481}), ("8", {505 - VUELTAS // 2}))      # la de hacer las filas, en Python, está sola
            self.assertLess(len(t["pasos"]), 600)
            tablas = [p["cambia"]["d"] for p in t["pasos"] if "d" in p.get("cambia", {})]
            self.assertEqual({(len(d), len(f)) for d in tablas[1:] for f in d}, {(5, 5)}, lenguaje)
            self.assertEqual(tablas[-1][1:], [[10 ** 9, 0, 5, 6, 8], [10 ** 9, 5, 0, 1, 3], [10 ** 9, 6, 1, 0, 2], [10 ** 9, 8, 3, 2, 0]])

    def test_unos_dentro_de_otros(self):
        for _, t in self.en_los_dos(
                "n = 50\nc = 0\nfor i in range(n):\n    for j in range(n):\n        for k in range(n):\n            c += 1\nprint(c)\n",
                "int main() {\nint n = 50, c = 0;\nfor (int i = 0; i < n; i++) {\nfor (int j = 0; j < n; j++) {\nfor (int k = 0; k < n; k++) {\nc++;\n}\n}\n}\ncout << c;\n}\n"):
            self.assertEqual((t["truncada"], t["salida"].strip(), final(t).get("c")), (False, "125000", 125000))
            self.assertLessEqual(len(t["pasos"]), 1500)
            por = {}
            for l, k in saltos(t):
                por.setdefault(l, set()).add(k)
            self.assertEqual(len(por), 3)                    # de los tres
            self.assertEqual(len({k for ks in por.values() for k in ks}), 1)      # y a todos les quedan las mismas

    def test_salir_por_en_medio(self):
        """Con un return, un break o una excepción, también se sabe cuántas vueltas han pasado."""
        for lenguaje, t in self.en_los_dos(
                "def busca(a, x):\n    for i in range(len(a)):\n        if a[i] == x:\n            return i\nprint(busca(list(range(5000)), 4000))\n",
                "int busca(const vector<int>& a, int x) {\nfor (int i = 0; i < (int)a.size(); i++) {\nif (a[i] == x) return i;\n}\nreturn -1;\n}\nint main() {\nvector<int> a(5000);\niota(a.begin(), a.end(), 0);\ncout << busca(a, 4000);\n}\n"):
            ultima = lenguaje == "cpp"                       # en C++ se enseña también la vuelta en la que sale
            self.assertEqual([k for _, k in saltos(t)], [4001 - VUELTAS - ultima])
            i = next(i for i, p in enumerate(t["pasos"]) if "salta" in p)
            self.assertEqual(t["pasos"][i]["cambia"]["i"], 4000)
            self.assertRegex(t["pasos"][i + 1]["llamada"]["texto"], "→ 4000$")
            self.assertEqual(t["pasos"][i + 1].get("si"), [[5, True]] if ultima else None)
        for lenguaje, t in self.en_los_dos(
                "c = 0\ntry:\n    for i in range(20000):\n        c += 1\n        if i == 9000:\n            raise ValueError\nexcept ValueError:\n    c = 5\nwhile True:\n    c += 1\n    if c > 4000:\n        break\nprint(c)\n",
                "int main() {\nint c = 0;\ntry {\nfor (int i = 0; i < 20000; i++) {\nc++;\nif (i == 9000) throw 3;\n}\n} catch (int e) {\nc = 5;\n}\nwhile (true) {\nc++;\nif (c > 4000) break;\n}\ncout << c;\n}\n"):
            self.assertEqual(([k for _, k in saltos(t)], t["salida"].strip()), ([9001 - VUELTAS - (lenguaje == "cpp"), 3996 - VUELTAS - (lenguaje == "cpp")], "4001"))

    def test_se_rompe_en_una_que_no_se_ve(self):
        """Lo que valía todo cuando ha fallado, aunque sea en la vuelta 3001."""
        for _, t in self.en_los_dos("a = [0] * 3000\nfor i in range(3001):\n    a[i] = 2 * i\n", "int main() {\nvector<int> a(3000);\nfor (int i = 0; i <= 3000; i++) {\na[i] = 2 * i;\n}\n}\n"):
            self.assertEqual(final(t)["i"], 3000)
            self.assertEqual(len(saltos(t)), 1)
            self.assertIn("rango" if t["lenguaje"] == "cpp" else "lista", t["error"]["mensaje"].lower())
        for _, t in self.en_los_dos(
                "def f(n):\n    s = 0\n    for i in range(1, n):\n        s += 10 // (i - 777)\n    return s\nfor t in range(1, 3000):\n    print(f(t))\n",
                "int f(int n) {\nint s = 0;\nfor (int i = 1; i < n; i++) {\ns += 10 / (i - 777);\n}\nreturn s;\n}\nint main() {\nfor (int t = 1; t < 3000; t++) {\ncout << f(t) << '\\n';\n}\n}\n"):
            v = final(t)
            self.assertEqual((v["i"], v["n"], t["error"]["linea"]), (777, 778, t["error"]["linea"]))      # dentro de la función en la que ha fallado
            self.assertEqual(t["pasos"][-1]["linea"], t["error"]["linea"])

    def test_no_acaba(self):
        for lenguaje, t in self.en_los_dos("x, v = 1, 0\nwhile x != 0:\n    x = x * 2 % 7\n    v += 1\n", "int main() {\nint x = 1, v = 0;\nwhile (x != 0) {\nx = x * 2 % 7;\nv++;\n}\n}\n", limite=1.0):
            self.assertIn(t["error"]["tipo"], ("timeout", "TimeoutError"))
            self.assertEqual(len(saltos(t)), 1)
            self.assertGreater(final(t)["v"], 10000)         # por dónde iba
        t0 = time.time()                                     # y si no acaba una función a la que se llama en una vuelta que no se ve
        t = trazar("python", "def f(n):\n    while n != 1:\n        n = n // 2 if n % 2 == 0 else n + 2\nfor i in range(3000):\n    if i == 2500:\n        f(7)\n", limite=1.0)
        self.assertLess(time.time() - t0, 3)
        self.assertEqual((t["error"]["tipo"], t["error"]["linea"] in (2, 3)), ("TimeoutError", True))
        self.assertIn("n", final(t))

    def test_de_una_linea(self):
        for _, t in self.en_los_dos("s = 0\nfor i in range(5000): s += i\nprint(s)\n", "int main() {\nint s = 0;\nfor (int i = 0; i < 5000; i++) s += i;\ncout << s;\n}\n"):
            self.assertEqual(([k for _, k in saltos(t)], t["salida"].strip()), ([5000 - VUELTAS], "12497500"))

    def test_nodos(self):
        """Los que nacen en las vueltas que no se enseñan también están al final."""
        for _, t in self.en_los_dos(
                "class N:\n    def __init__(self, x, s):\n        self.x = x\n        self.s = s\nc = None\nfor i in range(150):\n    for j in range(20):\n        pass\n    c = N(i, c)\nk = 0\nwhile c:\n    k += c.x\n    c = c.s\nprint(k)\n",
                "struct N { int x; N* s; };\nint main() {\nN* c = nullptr;\nfor (int i = 0; i < 1500; i++) {\nc = new N{i, c};\n}\nint k = 0;\nwhile (c) {\nk += c->x;\nc = c->s;\n}\ncout << k;\n}\n"):
            self.assertFalse(t["truncada"])
            self.assertIn(t["salida"].strip(), ("11175", "1124250"))

    def test_recursion(self):
        """Aquí no hay bucles que cortar: se ve hasta donde cabe."""
        for _, t in self.en_los_dos("def f(n):\n    return n if n < 2 else f(n - 1) + f(n - 2)\nprint(f(20))\n", "int f(int n) {\nreturn n < 2 ? n : f(n - 1) + f(n - 2);\n}\nint main() {\ncout << f(20);\n}\n"):
            self.assertEqual((t["truncada"], saltos(t), t["salida"].strip()), (True, [], "6765"))

    def test_una_comprension(self):
        t = trazar("python", "a = [i * i % 97 for i in range(4000)]\ns = sum(x + 1 for x in a)\nprint(s, any(x > 200 for x in a))\n")
        self.assertEqual((t["error"], t["truncada"], t["salida"].split()[1]), (None, False, "False"))
        self.assertEqual(len(final(t)["a"]), 300)


class Listas(unittest.TestCase):
    def test_casillas_sueltas(self):
        """cnt[500000]++ también se ve."""
        programas = {"python": "n = int(input())\ncnt = [0] * 1000001\nfor x in map(int, input().split()):\n    cnt[x] += 1\nprint(cnt[5])\n",
                     "cpp": H + "int main() {\nint n;\ncin >> n;\nvector<int> cnt(1000001);\nwhile (n--) {\nint x;\ncin >> x;\ncnt[x]++;\n}\ncout << cnt[5];\n}\n"}
        for lenguaje in LENGUAJES:
            with self.subTest(lenguaje):
                t = trazar(lenguaje, programas[lenguaje], "5\n500000 7 500000 3 99999\n")
                d = t["variables"]["cnt"]
                self.assertEqual((d["n"], d["casillas"]), (1000001, [0, 1, 2, 3, 4, 5, 6, 7, 99999, 500000]))
                self.assertEqual(final(t)["cnt"], [0, 0, 0, 1, 0, 0, 0, 1, 1, 2])
                self.assertEqual([p["cambia"]["cnt"][9] for p in t["pasos"] if "cnt" in p.get("cambia", {})], [0, 1, 1, 2, 2, 2])

    def test_hasta_donde_se_usa(self):
        """p[i] = i para los 200005, y solo hay seis."""
        programas = {"python": "N = 200005\np = list(range(N))\ndef find(x):\n    while p[x] != x:\n        x = p[x]\n    return x\nn, m = map(int, input().split())\nfor _ in range(m):\n    a, b = map(int, input().split())\n    p[find(a)] = find(b)\nprint(sum(find(i) == i for i in range(1, n + 1)))\n",
                     "cpp": H + "const int N = 200005;\nint p[N];\nint find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }\nint main() {\nfor (int i = 0; i < N; i++) p[i] = i;\nint n, m;\ncin >> n >> m;\nwhile (m--) {\nint a, b;\ncin >> a >> b;\np[find(a)] = find(b);\n}\nint c = 0;\nfor (int i = 1; i <= n; i++) c += find(i) == i;\ncout << c;\n}\n"}
        for lenguaje in LENGUAJES:
            with self.subTest(lenguaje):
                t = trazar(lenguaje, programas[lenguaje], "6 3\n1 2\n3 4\n2 3\n")
                self.assertEqual((t["salida"].strip(), t["variables"]["p"]["vista"], t["variables"]["p"]["n"]), ("3", "bosque", 200005))
                self.assertLessEqual(len(final(t)["p"]), 25)
                self.assertNotIn("casillas", t["variables"]["p"])

    def test_fenwick(self):
        """Al sumar se sube hasta el final del array: se dibuja lo que hay debajo, y lo de más arriba va de golpe."""
        programas = {"python": "N = 200005\nt = [0] * N\ndef suma(i, x):\n    while i < N:\n        t[i] += x\n        i += i & -i\ndef hasta(i):\n    s = 0\n    while i > 0:\n        s += t[i]\n        i -= i & -i\n    return s\nn = int(input())\nfor i, x in enumerate(map(int, input().split()), 1):\n    suma(i, x)\nprint(hasta(5))\n",
                     "cpp": H + "const int N = 200005;\nint t[N];\nvoid suma(int i, int x) {\nfor (; i < N; i += i & -i) t[i] += x;\n}\nint hasta(int i) {\nint s = 0;\nfor (; i > 0; i -= i & -i) s += t[i];\nreturn s;\n}\nint main() {\nint n;\ncin >> n;\nfor (int i = 1; i <= n; i++) {\nint x;\ncin >> x;\nsuma(i, x);\n}\ncout << hasta(5);\n}\n"}
        for lenguaje in LENGUAJES:
            with self.subTest(lenguaje):
                t = trazar(lenguaje, programas[lenguaje], "8\n3 1 4 1 5 9 2 6\n")
                self.assertEqual((t["salida"].strip(), t["variables"]["t"]["vista"], final(t)["t"]), ("14", "fenwick", [0, 3, 4, 4, 9, 5, 14, 2, 31]))
                self.assertEqual({k for _, k in saltos(t)}, {14})      # 16, 32… 131072
                self.assertLess(len(t["pasos"]), 130)

    def test_las_que_se_consultan(self):
        """De una criba, las primeras y las que se miran luego. Si no, con un millón, todo lo que se ve son múltiplos de tres."""
        programas = {"python": "N = 1000001\nmenor = list(range(N))\nfor i in range(2, 1001):\n    if menor[i] == i:\n        for j in range(i * i, N, i):\n            if menor[j] == j:\n                menor[j] = i\nx = int(input())\nwhile x > 1:\n    print(menor[x])\n    x //= menor[x]\n",
                     "cpp": H + "const int N = 1000001;\nint menor[N];\nint main() {\nfor (int i = 1; i < N; i++) menor[i] = i;\nfor (int i = 2; i * i < N; i++) {\nif (menor[i] == i) {\nfor (int j = i * i; j < N; j += i) if (menor[j] == j) menor[j] = i;\n}\n}\nint x;\ncin >> x;\nwhile (x > 1) {\ncout << menor[x] << ' ';\nx /= menor[x];\n}\n}\n"}
        for lenguaje in LENGUAJES:
            with self.subTest(lenguaje):
                t = trazar(lenguaje, programas[lenguaje], "999978\n")
                van = t["variables"]["menor"]["casillas"]
                self.assertEqual((t["salida"].split(), van[:80]), (["2", "3", "7", "29", "821"], list(range(80))))
                self.assertLess(len(van), 120)
                self.assertEqual([final(t)["menor"][van.index(k)] for k in (999978, 499989, 166663, 23809, 821)], [2, 3, 7, 29, 821])

    def test_arbol_de_segmentos(self):
        """Con 262144 hojas y seis números: solo los nodos por los que se pasa, y de los niveles en los que no hay nada nuevo no se cuenta uno a uno."""
        programas = {"python": "N = 1 << 18\nt = [0] * (2 * N)\ndef pon(i, x):\n    i += N\n    t[i] = x\n    while i > 1:\n        i //= 2\n        t[i] = t[2 * i] + t[2 * i + 1]\ndef suma(l, r):\n    s = 0\n    l += N\n    r += N\n    while l < r:\n        if l & 1:\n            s += t[l]\n            l += 1\n        if r & 1:\n            r -= 1\n            s += t[r]\n        l //= 2\n        r //= 2\n    return s\n"
                               "for i, x in enumerate(map(int, input().split())):\n    pon(i, x)\nprint(suma(1, 5))\n",
                     "cpp": H + "const int N = 1 << 18;\nint t[2 * N];\nvoid pon(int i, int x) {\ni += N;\nt[i] = x;\nwhile (i > 1) {\ni /= 2;\nt[i] = t[2 * i] + t[2 * i + 1];\n}\n}\nint suma(int l, int r) {\nint s = 0;\nfor (l += N, r += N; l < r; l >>= 1, r >>= 1) {\nif (l & 1) s += t[l++];\nif (r & 1) s += t[--r];\n}\nreturn s;\n}\n"
                               "int main() {\nint x;\nfor (int i = 0; cin >> x; i++) pon(i, x);\ncout << suma(1, 5);\n}\n"}
        for lenguaje in LENGUAJES:
            with self.subTest(lenguaje):
                t = trazar(lenguaje, programas[lenguaje], "3 1 4 1 5 9\n")
                d, v = t["variables"]["t"], final(t)["t"]
                self.assertEqual((t["salida"].strip(), d["vista"], d["niveles"]), ("11", "segmentos", [0, 15, 16, 17, 18]))
                self.assertEqual([v[d["casillas"].index(k)] for k in (1, 32768, 65536, 65537, 1 << 18, (1 << 18) + 5)], [23, 23, 9, 14, 3, 9])
                primera = next(p["cambia"]["t"] for p in t["pasos"] if "t" in p.get("cambia", {}))
                self.assertEqual(set(primera), {0})          # y al principio no había nada
                linea = next(k for k, li in enumerate(t["codigo"], 1) if li.lstrip().startswith("while") and "> 1" in li)
                self.assertEqual({l for l, _ in saltos(t)}, {linea})
                self.assertLess(len(t["pasos"]), 150)

    @unittest.skipUnless(shutil.which("node"), "hace falta node")
    def test_se_dibujan(self):
        from tests.test_visor import dibuja
        arbol = "N = 1 << 17\nt = [0] * (2 * N)\ndef sube(v, l, r, p):\n    t[v] += 1\n    if l == r:\n        return\n    m = (l + r) // 2\n    if p <= m:\n        sube(2 * v, l, m, p)\n    else:\n        sube(2 * v + 1, m + 1, r, p)\nfor p in map(int, input().split()):\n    sube(1, 0, N - 1, p)\nprint(t[1])\n"
        t = trazar("python", arbol, "5 3 100000 4\n")
        self.assertGreater(max(t["variables"]["t"]["casillas"]), 1 << 17)
        r = dibuja({"arbol": t})["arbol"]
        self.assertEqual((r["mal"], r["pintado"] > 0), ([], True))

    def test_filas_de_texto(self):
        """string g[1005]:  el mapa son las que se leen, y así se dibuja como un mapa."""
        programas = {"python": "n = int(input())\ng = [''] * 1005\nfor i in range(n):\n    g[i] = input()\nprint(sum(g[i][j] == '#' for i in range(n) for j in range(4)))\n",
                     "cpp": H + "string g[1005];\nint main() {\nint n, c = 0;\ncin >> n;\nfor (int i = 0; i < n; i++) cin >> g[i];\nfor (int i = 0; i < n; i++)\nfor (int j = 0; j < 4; j++) c += g[i][j] == '#';\ncout << c;\n}\n"}
        for lenguaje in LENGUAJES:
            with self.subTest(lenguaje):
                t = trazar(lenguaje, programas[lenguaje], "3\n#..#\n.#..\n###.\n")
                self.assertEqual((t["salida"].strip(), t["variables"]["g"]["vista"], final(t)["g"]), ("6", "rejilla", ["#..#", ".#..", "###."]))

    def test_indices(self):
        v = {"i": 7, "a": [4, 5, [1, 2]], "p": {"x": 3}, "s": "abc", "d.n": 9, "c": "c", "q": [6, 8]}
        for texto, py, vale in (("i+1", True, 8), ("i/2", False, 3), ("a[1]-1", False, 4), ("a[2][0]", True, 1), ("p.x", False, 3), ("p->x", False, 3), ("c-'a'", False, 2), ("ord(c)-97", True, 2), ("n", False, 9), ("q.second", False, 8),
                                ("i++", False, 7), ("++i", False, 8), ("(int)i%4", False, 3), ("s.size()", False, 3), ("len(s)", True, 3), ("min(i,3)", True, 3), ("1LL*i<<2", False, 28), ("-1", True, -1), ("a[9]", True, None), ("f(i)", True, None),
                                ("i/0", False, None), ("i ? 1 : 2", False, None), ("nada", True, None), ("p", True, None), ("", True, None), ("i>>1|1", False, 3)):
            self.assertEqual(indice(texto, v, py), vale, texto)


if __name__ == "__main__":
    unittest.main()
