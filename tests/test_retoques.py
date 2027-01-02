"""¿En qué línea está el fallo? Se prueban cambios pequeños, y se dice con cuál pasan todos los casos (retoques/)."""
import random
import re
import sys
import unittest

import contribuir
from cpp import falta
from retoques import busca
from retoques.de_python import cambios
from tests.fallos import FALLOS
from traza import NoCompila, salidas

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
SALAS = [["5 8\n########\n#..#...#\n####.#.#\n#..#...#\n########\n", "3"], ["1 3\n.#.\n", "2"], ["2 2\n##\n##\n", "0"], ["3 3\n...\n.#.\n...\n", "1"]]
# (Python, C++, los casos, la línea en Python, la de C++, qué se lee en el cambio)
LOS_DOS = {
    "le falta mirar la casilla": (
        "n, m = map(int, input().split())\ng = [input() for _ in range(n)]\nvis = [[False] * m for _ in range(n)]\ndef dfs(x, y):\n    vis[x][y] = True\n    for a, b in (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1):\n"
        "        if 0 <= a < n and 0 <= b < m and not vis[a][b] and g[a][b] == '.':\n            dfs(a, b)\nsalas = 0\nfor i in range(n):\n    for j in range(m):\n        if vis[i][j]:\n            continue\n        salas += 1\n        dfs(i, j)\nprint(salas)\n",
        "int n, m;\nvector<string> g;\nvector<vector<bool>> vis;\nvoid dfs(int x, int y) {\n  if (x < 0 || y < 0 || x >= n || y >= m || vis[x][y] || g[x][y] == '#') return;\n  vis[x][y] = true;\n  dfs(x + 1, y); dfs(x - 1, y); dfs(x, y + 1); dfs(x, y - 1);\n}\n"
        "int main() {\n  cin >> n >> m;\n  g.resize(n);\n  vis.assign(n, vector<bool>(m));\n  for (auto& f : g) cin >> f;\n  int salas = 0;\n  for (int i = 0; i < n; i++)\n    for (int j = 0; j < m; j++) {\n      if (vis[i][j]) continue;\n      salas++;\n      dfs(i, j);\n    }\n  cout << salas;\n}\n",
        SALAS, 11, 18, ("if g[i][j]", "if (g[i][j]")),
    "se deja el último": ("n = int(input())\na = list(map(int, input().split()))\nt = 0\nfor i in range(n - 1):\n    t += a[i]\nprint(t)\n",
                          "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  int t = 0;\n  for (int i = 0; i < n - 1; i++)\n    t += a[i];\n  cout << t;\n}\n",
                          [["3\n1 2 3\n", "6"], ["1\n5\n", "5"], ["2\n0 4\n", "4"]], 4, 9, ("range(n)", "i <= n - 1;")),
    "empieza en 0": ("n = int(input())\na = list(map(int, input().split()))\nmejor = 0\nfor x in a:\n    mejor = max(mejor, x)\nprint(mejor)\n",
                     "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  int mejor = 0;\n  for (int x : a)\n    mejor = max(mejor, x);\n  cout << mejor;\n}\n",
                     [["3\n-1 -2 -3\n", "-1"], ["1\n5\n", "5"], ["2\n-7 -4\n", "-4"]], 3, 8, ('-float("inf")', "INT_MIN")),
    "la i por la j": ("n = int(input())\ng = [list(map(int, input().split())) for _ in range(n)]\nt = 0\nfor i in range(n):\n    for j in range(n):\n        if i < j:\n            t += g[i][i]\nprint(t)\n",
                      "int main() {\n  int n;\n  cin >> n;\n  vector<vector<int>> g(n, vector<int>(n));\n  for (auto& f : g) for (int& x : f) cin >> x;\n  int t = 0;\n  for (int i = 0; i < n; i++)\n    for (int j = 0; j < n; j++)\n      if (i < j) t += g[i][i];\n  cout << t;\n}\n",
                      [["2\n1 5\n7 9\n", "5"], ["3\n1 2 3\n4 5 6\n7 8 9\n", "11"]], 7, 11, ("g[i][j]", "g[i][j]")),
}

