"""¿En qué línea está el fallo? Se prueban cambios pequeños, y se dice con cuál pasan todos los casos (retoques/)."""
import unittest

from cpp import falta
from retoques import busca
from retoques.de_python import cambios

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


class Retoques(unittest.TestCase):
    def test_en_los_dos_lenguajes(self):
        for n, (py, cpp, casos, l_py, l_cpp, dice) in LOS_DOS.items():
            for lenguaje, codigo, linea, que in [("python", py, l_py, dice[0])] + [("cpp", H + cpp, l_cpp, dice[1])] * (not falta()):
                with self.subTest(n, lenguaje=lenguaje):
                    r = busca(lenguaje, codigo, casos, segundos=60)
                    self.assertTrue(r["acaba"])
                    self.assertIn(linea, [x["linea"] for x in r["sirven"]], r)
                    x = next(x for x in r["sirven"] if x["linea"] == linea)
                    self.assertIn(que, x.get("vuelta") or x["luego"])

    def test_si_no_hay_nada_que_buscar(self):
        for lenguaje, bien, rompe, nada in (("python", "print(int(input()) + 1)\n", "print([1][int(input())])\n", "print('hola')\n"),
                                            ("cpp", H + "int main() { int n; cin >> n; cout << n + 1; }\n", H + "int main() { int n; cin >> n; vector<int> v{1}; cout << v[n]; }\n", H + "int main() { cout << \"hola\"; }\n")):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                self.assertEqual(busca(lenguaje, bien, [["1", "2"], ["4", "5"]]), {"bien": True})
                self.assertEqual(busca(lenguaje, rompe, [["0", "1"], ["3", "4"]]), {"rompe": True, "entrada": "3", "esperada": "4"})
                r = busca(lenguaje, nada, [["1", "2"]])
                self.assertEqual((r["sirven"], r["acaba"]), ([], True))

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
        r = busca("cpp", codigo, [["3\n3 1 2\n", "2"], ["1\n7\n", "7"], ["2\n4 5\n", "5"], ["5\n9 8 1 2 3\n", "3"]], segundos=60)
        self.assertEqual([x["linea"] for x in r["sirven"]], [14])

    @unittest.skipIf(falta(), falta() or "")
    def test_clases_de_leetcode(self):
        for lenguaje, codigo, linea in (("python", "class Solution:\n    def total(self, nums: List[int]) -> int:\n        t = 0\n        for i in range(1, len(nums)):\n            t += nums[i]\n        return t\n", 4),
                                        ("cpp", "class Solution {\npublic:\n    int total(vector<int>& nums) {\n        int t = 0;\n        for (int i = 1; i < (int)nums.size(); i++) t += nums[i];\n        return t;\n    }\n};\n", 5)):
            with self.subTest(lenguaje):
                self.assertEqual([x["linea"] for x in busca(lenguaje, codigo, [["[1,2,3]", "6"], ["[4]", "4"]], segundos=60)["sirven"]], [linea])


if __name__ == "__main__":
    unittest.main()
