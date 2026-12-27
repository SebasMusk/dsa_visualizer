"""Qué casillas se marcan en cada paso: las que ha tocado la línea que acaba de correr, aunque el índice sea una cuenta.
Si no ha tocado ninguna, las que va a tocar la siguiente."""
import shutil
import unittest

from cpp import falta
from tests.test_visor import dibuja
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Casillas(unittest.TestCase):
    def marcas(self, lenguaje, codigo, linea, nombre, cual="aqui", vez=-1):
        """(marcadas, casillas, {casilla: rótulo}) de `nombre` en el último paso en que acaba de correr («aqui») o va a correr
        («linea») la línea que contiene ese texto."""
        t = {**trazar(lenguaje, codigo, ""), "marcas": True}
        self.assertIsNone(t["error"])
        n = next(i for i, c in enumerate(t["codigo"], 1) if linea in c)
        r = dibuja({"t": t})["t"]
        self.assertEqual(r["mal"], [])
        hl = [m[nombre] for m in r["marcas"] if m[cual] == n and nombre in m][vez]
        return sorted(hl.get("current", [])), sorted(hl.get("casilla", [])), hl.get("labels", {})

    def en_los_dos(self, python, cpp, lineas, nombre, sueltas, casillas, rotulos, **k):
        """`lineas`: el texto que busca en Python y en C++. Un rótulo {casilla: (en Python, en C++)} puede ser distinto."""
        for i, (lenguaje, codigo) in enumerate((("python", python), ("cpp", H + "int main() {\n" + cpp + "\n}\n"))):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                self.assertEqual(self.marcas(lenguaje, codigo, lineas[i], nombre, **k), (sueltas, casillas, {c: r[i] if isinstance(r, tuple) else r for c, r in rotulos.items()}))

    def test_mochila_en_una_lista(self):
        self.en_los_dos("p = [2, 3]\ndp = [0] * 6\nfor q in p:\n    for x in range(5, q - 1, -1):\n        dp[x] = max(dp[x], dp[x - q] + 1)\n",
                        "vector<int> p = {2, 3}, dp(6);\nfor (int q : p)\nfor (int x = 5; x >= q; x--)\ndp[x] = max(dp[x], dp[x - q] + 1);",
                        ("dp[x] =", "dp[x] ="), "dp", [2, 5], [], {"5": "x", "2": "x-q"})

    def test_tabla(self):
        self.en_los_dos("a, b = 'sol', 'sal'\ndp = [[0] * 4 for _ in range(4)]\nfor i in range(1, 4):\n    for j in range(1, 4):\n        dp[i][j] = max(dp[i-1][j], dp[i][j-1], dp[i-1][j-1] + (a[i-1] == b[j-1]))\n",
                        "string a = \"sol\", b = \"sal\"; vector<vector<int>> dp(4, vector<int>(4));\nfor (int i = 1; i < 4; i++)\nfor (int j = 1; j < 4; j++)\ndp[i][j] = max({dp[i-1][j], dp[i][j-1], dp[i-1][j-1] + (a[i-1] == b[j-1])});",
                        ("dp[i][j] =", "dp[i][j] ="), "dp", [[3, 3]], [[2, 2], [2, 3], [3, 2]], {"f3": "i", "c3": "j", "f2": "i-1", "c2": "j-1"})

    def test_antes_de_comparar(self):
        """El for no toca la lista: se marca lo que va a mirar el if."""
        self.en_los_dos("a = [3, 1, 2]\nfor j in range(2):\n    if a[j] > a[j + 1]:\n        a[j], a[j + 1] = a[j + 1], a[j]\n",
                        "vector<int> a = {3, 1, 2};\nfor (int j = 0; j < 2; j++)\nif (a[j] > a[j + 1])\nswap(a[j], a[j + 1]);",
                        ("for j", "for (int j"), "a", [1, 2], [], {"1": "j", "2": "j+1"})

    def test_si_solo_se_usa_i_menos_1(self):
        """El rótulo va en la casilla que se lee, no en la i."""
        self.en_los_dos("a = [5, 6, 7]\nt = 0\nfor i in range(1, 4):\n    k = i\n    t += a[i - 1]\n", "vector<int> a = {5, 6, 7}; int t = 0;\nfor (int i = 1; i < 4; i++) {\nint k = i;\nt += a[i - 1];\n}",
                        ("k = i", "k = i;"), "a", [2], [], {"2": "i-1"})

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_la_i_de_otro_bucle(self):
        """Antes de entrar en un bucle, la i que hay es de otro: no señala nada de lo que se va a tocar. Al volver a su principio, sí es la suya."""
        for cuerpo in ("{\n    p[i] = p[i - 1] + a[i];\n}", "p[i] = p[i - 1] + a[i];"):
            codigo = H + "int main() {\nvector<int> a = {1, 2, 3}, p(3);\nfor (int i = 0; i < 3; i++) a[i]++;\nfor (int i = 1; i < 3; i++) " + cuerpo + "\n}\n"
            self.assertEqual(self.marcas("cpp", codigo, "for (int i = 1", "p", cual="linea", vez=0), ([], [], {}))
            self.assertEqual(self.marcas("cpp", codigo, "for (int i = 1", "p", cual="linea", vez=1), ([0, 1], [], {"0": "i-1", "1": "i"}))

    def test_quien_espera_y_quien_esta_visto(self):
        """Lo dice lo que se mete y lo que se mira, se llame como se llame: en una cola de (coste, fila, columna) la casilla es lo segundo y lo
        tercero, y en una de (vértice, pasos), el vértice es lo primero."""
        mapa = "g = ['..#', '...']\n"
        casos = {
            "bfs en una rejilla": ("python", mapa + "from collections import deque\nmarcado = [[False] * 3 for _ in range(2)]\nmarcado[0][0] = True\npendientes = deque([(0, 0)])\nwhile pendientes:\n    f, c = pendientes.popleft()\n"
                                   "    for a, b in ((0, 1), (1, 0)):\n        nf, nc = f + a, c + b\n        if nf < 2 and nc < 3 and g[nf][nc] == '.' and not marcado[nf][nc]:\n            marcado[nf][nc] = True\n            pendientes.append((nf, nc))\n", "g",
                                   (11, 2, [[0, 1], [1, 0]], [[0, 0], [0, 1], [1, 0]])),
            "un set de casillas": ("python", mapa + "hechas = {(0, 0)}\nluego = [(0, 0)]\nwhile luego:\n    f, c = luego.pop()\n    for nf, nc in ((f, c + 1), (f + 1, c)):\n"
                                   "        if nf < 2 and nc < 3 and g[nf][nc] == '.' and (nf, nc) not in hechas:\n            hechas.add((nf, nc))\n            luego.append((nf, nc))\n", "g",
                                   (9, 2, [[0, 1], [1, 0]], [[0, 0], [0, 1], [1, 0]])),
            "dijkstra en una rejilla": ("cpp", H + "int main() {\nvector<vector<int>> g = {{1, 2}, {1, 1}}, lejos(2, vector<int>(2, 1e9));\npriority_queue<array<int, 3>> salen;\nlejos[0][0] = 0;\nsalen.push({0, 0, 0});\nwhile (!salen.empty()) {\n"
                                        "auto [d, f, c] = salen.top();\nsalen.pop();\nif (-d > lejos[f][c]) continue;\nfor (auto [a, b] : {pair{0, 1}, {1, 0}}) {\nint nf = f + a, nc = c + b;\nif (nf > 1 || nc > 1 || lejos[nf][nc] <= -d + g[nf][nc]) continue;\n"
                                        "lejos[nf][nc] = -d + g[nf][nc];\nsalen.push({-lejos[nf][nc], nf, nc});\n}\n}\n}", "g", (16, 2, [[0, 1], [1, 0]], [[0, 0], [0, 1], [1, 0]])),
            "un grafo": ("python", "ady = [[1, 2], [3], [3], []]\nmirados = [False] * 4\nmirados[0] = True\nluego = [(0, 0)]\nwhile luego:\n    u, pasos = luego.pop(0)\n    for v in ady[u]:\n        if not mirados[v]:\n            mirados[v] = True\n"
                         "            luego.append((v, pasos + 1))\n", "ady", (10, 2, ["1", "2"], ["0", "1", "2"])),
            "una cola hecha a mano": ("cpp", H + "int main() {\nvector<vector<int>> g = {{1, 2}, {3}, {3}, {}};\nvector<int> lejos(4, -1);\nint cola[9], ini = 0, fin = 0;\ncola[fin++] = 0;\nlejos[0] = 0;\nwhile (ini < fin) {\nint u = cola[ini++];\n"
                                      "for (int v : g[u]) if (lejos[v] < 0) {\nlejos[v] = lejos[u] + 1;\ncola[fin++] = v;\n}\n}\n}", "g", (13, 2, ["1", "2"], ["0", "1", "2"])),
            "una lista que se recorre mientras crece": ("python", "g = [[1, 2], [3], [3], []]\nlejos = {0: 0}\norden = [0]\nfor u in orden:\n    for v in g[u]:\n        if v not in lejos:\n            lejos[v] = lejos[u] + 1\n            orden.append(v)\n",
                                                        "g", (8, 2, ["1", "2"], ["0", "1", "2"])),
            "el que ya ha salido no espera": ("python", "g = [[1, 2], [3], [3], []]\nlejos = {0: 0}\norden = [0]\nfor u in orden:\n    for v in g[u]:\n        if v not in lejos:\n            lejos[v] = lejos[u] + 1\n            orden.append(v)\n",
                                              "g", (8, 3, ["2", "3"], ["0", "1", "2", "3"])),
            "en una clase, el DFS apunta en una lista y el BFS en otra": ("python", "class G:\n    def __init__(self):\n        self.ady = [[1, 2], [3], [], []]\n        self.vis = [False] * 4\n        self.lejos = [-1] * 4\n    def dfs(self, u):\n"
                                                                          "        self.vis[u] = True\n        for v in self.ady[u]:\n            if not self.vis[v]:\n                self.dfs(v)\n    def bfs(self, s):\n        self.lejos[s] = 0\n        cola = [s]\n        while cola:\n"
                                                                          "            u = cola.pop(0)\n            for v in self.ady[u]:\n                if self.lejos[v] == -1:\n                    self.lejos[v] = self.lejos[u] + 1\n                    cola.append(v)\ng = G()\ng.dfs(0)\ng.bfs(0)\n",
                                                                          "g.ady", (19, 1, ["1"], ["0", "1"])),
            "pares que no son casillas": ("cpp", H + "int main() {\nvector<string> g(2, \"..\");\nvector<int> falta = {1, 1};\nfor (int f = 0; f < 2; f++) {\npriority_queue<pair<int, int>> pq;\nfor (int c = 0; c < 2; c++) pq.push({falta[c], c});\n"
                                          "auto [x, c] = pq.top();\ng[f][c] = 'X';\nfalta[c]--;\n}\n}", "g", (8, 1, [], [])),
        }
        for titulo, (lenguaje, codigo, nombre, (linea, vez, frontera, vistas)) in casos.items():
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(titulo):
                r = dibuja({"t": {**trazar(lenguaje, codigo, ""), "marcas": True}})["t"]
                self.assertEqual(r["mal"], [])
                hl = [m[nombre] for m in r["marcas"] if m["aqui"] == linea and nombre in m][vez - 1]
                self.assertEqual((sorted(hl.get("frontier", [])), sorted(hl.get("visited", []))), (frontera, vistas))

    def test_letras(self):
        self.en_los_dos("s = 'cab'\nc = [0] * 4\nfor i in range(3):\n    c[ord(s[i]) - 97] += 1\n", "string s = \"cab\"; int c[4] = {};\nfor (int i = 0; i < 3; i++)\nc[s[i] - 'a']++;",
                        ("c[ord", "c[s[i]"), "c", [1], [], {"1": "s[i]"})

    def test_una_funcion_que_recibe_cada_vez_una(self):
        """por(r, base) y luego por(base, base): se marca la que toca en cada llamada, y en la segunda, las dos casillas en la misma."""
        python = "def por(a, b, i, j, k):\n    x = a[i][k] * b[k][j]\n    return x\nr, base = [[1, 2], [3, 4]], [[5, 6], [7, 8]]\npor(r, base, 0, 1, 1)\npor(base, base, 0, 1, 1)\n"
        cpp = H + "using M = vector<vector<int>>;\nint por(const M& a, const M& b, int i, int j, int k) {\nint x = a[i][k] * b[k][j];\nreturn x;\n}\nint main() {\nM r = {{1, 2}, {3, 4}}, base = {{5, 6}, {7, 8}};\npor(r, base, 0, 1, 1);\npor(base, base, 0, 1, 1);\n}"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            for vez, en_r, en_base in ((0, [[0, 1]], [[1, 1]]), (-1, [], [[0, 1], [1, 1]])):
                with self.subTest(lenguaje, vez=vez):
                    self.assertEqual((self.marcas(lenguaje, codigo, "= a[i][k]", "r", vez=vez)[1], self.marcas(lenguaje, codigo, "= a[i][k]", "base", vez=vez)[1]), (en_r, en_base))
            t = trazar(lenguaje, codigo)
            self.assertEqual([p["son"] for p in t["pasos"] if "son" in p], [{"a": "r", "b": "base"}, {"a": "base", "b": "base"}])
            r = dibuja({"t": t})["t"]
            self.assertEqual([x for x in r["llamadas"] if "→" in x], ["por(a=r, b=base, i=0, j=1, k=1) → 16", "por(a=base, b=base, i=0, j=1, k=1) → 48"])

    def test_dos_de_lo_mismo(self):
        """Dos grafos que recorre la misma función, o dos objetos de una clase: solo pasa algo en el de esta llamada, y cada uno se queda con lo que se visitó en él, aunque la lista tenga otro nombre fuera."""
        python = "ida, vuelta = [[1], [2], []], [[], [0], [1]]\ndef dfs(g, u, vis):\n    vis[u] = True\n    for v in g[u]:\n        if not vis[v]:\n            dfs(g, v, vis)\na, b = [False] * 3, [False] * 3\ndfs(ida, 1, a)\ndfs(vuelta, 1, b)\nx = 0\n"
        cpp = H + "void dfs(vector<vector<int>>& g, int u, vector<bool>& vis) {\nvis[u] = true;\nfor (int v : g[u]) if (!vis[v]) dfs(g, v, vis);\n}\nint main() {\nvector<vector<int>> ida = {{1}, {2}, {}}, vuelta = {{}, {0}, {1}};\nvector<bool> a(3), b(3);\ndfs(ida, 1, a);\ndfs(vuelta, 1, b);\nint x = 0;\n}"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                en_ida, en_vuelta = (self.recorre(lenguaje, codigo, g) for g in ("ida", "vuelta"))
                self.assertEqual([x for x in en_ida if x != ([], [])], [(["1"], []), (["1"], ["1"]), (["2", "1"], ["1"]), (["2", "1"], ["1", "2"]), (["1"], ["1", "2"]), ([], ["1", "2"])])
                self.assertEqual([x for x in en_vuelta if x != ([], [])], [(["1"], []), (["1"], ["1"]), (["0", "1"], ["1"]), (["0", "1"], ["0", "1"]), (["1"], ["0", "1"]), ([], ["0", "1"])])
        python = "class DSU:\n    def __init__(self, n):\n        self.p = list(range(n))\n    def busca(self, x):\n        while self.p[x] != x:\n            x = self.p[x]\n        return x\nrojo, azul = DSU(3), DSU(3)\nrojo.p, azul.p = [2, 0, 2], [1, 1, 1]\nrojo.busca(1)\nazul.busca(2)\nfor d in (rojo, azul):\n    d.busca(0)\n"
        cpp = H + "struct DSU {\nvector<int> p;\nDSU(int n) : p(n) { iota(p.begin(), p.end(), 0); }\nint busca(int x) {\nwhile (p[x] != x) {\nx = p[x];\n}\nreturn x;\n}\n};\nint main() {\nDSU rojo(3), azul(3);\nrojo.p = {2, 0, 2};\nazul.p = {1, 1, 1};\nrojo.busca(1);\nazul.busca(2);\nfor (DSU* d : {&rojo, &azul}) d->busca(0);\n}"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                r = dibuja({"t": {**trazar(lenguaje, codigo), "marcas": True}})["t"]
                hay = [tuple("".join(map(str, m.get(d + ".p", {}).get("current", []))) for d in ("rojo", "azul")) for m in r["marcas"]]
                self.assertEqual([x for i, x in enumerate(hay) if x != ("", "") and x != hay[i - 1]], [("0", ""), ("2", ""), ("", "1"), ("2", ""), ("", "1")])
                self.assertEqual([x for x in r["llamadas"] if "→" in x], ["rojo.busca(x=1) → 2", "azul.busca(x=2) → 1", "rojo.busca(x=0) → 2", "azul.busca(x=0) → 1"])

    def test_objetos_en_una_lista(self):
        """d[1].une(a, b): el objeto no tiene nombre, pero está en una lista que sí, y se dice cuál es."""
        python = "class DSU:\n    def __init__(self):\n        self.p = [0, 0, 1]\n    def busca(self, x):\n        while self.p[x] != x:\n            x = self.p[x]\n        return x\nd = [DSU(), DSU()]\nd[1].busca(2)\nd[0].busca(1)\n"
        cpp = H + "struct DSU {\nvector<int> p{0, 0, 1};\nint busca(int x) {\nwhile (p[x] != x) {\nx = p[x];\n}\nreturn x;\n}\n};\nint main() {\nDSU d[2];\nd[1].busca(2);\nd[0].busca(1);\n}"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                r = dibuja({"t": trazar(lenguaje, codigo)})["t"]
                self.assertEqual([x for x in r["llamadas"] if "→" in x], ["d[1].busca(x=2) → 0", "d[0].busca(x=1) → 0"])

    def test_un_iterador_dentro_de_la_pila(self):
        """pila.append((w, iter(g[w]))): del iterador se dice qué viene ahora, y en el grafo se ve quién espera y quién ha acabado."""
        python = "g = [[], [2, 3], [1, 3], [1, 2]]\nmarca = [False] * 4\nmarca[1] = True\npila = [(1, iter(g[1]))]\nwhile pila:\n    u, it = pila[-1]\n    for w in it:\n        if not marca[w]:\n            marca[w] = True\n            pila.append((w, iter(g[w])))\n            break\n    else:\n        pila.pop()\n"
        cpp = H + "int main() {\nvector<vector<int>> g{{}, {2, 3}, {1, 3}, {1, 2}};\nvector<bool> marca(4);\nmarca[1] = true;\nstack<pair<int, vector<int>::iterator>> pila;\npila.push({1, g[1].begin()});\nwhile (!pila.empty()) {\nauto& [u, it] = pila.top();\nif (it == g[u].end()) {\npila.pop();\ncontinue;\n}\nint w = *it++;\nif (!marca[w]) {\nmarca[w] = true;\npila.push({w, g[w].begin()});\n}\n}\n}"
        for lenguaje, codigo, acaba in (("python", python, "→ fin"), ("cpp", cpp, "→ end()")):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                t = trazar(lenguaje, codigo)
                hay = [p["cambia"]["pila"] for p in t["pasos"] if p.get("cambia", {}).get("pila")]
                self.assertEqual([hay[0], hay[1], hay[2], hay[-1]], [[[1, "→ 2"]], [[1, "→ 3"]], [[1, "→ 3"], [2, "→ 1"]], [[1, acaba]]])
                r = dibuja({"t": {**t, "marcas": True}})["t"]
                self.assertEqual((r["mal"], r["vistas"]["pila"], r["vistas"]["g"]), ([], "pila", "grafo"))
                hl = [m["g"] for m in r["marcas"] if "g" in m]
                self.assertIn(["1", "2", "3"], [sorted(map(str, m.get("frontier", []))) for m in hl], "los tres en la pila")
                self.assertEqual((hl[-1].get("frontier"), sorted(map(str, hl[-1]["visited"]))), (None, ["1", "2", "3"]))

    def test_otro_nombre_para_lo_mismo(self):
        """auto& f = x > 0 ? suben : bajan;  y en Python  f = suben if x > 0 else bajan: la f no es otra lista. Con «antes = ahora», y luego una nueva, sí."""
        python = "suben, bajan = [1, 1], [1, 1]\nfor x in 1, -1, 1:\n    f = suben if x > 0 else bajan\n    f[1] += x\n"
        cpp = H + "int main() {\nvector<int> suben = {1, 1}, bajan = {1, 1};\nfor (int x : {1, -1, 1}) {\nauto& f = x > 0 ? suben : bajan;\nf[1] += x;\n}\n}"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                t = trazar(lenguaje, codigo)
                self.assertEqual([p["son"] for p in t["pasos"] if "son" in p], [{"f": "suben"}, {"f": "bajan"}, {"f": "suben"}])
                r = dibuja({"t": {**t, "marcas": True}})["t"]
                hay = [tuple(n for n in ("suben", "bajan", "f") if m.get(n, {}).get("updated")) for m in r["marcas"]][2:]
                self.assertEqual([x for i, x in enumerate(hay) if x and x != hay[i - 1]], [("suben",), ("bajan",), ("suben",)])
        t = trazar("python", "antes = [1, 1]\nfor i in range(2):\n    ahora = [0, 0]\n    ahora[1] = antes[0] + antes[1]\n    antes = ahora\nprint(antes)\n")
        self.assertEqual(([p["son"] for p in t["pasos"] if "son" in p], [n for n, d in t["variables"].items() if d.get("tipo") == "list"]), ([], ["antes", "ahora"]))

    def test_deja_de_ser_la_que_recibio(self):
        """def f(a): a = sorted(a): desde ahí, a es una lista suya, y lo que se mira en ella no es de la de fuera. En C++, una a de un bloque de dentro."""
        python = "def f(a):\n    a[0] += 1\n    a = sorted(a)\n    for i in range(2):\n        a[i] += 1\nv = [3, 1, 2]\nf(v)\n"
        cpp = H + "void f(vector<int>& a) {\na[0] += 1;\n{\nvector<int> a = {1, 2, 4};\nfor (int i = 0; i < 2; i++)\na[i] += 1;\n}\na[2] += 1;\n}\nint main() {\nvector<int> v = {3, 1, 2};\nf(v);\n}"
        for lenguaje, codigo, son in (("python", python, [{"a": "v"}, {"a": None}]), ("cpp", cpp, [{"a": "v"}, {"a": None}, {"a": "v"}])):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                t = trazar(lenguaje, codigo)
                self.assertEqual([p["son"] for p in t["pasos"] if "son" in p], son)
                hay = [(n, c) for m in dibuja({"t": {**t, "marcas": True}})["t"]["marcas"] for n in ("v", "a") for c in m.get(n, {}).get("updated", [])]
                self.assertEqual(hay, [("v", 0), ("a", 0), ("a", 1)] + [("v", 2)] * (lenguaje == "cpp"))
        t = trazar("python", "def f(a):\n    a = sorted(a)\n    return a[5]\nv = [3, 1, 2, 4, 9, 8]\nf(v[:2]) if len(v) < 3 else None\ndef g(a):\n    a = a[:2]\n    return a[4]\ng(v)\n")
        self.assertIn("«a» tiene 2", t["error"]["mensaje"])

    def test_nombres_cruzados(self):
        """f(b, a), con «f(a, b)»: dentro, la a es la b de fuera."""
        python = "a, b = [1, 1], [5, 5]\ndef f(a, b):\n    for i in range(2):\n        a[i] += b[0]\nf(a, b)\nf(b, a)\n"
        cpp = H + "int a[2] = {1, 1}, b[2] = {5, 5};\nvoid f(int* a, int* b) {\nfor (int i = 0; i < 2; i++)\na[i] += b[0];\n}\nint main() {\nf(a, b);\nf(b, a);\n}"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                t = trazar(lenguaje, codigo)
                self.assertEqual([p["son"] for p in t["pasos"] if "son" in p], [{"a": "b", "b": "a"}])
                ms = [m for m in dibuja({"t": {**t, "marcas": True}})["t"]["marcas"] if "updated" in {**m.get("a", {}), **m.get("b", {})}]
                self.assertEqual([(m["a"].get("updated"), m["a"]["current"], m["b"].get("updated"), m["b"]["current"]) for m in ms], [([0], [0], None, [0]), ([1], [1], None, [0]), (None, [0], [0], [0]), (None, [0], [1], [1])])

    def test_la_que_recibio_la_funcion_de_fuera(self):
        """void f(vector<int>& a) { auto g = [&](int i) { a[i]++; }; … }: en g, a sigue siendo la que ha recibido f."""
        python = "def f(a):\n    def g(i):\n        a[i] += 1\n    g(1)\nv = [3, 1, 2]\nf(v)\n"
        cpp = H + "void f(vector<int>& a) {\nauto g = [&](int i) {\na[i] += 1;\n};\ng(1);\n}\nint main() {\nvector<int> v = {3, 1, 2};\nf(v);\n}"
        de_puntero = cpp.replace("vector<int>& a", "int* a").replace("vector<int> v =", "int v[] =")
        for lenguaje, codigo in (("python", python), ("cpp", cpp), ("cpp", de_puntero)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje, codigo=codigo):
                self.assertEqual(self.marcas(lenguaje, codigo, "a[i] += 1", "v", vez=0), ([1], [], {"1": "i"}))

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_un_operador_con_un_bucle_se_ve_por_dentro(self):
        """El * de dos matrices: en cada una, la casilla que le toca, y se lee «a * b». El < con el que se ordena no se enseña, ni el >> con el que se lee una lista."""
        c = H + "struct M {\nint a[2][2] = {};\nM operator*(const M& o) const {\nM r;\nfor (int i = 0; i < 2; i++)\nfor (int j = 0; j < 2; j++)\nfor (int k = 0; k < 2; k++)\nr.a[i][j] += a[i][k] * o.a[k][j];\nreturn r;\n}\n" \
            "bool operator<(const M& o) const { for (int i = 0; i < 2; i++) if (a[0][i] != o.a[0][i]) return a[0][i] < o.a[0][i]; return false; }\n};\n" \
            "istream& operator>>(istream& e, M& m) { for (auto& f : m.a) for (int& x : f) e >> x; return e; }\nint main() {\nM x, y;\ncin >> x >> y;\nM z = x * y;\ncout << z.a[0][1] << (x < y);\n}"
        t = trazar("cpp", c, "1 2 3 4\n5 6 7 8\n")
        self.assertEqual(t["salida"], "221")
        r = dibuja({"t": {**t, "marcas": True}})["t"]
        self.assertEqual(sorted(set(r["llamadas"])), ["x * y"])
        hay = {tuple(tuple(map(tuple, m.get(n, {}).get("current", []))) for n in ("z.a", "x.a", "y.a")) for m in r["marcas"] if m["linea"] == t["codigo"].index("r.a[i][j] += a[i][k] * o.a[k][j];") + 1}
        hay |= {tuple(tuple(map(tuple, m.get(n, {}).get("current", []))) for n in ("r.a", "x.a", "y.a")) for m in r["marcas"] if m["linea"] == t["codigo"].index("r.a[i][j] += a[i][k] * o.a[k][j];") + 1}
        self.assertIn((((1, 0),), ((1, 1),), ((1, 0),)), hay)      # i = 1, j = 0, k = 1

    def test_mapa(self):
        self.en_los_dos("a = [3, 5, 4]\nv = {}\nr = -1\nfor x in a:\n    if 9 - x in v:\n        r = v[9 - x]\n    v[x] = 1\n",
                        "vector<int> a = {3, 5, 4}; map<int, int> v; int r = -1;\nfor (int x : a) {\nif (v.count(9 - x))\nr = v[9 - x];\nv[x] = 1;\n}",
                        ("r = v[9", "r = v[9"), "v", ["5"], [], {"5": "9-x"})

    def test_un_numero_no_es_un_nombre(self):
        self.en_los_dos("a = [1, 2]\na[0] = 7\n", "vector<int> a = {1, 2};\na[0] = 7;", ("a[0] =", "a[0] ="), "a", [0], [], {})

    def test_desde_el_final(self):
        self.assertEqual(self.marcas("python", "a = [1, 2, 3]\na[-1] = 7\n", "a[-1]", "a"), ([2], [], {}))

    def test_el_desplazamiento_no_senala(self):
        """En m ^ (1 << b), b es un bit: no marca la casilla b."""
        self.en_los_dos("d = [1] * 8\nfor b in range(3):\n    for m in range(8):\n        if m >> b & 1:\n            d[m] += d[m ^ (1 << b)]\n",
                        "vector<int> d(8, 1);\nfor (int b = 0; b < 3; b++)\nfor (int m = 0; m < 8; m++)\nif (m >> b & 1)\nd[m] += d[m ^ (1 << b)];",
                        ("d[m] +=", "d[m] +="), "d", [3, 7], [], {"7": "m", "3": ("m^1<<b", "m^(1<<b)")})

    def test_pila_en_un_array(self):
        """p[n++] = i toca la casilla que valía n antes de correr; n queda señalando la siguiente."""
        if not falta():
            c = H + "int main() {\nint p[5], n = 0;\nfor (int i = 0; i < 3; i++)\np[n++] = i;\nint x = p[--n];\n}\n"
            self.assertEqual(self.marcas("cpp", c, "p[n++]", "p"), ([2, 3], [], {"2": "n++", "3": "n"}))
            self.assertEqual(self.marcas("cpp", c, "p[--n]", "p"), ([2], [], {"2": "n,--n"}))

    def test_recursion(self):
        """Al volver de una llamada, las cuentas se hacen con las variables de esta función, no con las de la otra."""
        self.en_los_dos("m = [0] * 5\ndef f(n):\n    if n < 2:\n        return n\n    m[n] = f(n - 1) + f(n - 2)\n    return m[n]\nf(4)\n",
                        "vector<int> m(5);\nfunction<int(int)> f = [&](int n) -> int {\nif (n < 2) return n;\nm[n] = f(n - 1) + f(n - 2);\nreturn m[n];\n};\nf(4);",
                        ("m[n] =", "m[n] ="), "m", [4], [], {"4": "n"})

    def test_por_que_elemento_va(self):
        """for x in a: el nombre va en el elemento, aunque haya otros iguales y aunque el bucle se repita."""
        self.en_los_dos("a = [5, 5, 7]\ns = 0\nfor k in range(2):\n    for x in a:\n        if x == 7:\n            break\n        s += x\n",
                        "vector<int> a = {5, 5, 7}; int s = 0;\nfor (int k = 0; k < 2; k++)\nfor (int x : a) {\nif (x == 7) break;\ns += x;\n}",
                        ("s += x", "s += x;"), "a", [1], [], {"1": "x"})

    def test_trozos_y_del_reves(self):
        """for x in a[1:], reversed(a)…: el elemento por el que va no es el de la vuelta."""
        for bucle, vez, donde in (("a[1:]", 0, 1), ("a[1:]", -1, 4), ("reversed(a)", 0, 4), ("a[::-1]", 1, 3), ("reversed(a[:k])", 0, 2), ("a[k:]", 0, 3), ("a[::2]", 1, 2), ("a[-2:]", 0, 3), ("a[:-1]", -1, 3)):
            with self.subTest(bucle, vez=vez):
                self.assertEqual(self.marcas("python", f"a = [6, 6, 6, 6, 6]\ns, k = 0, 3\nfor x in {bucle}:\n    s += x\n", "s +=", "a", vez=vez), ([donde], [], {str(donde): "x"}))
        self.assertEqual(self.marcas("python", "a = [4, 4, 4]\ns = 0\nfor x, y in zip(a, a[1:]):\n    s += x * y\n", "s +=", "a", vez=0), ([0, 1], [], {"0": "x", "1": "y"}))

    @unittest.skipIf(falta(), "no hay compilador de C++")
    def test_lo_de_arriba_de_una_pila(self):
        """a[pila.back()], d[q.front()], g[pq.top().second]: el índice sale de otra estructura."""
        c = H + "int main() {\nvector<int> a = {7, 5, 9}, pila = {0, 2};\nqueue<int> q;\nq.push(1);\nq.push(2);\npriority_queue<pair<int, int>> pq;\npq.push({3, 0});\npq.push({8, 1});\nstack<int> s;\ns.push(1);\ns.push(0);\n%s\n}\n"
        for i, k in (("pila.back()", 2), ("q.front()", 1), ("pq.top().second", 1), ("s.top()", 0)):
            with self.subTest(i):
                self.assertEqual(self.marcas("cpp", c % f"a[{i}] = 1;", f"a[{i}]", "a"), ([k], [], {str(k): i}))

    @unittest.skipIf(falta(), "no hay compilador de C++")
    def test_iteradores(self):
        c = H + "int main() {\nvector<int> v = {2, 5, 9};\nauto it = lower_bound(v.begin(), v.end(), 6);\nmap<string, int> m = {{\"a\", 1}, {\"b\", 2}};\nauto q = m.find(\"b\");\nint x = *it + q->second;\n}\n"
        self.assertEqual(self.marcas("cpp", c, "int x", "v"), ([2], [], {"2": "it"}))
        self.assertEqual(self.marcas("cpp", c, "int x", "m"), (["b"], [], {"b": "q"}))

    def test_varias_listas_a_la_vez(self):
        for n, rotulo in (("a", "x"), ("b", "y")):
            self.assertEqual(self.marcas("python", "a = [4, 4]\nb = [1, 2]\ns = 0\nfor i, (x, y) in enumerate(zip(a, b)):\n    s += x * y\n", "s +=", n), ([1], [], {"1": rotulo}))

    def test_tabla_en_una_lista(self):
        """s[i*m + j] es la casilla (i, j), y con la j más allá de la última columna no señala la fila de abajo."""
        self.en_los_dos("m = 3\ng = [0] * 6\nfor i in range(2):\n    for j in range(3):\n        g[i * m + j] = g[(i - 1) * m + j] + j if i else j\n",
                        "int m = 3; vector<int> g(2 * m);\nfor (int i = 0; i < 2; i++)\nfor (int j = 0; j < 3; j++)\ng[i * m + j] = i ? g[(i - 1) * m + j] + j : j;",
                        ("g[i * m + j] =", "g[i * m + j] ="), "g", [[1, 2]], [[0, 2]], {"f1": "i", "c2": "j", "f0": "i-1"})
        fuera = "m, v = 3, [0] * 9\nfor i in range(3):\n    for j in range(4):\n        k = i + j\n        if j < m:\n            v[i * m + j] = 1\nprint(v)\n"
        self.assertEqual(self.marcas("python", fuera, "k = i", "v", vez=2), ([[0, 2]], [], {"f0": "i", "c2": "j"}))
        self.assertEqual(self.marcas("python", fuera, "k = i", "v", vez=3), ([], [], {}))
        self.assertEqual(self.marcas("python", "n, m = 2, 3\nv = [False] * (n * m)\nfor s in range(n * m):\n    i, j = divmod(s, m)\n    if j == 1:\n        v[i * m + j] = v[s] = True\n", "v[i * m", "v")[0], [[1, 1]])

    def test_tabla_en_un_mapa(self):
        """memo[(i, j)] es una tabla. Desde el principio se sabe de qué a qué va, y lo que falta por calcular está en blanco."""
        t = {**trazar("python", "memo = {}\ndef f(i, j):\n    if i == 1 or j == 1:\n        return 1\n    if (i, j) not in memo:\n        memo[i, j] = f(i - 1, j) + f(i, j - 1)\n    return memo[i, j]\nprint(f(4, 3))\n"), "marcas": True}
        r = dibuja({"t": t})["t"]
        self.assertEqual((r["mal"], r["vistas"]["memo"], r["rotulos"]["memo"], r["textos"]["memo"]), ([], "rejilla", ["2", "3", "4"], ["2", "3", "3", "6", "4", "10"]))
        self.assertEqual(self.marcas("python", "\n".join(t["codigo"]), "memo[i, j] =", "memo", vez=0), ([[0, 0]], [], {"f0": "i", "c0": "j"}))
        if not falta():
            self.assertEqual(self.marcas("cpp", H + "map<pair<int,int>, int> m;\nint f(int i, int j) {\nif (!i || !j) return 1;\nif (m.count({i, j})) return m[{i, j}];\nreturn m[make_pair(i, j)] = f(i - 1, j) + f(i, j - 1);\n}\nint main() { cout << f(2, 2); }", "make_pair", "m"),
                             ([[1, 1]], [], {"f1": "i", "c1": "j"}))

    def test_una_casilla_con_nombre_como_clave(self):
        """map<Casilla, int>, dict[Casilla, int]: la misma tabla que con parejas, tanto si es un struct como un NamedTuple o un dataclass."""
        busca = "s = 2\nd = {C(0, 0): 0}\ncola = [C(0, 0)]\nwhile cola:\n    x = cola.pop(0)\n    for f, c in (x.f + 1, x.c), (x.f, x.c + 1):\n        if f <= s and c <= s and C(f, c) not in d:\n            d[C(f, c)] = d[x] + 1\n            cola.append(C(f, c))\n"
        trazas = {"NamedTuple": trazar("python", "from typing import NamedTuple\nclass C(NamedTuple):\n    f: int\n    c: int\n" + busca), "dataclass": trazar("python", "from dataclasses import dataclass\n@dataclass(frozen=True)\nclass C:\n    f: int\n    c: int\n" + busca)}
        if not falta():
            trazas["struct"] = trazar("cpp", H + "struct C { int f, c; bool operator<(const C& o) const { return tie(f, c) < tie(o.f, o.c); } };\nint main() {\nint s = 2;\nmap<C, int> d;\nqueue<C> cola;\ncola.push({0, 0});\nd[{0, 0}] = 0;\nwhile (!cola.empty()) {\nC x = cola.front(); cola.pop();\n"
                                              "for (C y : {C{x.f + 1, x.c}, C{x.f, x.c + 1}}) if (y.f <= s && y.c <= s && !d.count(y)) {\nd[y] = d[x] + 1;\ncola.push(y);\n}\n}\n}")
        for k, r in dibuja({k: {**t, "marcas": True} for k, t in trazas.items()}).items():
            with self.subTest(k):
                self.assertEqual((trazas[k]["error"], r["mal"], r["vistas"]["d"], sorted(r["textos"]["d"])), (None, [], "rejilla", ["0", "1", "1", "2", "2", "2", "3", "3", "4"]))
                self.assertIn([[1, 2]], [m["d"].get("current") for m in r["marcas"] if "d" in m])

    def test_constantes(self):
        """t[i + N]: la N no está en los pasos, pero se sabe cuánto vale."""
        if falta():
            return
        codigo = H + "#define M 3\nconst int N = 4;\nenum { K = 1 };\nint t[2 * N];\nint main() {\nfor (int i = 0; i < N; i++) t[i + N] = i;\nint p = 2;\nt[p + M] = t[K] + t[N - 1];\n}"
        self.assertEqual(self.marcas("cpp", codigo, "t[i + N]", "t"), ([7], [], {"7": "i+N"}))
        self.assertEqual(self.marcas("cpp", codigo, "t[p + M]", "t"), ([1, 3, 5], [], {"5": "p+M", "1": "K", "3": "N-1"}))

    def test_claves_de_dos_partes(self):
        """Si no hacen una tabla, m[(x, y)] se señala como cualquier otra clave."""
        self.assertEqual(self.marcas("python", "m = {}\nx = 2\nm['ana', x] = 1\nm[x, 900 * x] = 3\nm[(x, 900 * x)] += m['ana', x]\n", "m[(x", "m"), (["('ana', 2)", "(2, 1800)"], [], {"(2, 1800)": "(x,900*x)", "('ana', 2)": "('ana',x)"}))

    def test_lo_que_recuerda_una_funcion(self):
        """f(i, j), con @cache: mientras se calcula se señala su casilla, y las que mira al acabar."""
        c = "from functools import cache\n@cache\ndef f(i, j):\n    if i == 0 or j == 0:\n        return 1\n    return f(i - 1, j) + f(i, j - 1)\nprint(f(2, 2))\n"
        self.assertEqual(self.marcas("python", c, "def f", "f()", vez=0), ([[2, 2]], [], {"f2": "i", "c2": "j"}))
        self.assertEqual(self.marcas("python", c, "return f(", "f()"), ([[2, 2]], [[1, 2], [2, 1]], {"f2": "i", "c2": "j", "f1": "i-1", "c1": "j-1"}))

    def trozos(self, lenguaje, codigo, linea, nombre):
        """Qué casillas de `nombre` no están apagadas cada vez que acaba de correr esa línea, sin repetir."""
        t = {**trazar(lenguaje, codigo), "trozos": True}
        self.assertIsNone(t["error"])
        r = dibuja({"t": t})["t"]
        self.assertEqual(r["mal"], [])
        hay = [m.get(nombre) for m in r["trozos"] if m["aqui"] == linea]
        return [x for i, x in enumerate(hay) if not i or x != hay[i - 1]]

    def test_que_trozo_queda_por_mirar(self):
        """En una búsqueda binaria se apaga lo descartado; al partir en dos, lo que no es de esta llamada."""
        busca = "a = [1, 3, 5, 8, 9, 12, 20]\nlo, hi = 0, len(a)\nwhile lo < hi:\n    m = (lo + hi) // 2\n    if a[m] < 9:\n        lo = m + 1\n    else:\n        hi = m\nprint(lo)\n"
        self.assertEqual(self.trozos("python", busca, 4, "a"), [[0, 1, 2, 3, 4, 5, 6], [4, 5, 6], [4]])
        self.assertEqual(self.marcas("python", busca, "m = (lo", "a", vez=1), ([5], [], {"4": "lo", "5": "m"}))
        mezcla = "def f(v, l, r):\n    if l >= r:\n        return\n    m = (l + r) // 2\n    f(v, l, m)\n    f(v, m + 1, r)\n    v[l:r + 1] = sorted(v[l:r + 1])\n    v[l] += 0\na = [3, 1, 2]\nf(a, 0, 2)\n"
        self.assertEqual(self.trozos("python", mezcla, 4, "a"), [[0, 1, 2], [0, 1]])
        if not falta():                                   # y mientras cambia dos de sitio, el trozo es el de quien la llama
            c = H + "int v[] = {3, 4, 2, 1};\nvoid cambia(int& x, int& y) {\nint t = x;\nx = y;\ny = t;\n}\nvoid qs(int l, int r) {\nif (l >= r) return;\nint i = l;\nfor (int j = l; j < r; j++) if (v[j] < v[r]) cambia(v[i++], v[j]);\ncambia(v[i], v[r]);\nqs(l, i - 1);\nqs(i + 1, r);\n}\nint main() { qs(0, 3); }"
            self.assertEqual(self.trozos("cpp", c, 6, "v"), [[0, 1, 2, 3], [1, 2, 3]])

    def recorre(self, lenguaje, codigo, nombre, entrada=""):
        """Lo que se ve de `nombre` en cada paso, sin repetir: (lo que está a medias, lo que ya se ha visitado)."""
        t = {**trazar(lenguaje, codigo, entrada), "marcas": True}
        self.assertIsNone(t["error"])
        r = dibuja({"t": t})["t"]
        self.assertEqual(r["mal"], [])
        hay = [(m[nombre].get("frontier", []), m[nombre].get("visited", [])) for m in r["marcas"] if nombre in m]
        return [x for i, x in enumerate(hay) if not i or x != hay[i - 1]]

    def test_que_llamadas_estan_a_medias(self):
        """En un DFS sin lista de vistos: 1 → 2, y al acabar 2, 1 → 3 → 4. Lo dice la recursión, y en el dibujo se ve."""
        python = "g = [[], [2, 3], [1], [1, 4], [3]]\ndef dfs(u, p):\n    for v in g[u]:\n        if v != p:\n            dfs(v, u)\ndfs(1, 0)\n"
        cpp = H + "vector<int> g[] = {{}, {2, 3}, {1}, {1, 4}, {3}};\nvoid dfs(int u, int p) {\nfor (int v : g[u]) if (v != p) dfs(v, u);\n}\nint main() { dfs(1, 0); }"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                hay = self.recorre(lenguaje, codigo, "g")
                self.assertEqual(hay[1 if hay[0] == ([], []) else 0:], [(["1"], []), (["2", "1"], []), (["1"], ["2"]), (["3", "1"], ["2"]), (["4", "3", "1"], ["2"]), (["3", "1"], ["2", "4"]), (["1"], ["2", "3", "4"]), ([], ["1", "2", "3", "4"])])

    def test_otro_grafo_no_tiene_nada_visitado(self):
        """Con dos casos seguidos, al leer el segundo árbol no se arrastra lo que se recorrió en el primero."""
        c = "def dfs(u, p):\n    for v in g[u]:\n        if v != p:\n            dfs(v, u)\nfor a, b in ((0, 1), (2, 1)):\n    g = [[] for _ in range(3)]\n    g[a].append(b)\n    g[b].append(a)\n    dfs(1, -1)\n"
        self.assertEqual(self.recorre("python", c, "g"), [([], []), (["1"], []), (["0", "1"], []), (["1"], ["0"]), ([], ["1", "0"]), ([], []), (["1"], []), (["2", "1"], []), (["1"], ["2"]), ([], ["1", "2"])])

    def test_a_medias_con_lista_de_vistos(self):
        """Con una lista que lo apunta, lo visitado sale de ella, y no se olvida al empezar otra componente."""
        c = "g = [[1], [0], []]\nvis = [False] * 3\ndef dfs(u):\n    vis[u] = True\n    for v in g[u]:\n        if not vis[v]:\n            dfs(v)\nfor i in range(3):\n    if not vis[i]:\n        dfs(i)\n"
        hay = self.recorre("python", c, "g")
        self.assertIn((["1", "0"], ["0", "1"]), hay)
        self.assertEqual(hay[-3:], [(["2"], ["0", "1"]), (["2"], ["0", "1", "2"]), ([], ["0", "1", "2"])])

    LEE = "g = [[], [2, 3], [1], [1, 4], [3]]\n"

    def test_lo_que_ha_salido_de_la_cola_esta_visto(self):
        """Recorrer un árbol sin recursión y sin lista de vistos. Aunque la cola se quede vacía un momento, al sacar el único que había, no se olvida lo anterior."""
        cola = self.LEE + "q = [(1, 0)]\nwhile q:\n    u, p = q.pop()\n    for v in g[u]:\n        if v != p:\n            q.append((v, u))\n"
        orden = self.LEE + "padre = [0] * 5\norden = [1]\nfor u in orden:\n    for v in g[u]:\n        if v != padre[u]:\n            padre[v] = u\n            orden.append(v)\nx = 1\n"
        self.assertEqual(self.recorre("python", cola, "g"), [([], []), (["1"], []), ([], ["1"]), (["2"], ["1"]), (["2", "3"], ["1"]), (["2"], ["3", "1"]), (["2", "4"], ["3", "1"]), (["2"], ["4", "3", "1"]), ([], ["2", "4", "3", "1"])])
        hay = [(a, sorted(b)) for a, b in self.recorre("python", orden, "g")]
        self.assertIn((["2", "3"], ["1"]), hay)
        self.assertEqual(hay[-1], ([], ["1", "2", "3", "4"]))

    def test_dos_busquedas_sobre_el_mismo_grafo(self):
        """La segunda empieza sin nada visitado, esté seguida en main o en una función que recibe la lista. Y si va una desde cada lado, se ve lo de las dos."""
        bfs = "d[s] = 0\nq = [s]\nwhile q:\n    u = q.pop(0)\n    for v in g[u]:\n        if d[v] < 0:\n            d[v] = d[u] + 1\n            q.append(v)\n"
        seguidas = self.LEE + "a, b = [-1] * 5, [-1] * 5\n" + bfs.replace("d[", "a[").replace("s", "1") + bfs.replace("d[", "b[").replace("s", "4") + "x = 1\n"
        funcion = self.LEE + "def bfs(s, d):\n" + "".join("    " + x + "\n" for x in bfs.splitlines()) + "a, b = [-1] * 5, [-1] * 5\nbfs(1, a)\nbfs(4, b)\nx = 1\n"
        for codigo in (seguidas, funcion):
            hay = [(a, sorted(b)) for a, b in self.recorre("python", codigo, "g")]
            self.assertEqual([sorted(set(b) - set(a)) for a, b in hay if len(set(a) | set(b)) > 3][-1], ["1", "2", "3", "4"])
            self.assertIn((["4"], ["4"]), hay, "la segunda empieza de cero")
        lados = self.LEE + "ida, vuelta = {2: 0}, {4: 0}\ndef avanza(q, suyo, otro):\n    u = q.pop(0)\n    for v in g[u]:\n        if v in otro:\n            return True\n        if v not in suyo:\n            suyo[v] = suyo[u] + 1\n            q.append(v)\n    return False\nq1, q2 = [2], [4]\nwhile not avanza(q1, ida, vuelta) and not avanza(q2, vuelta, ida):\n    pass\n"
        self.assertEqual(sorted(self.recorre("python", lados, "g")[-1][1]), ["1", "2", "3", "4"])

    def test_el_que_vuelve_a_entrar_espera_otra_vez(self):
        """La pila de ida y vuelta: a cada uno se le vuelve a meter para cuando acaben sus hijos, y hasta entonces está a medias."""
        c = self.LEE + "t = [1] * 5\npila = [(1, 0, 0)]\nwhile pila:\n    u, p, ya = pila.pop()\n    if ya:\n        t[p] += t[u]\n        continue\n    pila.append((u, p, 1))\n    for v in g[u]:\n        if v != p:\n            pila.append((v, u, 0))\n"
        hay = [(sorted(a), sorted(b)) for a, b in self.recorre("python", c, "g")]
        self.assertIn((["1", "2", "3", "4"], []), hay)
        self.assertIn((["1", "2", "3"], ["4"]), hay)
        self.assertIn((["1", "2"], ["3", "4"]), hay)

    def test_vertices_y_aristas_que_se_quitan(self):
        """El centroide que ya se ha quitado no está visitado: no cuenta. Y en un circuito de Euler se sigue viendo por dónde se ha pasado."""
        c = "g = [[1], [0, 2], [1]]\nfuera = [False] * 3\ndef mide(u, p):\n    t = 1\n    for v in g[u]:\n        if v != p and not fuera[v]:\n            t += mide(v, u)\n    return t\na = mide(0, -1)\nfuera[1] = True\nb = mide(2, -1)\n"
        r = dibuja({"t": {**trazar("python", c), "marcas": True}})["t"]
        hl = [m["g"] for m in r["marcas"] if m["aqui"] == 5][-1]
        self.assertEqual((r["mal"], hl["fuera"], hl["frontier"], hl.get("visited", [])), ([], ["1"], ["2"], []))
        c = "g = [[1], [2], [0]]\npila, camino = [0], []\nwhile pila:\n    u = pila[-1]\n    if g[u]:\n        pila.append(g[u].pop())\n    else:\n        camino.append(pila.pop())\n"
        r = dibuja({"t": trazar("python", c)})["t"]
        self.assertEqual((r["mal"], sorted(r["redes"]["g"])), ([], ["0>1 …", "1>2 …", "2>0 …"]))

    def test_a_medias_en_una_tabla(self):
        """La mochila de arriba abajo: de qué casillas se está esperando el resultado."""
        c = "h = [2, 3]\ndp = [[-1] * 4 for _ in range(2)]\ndef f(i, w):\n    if i == 2:\n        return 0\n    if dp[i][w] < 0:\n        dp[i][w] = max(f(i + 1, w), f(i + 1, w - h[i]) + 1 if w >= h[i] else 0)\n    return dp[i][w]\nf(0, 3)\n"
        self.assertEqual([a for a, _ in self.recorre("python", c, "dp")], [[], [[0, 3]], [[1, 3], [0, 3]], [[0, 3]], [[1, 1], [0, 3]], [[0, 3]], []])

    def test_a_medias_en_un_arbol_de_segmentos(self):
        """Por qué nodos pasa una consulta, y cuáles ha acabado de mirar. Al terminar no queda nada marcado."""
        c = "t = [0, 10, 3, 7, 1, 2, 3, 4]\ndef suma(v, l, r, a, b):\n    if b < l or r < a:\n        return 0\n    if a <= l and r <= b:\n        return t[v]\n    m = (l + r) // 2\n    return suma(2 * v, l, m, a, b) + suma(2 * v + 1, m + 1, r, a, b)\nx = suma(1, 0, 3, 0, 1)\nt[1] += x\n"
        hay = self.recorre("python", c, "t")
        self.assertEqual(hay, [([], []), ([1], []), ([2, 1], []), ([1], [2]), ([3, 1], [2]), ([1], [2, 3]), ([], [1, 2, 3]), ([], [])])

    def test_a_medias_en_un_arbol_con_punteros(self):
        """recorre(nodo.izq), o recorre(izq[u]) si el árbol está en unas listas: los nodos cuya llamada no ha acabado se ven de un color, y los ya recorridos de otro."""
        c = "class N:\n    def __init__(self, v, i=None, d=None):\n        self.v, self.izq, self.der = v, i, d\nraiz = N(1, N(2), N(3))\ndef recorre(n):\n    if n:\n        recorre(n.izq)\n        recorre(n.der)\nrecorre(raiz)\n"
        listas = "izq, der = [0, 2, 0, 0], [0, 3, 0, 0]\ndef recorre(u):\n    if u:\n        recorre(izq[u])\n        recorre(der[u])\nrecorre(1)\n"
        medias, hecho = "#7a4400", "#1f6f5c"
        for como, codigo in (("con punteros", c), ("en unas listas", listas)):
            with self.subTest(como):
                r = dibuja({"t": {**trazar("python", codigo), "colores": True}})["t"]
                self.assertEqual(r["mal"], [])
                hay = [{n: {medias: "a medias", hecho: "hecho"}[x] for n, x in p.items() if x in (medias, hecho)} for p in r["colores"]["__nodos"]]
                self.assertEqual([x for i, x in enumerate(hay) if x and x != hay[i - 1]], [{"1": "a medias"}, {"1": "a medias", "2": "a medias"}, {"1": "a medias", "2": "hecho"}, {"1": "a medias", "2": "hecho", "3": "a medias"},
                                                                                           {"1": "a medias", "2": "hecho", "3": "hecho"}, {"1": "hecho", "2": "hecho", "3": "hecho"}])

    def test_por_donde_va_quien_llama(self):
        """Mientras corre una función que no toca la lista, se sigue viendo por qué elemento va el bucle que la ha llamado."""
        c = "p = [0, 1, 2]\ne = [(0, 1), (1, 2)]\ndef busca(x):\n    while p[x] != x:\n        x = p[x]\n    return x\nfor a, b in e:\n    p[busca(a)] = busca(b)\n"
        r = dibuja({"t": {**trazar("python", c), "marcas": True}})["t"]
        dentro = [m["e"] for m in r["marcas"] if m["linea"] in (4, 6)]
        self.assertTrue(dentro and all(m.get("current") and "de" in m for m in dentro), dentro)

    def test_que_elige_cada_llamada(self):
        """sigue() y sigue() no dicen nada: en el árbol de llamadas se pone la x que ha elegido cada una. Si solo se repiten a veces, en la flecha."""
        c = "n = 2\nusado = [False] * 3\ndef sigue(k):\n    if k == n:\n        return\n    for x in range(1, 3):\n        if not usado[x]:\n            usado[x] = True\n            sigue(k + 1)\n            usado[x] = False\nsigue(0)\n"
        r = dibuja({"sin": trazar("python", c.replace("(k + 1)", "()").replace("(k)", "()").replace("(0)", "()").replace("k == n", "all(usado[1:])")), "con": trazar("python", c),
                    "distintas": trazar("python", "def f(i):\n    for j in range(i):\n        f(j)\nf(3)\n")})
        self.assertEqual(r["sin"]["rotulos"]["__llamadas"], ["sigue", "1", "2", "2", "1"])
        self.assertEqual((r["con"]["rotulos"]["__llamadas"], r["con"]["redes"]["__llamadas"]), (["0", "1", "2", "1", "2"], ["0>1 1", "1>2 2", "0>3 2", "3>4 1"]))
        self.assertEqual(r["distintas"]["redes"]["__llamadas"][:3], ["0>1", "0>2", "2>3"])                      # con lo que reciben ya se distinguen

    def test_hacia_donde_se_gira(self):
        """El producto vectorial, dibujado y dicho: con los puntos en una lista, en structs sueltos o en x1, y1, x2…"""
        f = "def cruz(a, b, c):\n    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])\n"
        v = "def cruz(u, v):\n    return u[0] * v[1] - u[1] * v[0]\n"
        r = dibuja({"lista": trazar("python", f + "p = [(0, 0), (4, 0), (2, 3), (2, -1), (8, 0)]\nfor q in p[2:]:\n    r = cruz(p[0], p[1], q)\n"),
                    "sueltas": trazar("python", "x1, y1, x2, y2 = 0, 0, 4, 0\nfor x3, y3 in ((2, 3), (2, -1)):\n    r = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)\n")})
        self.assertEqual([r[k]["mal"] for k in r], [[], []])
        self.assertEqual(r["lista"]["giros"], ["c queda a la izquierda de a→b", "c queda a la derecha de a→b", "a, b, c: en línea"])
        self.assertEqual(r["sueltas"]["giros"], ["(x3,y3) queda a la izquierda de (x1,y1)→(x2,y2)", "(x3,y3) queda a la derecha de (x1,y1)→(x2,y2)"])
        if not falta():                                   # dos en la misma línea: el que toca, el que ha recibido la función
            c = H + "struct P { int x, y; P operator-(P o) const { return {x - o.x, y - o.y}; } };\nint cruz(P a, P b) { return a.x * b.y - a.y * b.x; }\nint main() {\nP a{0, 0}, b{4, 0}, c{1, 2}, d{3, -2};\nint s = cruz(b - a, c - a), t = cruz(b - a, d - a);\n}"
            r = dibuja({"t": trazar("cpp", c)})["t"]
            self.assertEqual((r["mal"], r["giros"]), ([], ["c queda a la izquierda de a→b", "d queda a la derecha de a→b"]))

    def test_claves_de_un_mapa(self):
        self.en_los_dos("m = {'a': 1, 'b': 2}\ns = 0\nfor k, v in m.items():\n    s += v\n", "map<string, int> m = {{\"a\", 1}, {\"b\", 2}}; int s = 0;\nfor (auto [k, v] : m)\ns += v;",
                        ("s += v", "s += v;"), "m", ["b"], [], {"b": "k,v"})


if __name__ == "__main__":
    unittest.main()