VARIOS, SUMAS = [["2\n2\n1 2\n1\n5\n", "3\n5"], ["1\n1\n4\n", "4"]], [["3 5\n5 2 3\n", "2"], ["2 1\n1 1\n", "1"], ["4 6\n3 2 1 9\n", "3"]]
PRIMERO = [["4 3\n1 3 3 2\n", "1"], ["2 1\n5 5\n", "-1"], ["1 1\n1\n", "0"]]
LEE_PY, LEE_CPP = "n, k = map(int, input().split())\na = list(map(int, input().split()))\n", "int main() {\n  int n, k;\n  cin >> n >> k;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n"
CAMINOS = [["3 3\n0 1 2\n1 2 3\n0 2 9\n", "5"], ["4 3\n0 2 1\n2 1 1\n1 3 1\n", "3"], ["2 1\n0 1 7\n", "7"], ["4 4\n0 1 5\n1 3 5\n0 2 1\n2 3 2\n", "3"]]      # de la 0 a la última
# Lo que falta: (lenguaje, programa, casos, línea, qué hay que añadir, dónde)
FALTA = {
    "volver a empezar en cada caso": ("cpp", "int main() {\n  int t;\n  cin >> t;\n  int s = 0;\n  while (t--) {\n    int n;\n    cin >> n;\n    for (int i = 0; i < n; i++) { int x; cin >> x; s += x; }\n    cout << s << \"\\n\";\n  }\n}\n", VARIOS, 7, "s = 0;", "vuelta"),
    "vaciar el grafo de antes": ("cpp", "vector<int> g[10];\nint main() {\n  int t;\n  cin >> t;\n  while (t--) {\n    int n, m;\n    cin >> n >> m;\n    while (m--) { int a, b; cin >> a >> b; g[a].push_back(b); }\n    cout << g[1].size() << \"\\n\";\n  }\n}\n",
                                 [["2\n3 2\n1 2\n1 3\n2 1\n1 2\n", "2\n1"]], 7, "for (auto& y : g) y = {};", "vuelta"),
    "lo mismo, en Python": ("python", "t = int(input())\ns = 0\nfor _ in range(t):\n    n = int(input())\n    for x in map(int, input().split()):\n        s += x\n    print(s)\n", VARIOS, 3, "s = 0", "vuelta"),
    "ordenar antes": ("cpp", LEE_CPP + "  int s = 0, c = 0;\n  for (int x : a) {\n    if (s + x > k) break;\n    s += x;\n    c++;\n  }\n  cout << c;\n}\n", SUMAS, 9, "sort(a.begin(), a.end());", "delante"),
    "ordenar antes, en Python": ("python", LEE_PY + "s = c = 0\nfor x in a:\n    if s + x > k:\n        break\n    s += x\n    c += 1\nprint(c)\n", SUMAS, 4, "a.sort()", "delante"),
    "ordenar antes de mirar una casilla": ("python", LEE_PY + "print(a[0] + a[n // 2])\n", [["3 0\n5 1 4\n", "5"], ["4 0\n9 2 7 3\n", "9"], ["1 0\n6\n", "12"], ["5 0\n8 6 1 9 2\n", "7"]], 3, "a.sort()", "delante"),
    "pasar por otro": ("cpp", "int main() {\n  int n, m;\n  cin >> n >> m;\n  vector<vector<long long>> d(n, vector<long long>(n, 1e9));\n  while (m--) {\n    int a, b, c;\n    cin >> a >> b >> c;\n    d[a][b] = d[b][a] = c;\n  }\n"
                       "  for (int k = 0; k < n; k++) {\n    for (int i = 0; i < n; i++) {\n      for (int j = 0; j < n; j++) {\n      }\n    }\n  }\n  cout << d[0][n - 1];\n}\n", CAMINOS, 14, "d[i][j] = min(d[i][j], d[i][k] + d[k][j]);", "vuelta"),
    "pasar por otro, en Python": ("python", "n, m = map(int, input().split())\nd = [[10 ** 9] * n for _ in range(n)]\nfor _ in range(m):\n    a, b, c = map(int, input().split())\n    d[a][b] = d[b][a] = c\n"
                                  "for k in range(n):\n    for i in range(n):\n        for j in range(n):\n            pass\nprint(d[0][n - 1])\n", CAMINOS, 9, "d[i][j] = min(d[i][j], d[i][k] + d[k][j])", "detras"),
    "un método que nadie llama": ("python", "class Fenwick:\n    def __init__(self, n):\n        self.t = [0] * (n + 1)\n\n    def suma(self, i):\n        s = 0\n        while i:\n            s += self.t[i]\n            i -= i & -i\n        return s\n\n"
                                  "    def pon(self, i, x):\n        while i < len(self.t):\n            self.t[i] += x\n            i += i & -i\n\n\nn = int(input())\nft = Fenwick(n)\nfor i in range(1, n + 1):\n    x = int(input())\nprint(ft.suma(n // 2), ft.suma(n))\n",
                                  [["2\n3\n4\n", "3 7"], ["4\n1\n5\n2\n9\n", "6 17"], ["1\n8\n", "0 8"], ["3\n2\n2\n6\n", "2 10"]], 21, "ft.pon(i, x)", "detras"),
    "quedarse con el primero": ("cpp", LEE_CPP + "  int en = -1;\n  for (int i = 0; i < n; i++) {\n    if (a[i] == k) {\n      en = i;\n    }\n  }\n  cout << en;\n}\n", PRIMERO, 11, "break;", "detras"),
    "quedarse con el primero, en Python": ("python", LEE_PY + "en = -1\nfor i in range(n):\n    if a[i] == k:\n        en = i\nprint(en)\n", PRIMERO, 6, "break", "detras"),
}
# Una línea entera que falta, en soluciones que están bien: de cada programa del corpus, cuáles se le quitan, de una en una. Si se puede escribir de dos maneras, va la otra
SIN_UNA = {
    "cses-1667-ejemplo.cpp": [("q.push(1);",), ("if (dist[v] != -1) continue;",), ("dist[v] = dist[u] + 1;",), ("q.push(v);",)],
    "cses-1667-ejemplo.py": [("parent[v] = u",), ("cur = parent[cur]",)],
    "cses-1668-ejemplo.cpp": [("color[u] = c;",)],
    "cses-1668-ejemplo.py": [("color[u] = c",)],
    "cses-1671-ejemplo.cpp": [("pq.pop();",), ("d[v] = d[u] + c;", "d[v] = c + w;"), ("pq.push({d[v], v});",)],
    "cses-1671-ejemplo.py": [("dist[1] = 0",), ("dist[v] = d + w",)],
    "cses-1193-ejemplo.cpp": [("x -= dx[d];",), ("if (nx < 0 || ny < 0 || nx >= n || ny >= m) continue;",), ("if (g[nx][ny] == '#' || dist[nx][ny] != -1) continue;",), ("por[nx][ny] = d;",)],
    "cses-1193-ejemplo.py": [("por[nx][ny] = d",)],
    "cses-1676-ejemplo.cpp": [("if (a == b) return false;",), ("parent[b] = a;",), ("size[a] += size[b];",)],
    "cses-1676-ejemplo.py": [("self.parent[b] = a",)],
    "cses-1630-ejemplo.cpp": [("hora += dura;",)],
    "cses-1095-ejemplo.cpp": [("a = a * a % MOD;",)],
    "contar-palabras-con-un-map-ejemplo.cpp": [("veces[s]++;",)],
    "cses-1643-ejemplo.py": [("actual = max(x, actual + x)",), ("mejor = max(mejor, actual)",)],
    "cses-1068-ejemplo.py": [("pasos.append(n)",)],
    "cses-1645-ejemplo.py": [("pila.append(i)",)],
    "cf-279b-ejemplo.py": [("mejor = max(mejor, der - izq + 1)",)],
    "cses-2428-ejemplo.cpp": [("total += j - i + 1;",)],
    "cses-1696-ejemplo.cpp": [("pareja[b] = a;",)],                       # a es lo que recibe la función, y hay cuatro números que están para todos
    "cses-1622-ejemplo.cpp": [("sort(s.begin(), s.end());",)],
    "cses-1074-ejemplo.cpp": [("sort(p.begin(), p.end());",)],
    "cses-1092-ejemplo.cpp": [("falta -= x;",)],
    "cses-1092-ejemplo.py": [("falta -= x",)],
    "cses-1149-ejemplo.cpp": [("antes[c] = total;",)],                    # entre otras dos: ni al principio ni al final
    "cses-1149-ejemplo.py": [("antes[c] = total",)],
    "cses-2137-ejemplo.py": [("total += c * (c - 1) // 2",)],
    "ordenar-por-mezcla-ejemplo.cpp": [("if (r - l <= 1) return;",)],
    "cses-1646-sumas-de-tramos-con-un-fenwick-ejemplo.cpp": [("ft.add(i, x);",)],
    "cses-1646-ejemplo.cpp": [("pre[i] += pre[i - 1];",)],
    "cses-1646-sumas-acumuladas-ejemplo.py": [("pre.append(pre[-1] + x)",)],
    "cses-3220-ejemplo.py": [("suma -= v[i - k]",)],
    "cses-1648-fenwick-sumas-que-cambian-ejemplo.py": [("a[x] = y",)],
    "cses-1619-ejemplo.py": [("sucesos.append((sale, -1))",)],            # la otra es con 1
    "cses-1664-ejemplo.py": [("salto[k][t] = salto[k - 1][salto[k - 1][t]]",)],
    "cses-1675-arbol-de-expansion-minimo-con--ejemplo.cpp": [("if (dentro[u]) continue;",)],      # después de sacarlo del montón
    "minimo-de-cada-ventana-cola-monotona-ejemplo.py": [("dq.popleft()",)],
    "escribir-todos-los-parentesis-correctos-ejemplo.cpp": [("todos.push_back(s);",)],
    "cf-230b-ejemplo.py": [("primo[m] = False",)],
    "cf-1398c-ejemplo.cpp": [("veces[0] = 1;",)],
    # Estas no dejan ningún cabo suelto: se prueban las últimas
    "cf-545c-ejemplo.cpp": [("caen++;",)],
    "cses-2431-ejemplo.cpp": [("k--;",)],
    "cses-2162-ejemplo.py": [("circulo.append(circulo.popleft())",)],
    "parentesis-equilibrados-ejemplo.cpp": [("st.pop();",)],
    "descomponer-en-factores-primos-ejemplo.py": [("factores.append(d)",)],
}


class Retoques(unittest.TestCase):
    def test_los_fallos_de_siempre(self):
        """En todos se encuentra cómo arreglarlo, y es de los que se enseñan: dejándolo como estaba, o como se dice ahí."""
        junto = lambda x: re.sub(r"\s", "", x)      # noqa: E731
        for nombre, lenguaje, codigo, bien, mal, entradas, espera in FALLOS:
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(nombre, lenguaje=lenguaje):
                bueno = (H if lenguaje == "cpp" else "") + codigo
                casos = [[e, s["salida"]] for e, s in zip(entradas, salidas(lenguaje, bueno, entradas, 5.0))]
                r = busca(lenguaje, bueno.replace(bien, mal), casos, segundos=300)
                self.assertTrue(r["acaba"])
                i = bueno.index(bien)
                asi = espera or (bien.strip("} \n") if not mal.strip("} \n") else bueno[bueno.rfind("\n", 0, i) + 1:bueno.index("\n", i + len(bien) - 1)])
                self.assertTrue(any(junto(asi) in junto(x.get("pon") or x["luego"]) for x in r["sirven"]), (asi, r["sirven"]))

    def test_lo_que_falta(self):
        for n, (lenguaje, codigo, casos, linea, pon, donde) in FALTA.items():
            if lenguaje == "python" or not falta():
                with self.subTest(n):
                    r = busca(lenguaje, (H if lenguaje == "cpp" else "") + codigo, casos, segundos=300)
                    self.assertIn({"linea": linea, "pon": pon, "donde": donde}, r["sirven"])

    def una_linea_entera(self, lenguaje):
        """Se quita, y se sabe cuál era: por los cabos que deja sueltos (retoques/cabos.py)."""
        fichas, casos = {f.archivo: f for f in contribuir.todas()}, contribuir.casos()
        van = [(fichas[archivo], linea, otra) for archivo, lineas in SIN_UNA.items() for linea, *otra in lineas if fichas[archivo].lenguaje == lenguaje]
        for f, linea, otra in van[::3] if lenguaje == "cpp" and sys.platform == "win32" else van:      # en Windows, empezar un programa tarda diez veces más, y aquí son diez mil
            with self.subTest(f.archivo, linea=linea):
                sola = lenguaje == "python" and re.search(rf"(?m):\n\s*{re.escape(linea)}(?:  .*)?\n(?!\s*$)", f.codigo)      # si no quedaba nada más dentro, pass
                mal = re.sub(rf"(?m)^(\s*){re.escape(linea)}[^\n]*\n", r"\1pass\n" if sola else "", f.codigo, count=1)
                self.assertNotEqual(mal, f.codigo)
                r = busca(lenguaje, mal, [[f.entrada, f.salida], *casos[f.archivo][:20]], f.problema, segundos=300)
                self.assertTrue({linea, *otra} & {x.get("pon") for x in r["sirven"]}, r)

    def test_una_linea_entera_de_python(self):
        self.una_linea_entera("python")

    @unittest.skipIf(falta(), falta() or "")
    def test_una_linea_entera_de_cpp(self):
        self.una_linea_entera("cpp")

    def test_pistas(self):
        """Aunque no se encuentre, se dice qué queda suelto. Y en un programa que está bien, nada."""
        entra, sale = ["3\n4 1 5\n", "2\n7 7\n"], ["10", "14"]
        dice = {"python": ("n = int(input())\nsuma = 0\nfor x in map(int, input().split()):\n    cuadrado = x * x\nprint(suma * 3 + 1)\n", [(2, "suma vale siempre 0: ninguna línea le da otro valor"), (4, "cuadrado se calcula, y luego no se usa")]),
                "cpp": (H + "void prepara() { }\nint main() {\n  int n;\n  cin >> n;\n  long long suma = 0;\n  for (int i = 0; i < n; i++) {\n    int x;\n    cin >> x;\n    int cuadrado = x * x;\n  }\n  cout << suma * 3 + 1;\n}\n",
                        [(3, "a prepara no la llama nadie"), (7, "suma vale siempre 0: ninguna línea le da otro valor"), (11, "cuadrado se calcula, y luego no se usa")])}
        for lenguaje, (codigo, pistas) in dice.items():
            if lenguaje == "python" or not falta():
                with self.subTest(lenguaje):
                    r = busca(lenguaje, codigo, list(zip(entra, sale)), segundos=300)
                    self.assertEqual([(x["linea"], x["dice"]) for x in r["pistas"]], pistas)

    def test_nadie_la_llama(self):
        """def criba(): …, y se le olvida llamarla. O a main()."""
        primos = [["10\n", "4"], ["2\n", "1"], ["1\n", "0"], ["30\n", "10"], ["97\n", "25"]]
        for lenguaje, codigo, pon in (("python", "def main():\n    n = int(input())\n    print(sum(all(x % d for d in range(2, x)) for x in range(2, n + 1)))\n", "main()"),
                                      ("cpp", H + "bool no[105];\nvoid criba() {\n  for (int i = 2; i < 100; i++)\n    for (int j = 2 * i; j < 100; j += i) no[j] = true;\n}\nint main() {\n  int n, c = 0;\n  cin >> n;\n  for (int i = 2; i <= n; i++) c += !no[i];\n  cout << c;\n}\n", "criba();")):
            if lenguaje == "python" or not falta():
                with self.subTest(lenguaje):
                    self.assertIn(pon, [x.get("pon") for x in busca(lenguaje, codigo, primos, segundos=300)["sirven"]])

    def test_en_lo_que_se_escribe(self):
        """La posición contando desde 0, y se pedía desde 1. La resta, sin valor absoluto."""
        for lenguaje, codigo, casos, luego in (("python", "n = int(input())\na = list(map(int, input().split()))\nprint(a.index(max(a)))\n", [["3\n1 9 2\n", "2"], ["1\n4\n", "1"]], "print(a.index(max(a)) + 1)"),
                                               ("python", "a, b = map(int, input().split())\nprint(a - b)\n", [["3 5", "2"], ["5 3", "2"]], "print(abs(a - b))"),
                                               ("cpp", H + "int main() {\n  int a, b;\n  cin >> a >> b;\n  cout << a - b;\n}\n", [["3 5", "2"], ["5 3", "2"]], "cout << abs(a - b);")):
            if lenguaje == "python" or not falta():
                with self.subTest(codigo):
                    self.assertEqual([x.get("luego") for x in busca(lenguaje, codigo, casos, segundos=300)["sirven"]], [luego])

    def test_en_los_dos_lenguajes(self):
        for n, (py, cpp, casos, l_py, l_cpp, dice) in LOS_DOS.items():
            for lenguaje, codigo, linea, que in [("python", py, l_py, dice[0])] + [("cpp", H + cpp, l_cpp, dice[1])] * (not falta()):
                with self.subTest(n, lenguaje=lenguaje):
                    r = busca(lenguaje, codigo, casos, segundos=300)
                    self.assertTrue(r["acaba"])
                    self.assertIn(linea, [x["linea"] for x in r["sirven"]], r)
                    x = next(x for x in r["sirven"] if x["linea"] == linea)
                    self.assertIn(que, x.get("pon") or x["luego"])

    def test_si_no_hay_nada_que_buscar(self):
        for lenguaje, bien, nada in (("python", "print(int(input()) + 1)\n", "print('hola')\n"), ("cpp", H + "int main() { int n; cin >> n; cout << n + 1; }\n", H + "int main() { cout << \"hola\"; }\n")):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                self.assertEqual(busca(lenguaje, bien, [["1", "2"], ["4", "5"]]), {"bien": True})
                r = busca(lenguaje, nada, [["1", "2"]])
                self.assertEqual((r["sirven"], r["acaba"]), ([], True))

    def test_dos_fallos_a_la_vez(self):
        """Con ninguno pasan todos. Se parte del que hace que pasen más, y se busca el otro."""
        azar = random.Random(3)
        entradas = [f"{n} {azar.randint(1, 12)}\n{' '.join(str(azar.randint(1, 6)) for _ in range(n))}\n" for n in [1, 2, 3, 4, 5, 6] * 5]
        dos = {"python": ("while s > k:", "mejor = max(mejor, r - l + 1)"), "cpp": ("while (s > k) s -= a[l++];", "mejor = max(mejor, r - l + 1);")}
        for lenguaje in dos:
            if lenguaje == "cpp" and falta():
                continue
            codigo = next(c for n, l, c, *_ in FALLOS if n == "de l a r hay r - l + 1" and l == lenguaje)
            bueno = (H if lenguaje == "cpp" else "") + codigo.lstrip("\n")
            casos = [[e, s["salida"]] for e, s in zip(entradas, salidas(lenguaje, bueno, entradas, 5.0))]
            for otro, hace in ((("s > k", "s >= k"), "dos"), (("s > k", "s > k and s != 5 and s != 8" if lenguaje == "python" else "s > k && s != 5 && s != 8"), "mejora")):
                with self.subTest(lenguaje=lenguaje, hace=hace):
                    r = busca(lenguaje, bueno.replace("r - l + 1", "r - l").replace(*otro), casos, segundos=300)
                    self.assertEqual((r["sirven"], r["acaba"]), ([], True))
                    if hace == "dos":
                        self.assertEqual(sorted(x["luego"] for x in r["dos"]), sorted(dos[lenguaje]))
                        self.assertLess(r["dos"][0]["pasan"], len(casos))
                    else:
                        self.assertGreater(r["mejora"]["pasan"], r["mejora"]["pasaban"] + 1)

    def test_no_compila(self):
        for lenguaje, codigo in [("python", "n = int(input())\nprint(n\n")] + [("cpp", H + "int main() {\n  int n; cin >> n\n  cout << n;\n}\n")] * (not falta()):
            with self.subTest(lenguaje), self.assertRaises(NoCompila) as e:
                busca(lenguaje, codigo, [["1", "2"]])
            self.assertEqual(e.exception.linea, {"python": 2, "cpp": 4}[lenguaje])

    def test_por_tandas(self):
        """Sin tiempo se para, y otra vez con `desde` sigue por donde iba."""
        codigo, casos, r, veces = LOS_DOS["se deja el último"][0], LOS_DOS["se deja el último"][2], {"probados": 0, "acaba": False}, 0
        while not r["acaba"] and veces < 200:
            r, veces = busca("python", codigo, casos, desde=r["probados"], segundos=1e-9 if veces else 0.0), veces + 1
        self.assertGreater(veces, 3)

    def test_cambios_de_python(self):
        """Todos se pueden escribir: cada uno es otro programa, y ninguno sale dos veces."""
        codigo = LOS_DOS["le falta mirar la casilla"][0]
        todos = [r.en(codigo) for r in cambios(codigo)]
        self.assertEqual((len(todos), codigo in todos), (len(set(todos)), False))
        for x in todos:
            compile(x, "x", "exec")

    @unittest.skipIf(falta(), falta() or "")
    def test_con_macros_y_plantillas(self):
        """Dentro de una macro no se toca nada, y lo que no se puede cambiar, tampoco: el tamaño de un array, un case, una constante."""
        codigo = H + "#define rep(i, a, b) for (int i = (a); i < (b); i++)\n#define all(v) v.begin(), v.end()\ntypedef long long ll;\nconst int N = 105;\nll t[N];\ntemplate <class T> T mayor(T a, T b) { return a > b ? a : b; }\n" \
            "int main() {\n  int n; cin >> n;\n  rep(i, 0, n) cin >> t[i];\n  sort(t, t + n);\n  ll r = 0;\n  switch (n % 2) { case 0: r = t[n / 2]; break; case 1: r = t[n / 2 + 1]; break; }\n  auto f = [&](ll x) { return mayor(x, 0LL); };\n  cout << f(r);\n}\n"
        r = busca("cpp", codigo, [["3\n3 1 2\n", "2"], ["1\n7\n", "7"], ["2\n4 5\n", "5"], ["5\n9 8 1 2 3\n", "3"]], segundos=300)
        self.assertEqual([x["linea"] for x in r["sirven"]], [14])

    @unittest.skipIf(falta(), falta() or "")
    def test_pedir_gigas(self):
        """Un cambio que se va a pedir gigas se deja ahí: llenarlos para el ordenador de cualquiera."""
        from retoques.de_cpp import prepara
        _, hace, _ = prepara(H + "int main() {\n  long long n;\n  cin >> n;\n  vector<char> v(n);\n  cout << v.size();\n}\n")
        self.assertEqual(hace(None, "1000"), {"salida": "1000", "error": None})
        self.assertEqual(hace(0, "3000000000"), {"salida": "", "error": {"tipo": "timeout", "corto": False}})

    @unittest.skipIf(falta(), falta() or "")
    def test_clases_de_leetcode(self):
        for lenguaje, codigo, linea in (("python", "class Solution:\n    def total(self, nums: List[int]) -> int:\n        t = 0\n        for i in range(1, len(nums)):\n            t += nums[i]\n        return t\n", 4),
                                        ("cpp", "class Solution {\npublic:\n    int total(vector<int>& nums) {\n        int t = 0;\n        for (int i = 1; i < (int)nums.size(); i++) t += nums[i];\n        return t;\n    }\n};\n", 5)):
            with self.subTest(lenguaje):
                self.assertEqual([x["linea"] for x in busca(lenguaje, codigo, [["[1,2,3]", "6"], ["[4]", "4"]], segundos=300)["sirven"]], [linea])


if __name__ == "__main__":
    unittest.main()
