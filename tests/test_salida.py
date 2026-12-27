"""Si la salida no es la que se espera, de dónde sale el primer dato que está mal: qué variable es, qué línea le dio ese valor y en qué paso."""
import unittest

from avisos.salida import por_que_no_es
from cpp import falta
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
SALAS = "5 8\n########\n#..#...#\n####.#.#\n#..#...#\n########\n"
CUATRO = "4\n5 3 7 2\n"
CASOS = "2\n3\n1 2 3\n2\n10 20\n"

# (Python, C++, entrada, lo que se espera, lo que se dice de los dos, y lo que pone en la línea a la que lleva)
LOS_DOS = {
    "una cuenta a la que le falta su if": (
        "n, m = map(int, input().split())\ng = [list(input()) for _ in range(n)]\nsalas = 0\nfor i in range(n):\n    for j in range(m):\n        salas += 1\n        pila = [(i, j)]\n        while pila:\n            x, y = pila.pop()\n"
        "            for a, b in (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1):\n                if 0 <= a < n and 0 <= b < m and g[a][b] == '.':\n                    g[a][b] = '#'\n                    pila.append((a, b))\nprint(salas)\n",
        "int main() {\n  int n, m;\n  cin >> n >> m;\n  vector<string> g(n);\n  for (auto& f : g) cin >> f;\n  int salas = 0;\n  queue<pair<int, int>> q;\n  for (int i = 0; i < n; i++) {\n    for (int j = 0; j < m; j++) {\n      salas++;\n      g[i][j] = '#';\n"
        "      q.push({i, j});\n      while (!q.empty()) {\n        auto [x, y] = q.front();\n        q.pop();\n        if (x + 1 < n && g[x + 1][y] == '.') g[x + 1][y] = '#', q.push({x + 1, y});\n        if (y + 1 < m && g[x][y + 1] == '.') g[x][y + 1] = '#', q.push({x, y + 1});\n      }\n    }\n  }\n"
        "  cout << salas << endl;\n}", SALAS, "3", "le suma 1 en todas las vueltas, sin mirar nada antes: ¿no debería ser solo en algunas?", "salas"),
    "un if que no se cumple nunca": (
        "n = int(input())\nhay = 0\nfor x in map(int, input().split()):\n    if x == 77:\n        hay = 1\nprint(hay)\n",
        "int main() {\n  int n;\n  cin >> n;\n  int hay = 0;\n  for (int i = 0; i < n; i++) {\n    int x;\n    cin >> x;\n    if (x == 77)\n      hay = 1;\n  }\n  cout << hay << endl;\n}", CUATRO, "1", "no se ha cumplido nunca", "hay = 0"),
    "sigue con lo del caso anterior": (
        "t = int(input())\ns = 0\nfor _ in range(t):\n    n = int(input())\n    for x in map(int, input().split()):\n        s += x\n    print(s)\n",
        "int main() {\n  int t;\n  cin >> t;\n  int s = 0;\n  while (t--) {\n    int n;\n    cin >> n;\n    for (int i = 0; i < n; i++) {\n      int x;\n      cin >> x;\n      s += x;\n    }\n    cout << s << endl;\n  }\n}", CASOS, "6\n30\n", "al empezar este caso ya valía 6, de los anteriores", "s += x"),
    "una casilla": (
        "d = [0] * 5\nfor i in range(1, 5):\n    d[i] = d[i - 1] + 2\nprint(*d[1:])\n", "int main() {\n  vector<int> d(5);\n  for (int i = 1; i < 5; i++)\n    d[i] = d[i - 1] + 2;\n  for (int i = 1; i < 5; i++) cout << d[i] << ' ';\n}", "", "2 4 5 8", "El «6» es d[3], y ese valor se lo da la línea", "d[i] = d[i - 1] + 2"),
    "a la que no se llega": (
        "d = [-1] * 4\nfor i in 0, 2:\n    d[i] = i\nfor x in d:\n    print(x)\n", "int main() {\n  vector<int> d(4, -1);\n  for (int i = 0; i < 4; i += 2)\n    d[i] = i;\n  for (int x : d) cout << x << endl;\n}", "", "0 1 2 3", "El «-1» es d[1], que no ha cambiado desde la línea", "d"),
    "el primero no se suma": (
        "n = int(input())\na = list(map(int, input().split()))\ns = 0\nfor i in range(1, n):\n    s += a[i]\nprint(s)\n", "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  int s = 0;\n  for (int i = 1; i < n; i++)\n    s += a[i];\n  cout << s;\n}", CUATRO, "17", "va sumando a[i], pero nunca a[0], que vale 5: ¿no debería empezar en 0?", "a[i]"),
    "el último no se suma": (
        "n = int(input())\na = list(map(int, input().split()))\ns = 0\nfor i in range(n - 1):\n    s = s + a[i]\nprint(s)\n", "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  int s = 0;\n  for (int i = 0; i < n - 1; i++)\n    s = s + a[i];\n  cout << s;\n}", CUATRO, "17", "pero nunca a[3], que vale 2: ¿no debería llegar hasta 3?", "a[i]"),
    "un mínimo que empieza en 0": (
        "n = int(input())\na = list(map(int, input().split()))\nmn = 0\nfor x in a:\n    mn = min(mn, x)\nprint(mn)\n", "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  int mn = 0;\n  for (int x : a) mn = min(mn, x);\n  cout << mn;\n}", CUATRO, "2", "se queda con el menor: de ahí no puede subir", "mn = 0"),
    "un máximo que empieza en 0": (
        "n = int(input())\na = list(map(int, input().split()))\nmx = 0\nfor x in a:\n    if x > mx:\n        mx = x\nprint(mx)\n", "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  int mx = 0;\n  for (int x : a)\n    if (x > mx) mx = x;\n  cout << mx;\n}", "3\n-5 -2 -7\n", "-2", "se queda con el mayor: de ahí no puede bajar", "mx = 0"),
    "falta el último": (
        "n = int(input())\na = list(map(int, input().split()))\nfor i in range(n - 1):\n    print(a[i])\n", "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  for (int i = 0; i < n - 1; i++)\n    cout << a[i] << ' ';\n}", CUATRO, "5 3 7 2", "Falta el «2», que es a[3]: la línea", "a[i]"),
    "falta el primero": (
        "n = int(input())\na = list(map(int, input().split()))\nfor i in range(1, n):\n    print(a[i])\n", "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  for (int i = 1; i < n; i++)\n    cout << a[i] << ' ';\n}", CUATRO, "5 3 7 2", "Falta el «5», que es a[0]: la línea", "a[i]"),
    "sobra uno": (
        "n = int(input())\na = list(map(int, input().split()))\na.append(0)\nfor i in range(n + 1):\n    print(a[i])\n", "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n);\n  for (int& x : a) cin >> x;\n  a.push_back(0);\n  for (int i = 0; i <= n; i++)\n    cout << a[i] << ' ';\n}", CUATRO, "5 3 7 2", "Sobra el «0»: es a[4], que ", "a"),
    "una cuenta": ("a, b = 5, 7\nprint(a + b * 2)\n", "int main() {\n  int a = 5, b = 7;\n  cout << a + b * 2;\n}", "", "24", "El «19» es a + b * 2, con «a» = 5 y b = 7", "a + b * 2"),
    "lo que devuelve una función": (
        "def f(n):\n    r = 0\n    for i in range(n):\n        r += i * 2\n    return r\nprint(f(4))\n", "int f(int n) {\n  int r = 0;\n  for (int i = 0; i < n; i++)\n    r += i * 2;\n  return r;\n}\nint main() {\n  cout << f(4);\n}", "", "6", "El «12» es r: la línea", "r += i * 2"),
    "un sí o un no": (
        "ok = True\nfor x in 7, 2, 9:\n    if x < 5:\n        ok = False\nif ok:\n    print('SI')\nelse:\n    print('NO')\n", "int main() {\n  bool ok = true;\n  for (int x : {7, 2, 9})\n    if (x < 5)\n      ok = false;\n  cout << (ok ? \"SI\" : \"NO\");\n}", "", "SI", "El «NO» sale porque ok es ", "ok = "),
    "guardada para el final": (
        "res = []\nfor i in range(3):\n    r = i * 3\n    res.append(str(r))\nprint('\\n'.join(res))\n", "int main() {\n  vector<int> res;\n  for (int i = 0; i < 3; i++) {\n    int r = i * 3;\n    res.push_back(r);\n  }\n  for (int x : res) cout << x << endl;\n}", "", "0 3 7", "El «6» es r", "r = i * 3"),
}
# Los mismos datos, escritos de otra manera: (lenguaje, programa, lo que se espera, lo que se dice)
COMO = [
    ("python", "v = [3, 1, 2]\nprint(sorted(v))\n", "1 2 3", "con corchetes y comas: print(*lista)"),
    ("python", "for x in 1, 2, 3:\n    print(x, end='')\n", "1 2 3", "pegados: falta un espacio"),
    ("python", "print('Yes')\n", "YES", "con otras mayúsculas: se espera «YES»"),
    ("python", "print(*[1, 2, 3][::-1])\n", "1 2 3", "al revés"),
    ("python", "print(3 * 10 ** 9 + 28)\n", "7", "le falta el % 1000000007"),
    ("python", "print(3 > 2)\n", "YES", "Se espera «YES», y sale «True»: hay que escribir la palabra, print('YES' if … else 'NO')"),
    ("cpp", "int main() {\n  for (int i = 0; i < 3; i++) cout << (i > 0) << endl;\n}", "No\nYes\nYes", "Se espera «No», y sale «0»"),
    ("python", "print(8 / 2)\n", "4", "pero con decimales: con // en lugar de /"),
    ("python", "print(5 / 2)\n", "2", "Se espera sin decimales: con // en lugar de /, sale 2"),
    ("python", "print(5 / 2)\n", "3", "Se espera redondeado hacia arriba: (a + b - 1) // b"),
    ("cpp", "int main() {\n  double x = 3e7;\n  cout << x;\n}", "30000000", "escrito con una e"),
    ("cpp", "int main() {\n  double x = 1.234565;\n  cout << x;\n}", "1.234565", "Faltan decimales: cout << fixed"),
    ("cpp", "int main() {\n  long long x = 1307674368000;\n  int y = x;\n  cout << y;\n}", "1307674368000", "cortada para que quepa en un int"),
]

# Lo que se escribe, en Python y en C++, después de leer unos números en `a` y de calcular `dp`; y lo que se dice en los dos.
LEE_PY = "n = int(input())\na = list(map(int, input().split()))\ndp = [1] * n\nfor i in range(1, n):\n    if a[i] > a[i-1]:\n        dp[i] = dp[i-1] + 1\n"
LEE_CPP = "int main() {\n  int n;\n  cin >> n;\n  vector<int> a(n), dp(n, 1);\n  for (auto& x : a) cin >> x;\n  for (int i = 1; i < n; i++)\n    if (a[i] > a[i-1]) dp[i] = dp[i-1] + 1;\n"
FORMAS = [
    ("print(max(dp))", "cout << *max_element(dp.begin(), dp.end());", "9", "El «3» es dp[2], el mayor de dp, y ese valor se lo da la línea"),
    ("print(min(a))", "cout << *min_element(a.begin(), a.end());", "9", "El «2» es a[3], el menor de a, "),
    ("print(min(set(a)), sum(a))", "cout << 2 << ' ' << accumulate(a.begin(), a.end(), 0LL);", "2 9", "El «25» es la suma de a, "),
    ("if a[0] < 5:\n    print(-1)", "if (a[0] < 5) {\n  cout << -1;\n}", "9", "sí se cumple: a[0] < 5, con a[0] = 3"),
    ("if a[0] == a[1]:\n    print('SI')\nelse:\n    print('NO')", 'if (a[0] == a[1])\n  cout << "SI";\nelse\n  cout << "NO";', "SI", "no se cumple: a[0] == a[1], con a[0] = 3 y a[1] = 7"),
    ('print("YES" if a[0] > n else "NO")', 'cout << (a[0] > n ? "YES" : "NO");', "YES", "El «NO» sale porque a[0] > n no se cumple, con a[0] = 3 y n = 5"),
    ('print("YES" if a[0] > 2 and n < 9 else "NO")', 'puts(a[0] > 2 && n < 9 ? "YES" : "NO");', "NO", " n < 9 sí se cumple, con a[0] = 3 y n = 5"),
    ("print(abs(a[0] - a[2]))", "cout << abs(a[0] - a[2]);", "9", "El «6» es abs(a[0] - a[2]), con a[0] = 3 y a[2] = 9"),
    ("s = [x for x in a]\nprint(s[-1])", "stack<int> s;\nfor (int x : a) s.push(x);\ncout << s.top();", "9", "El «4» es s"),
    ("d = {}\nfor x in a:\n    d[x] = d.get(x, 0) + 1\nprint(d.get(7, 0))", "map<int, int> d;\nfor (int x : a) d[x]++;\ncout << d[7];", "2", "El «1» es d"),
]


class Salida(unittest.TestCase):
    def dice(self, lenguaje, codigo, entrada, espera):
        codigo = H + codigo if lenguaje == "cpp" else codigo
        t = trazar(lenguaje, codigo, entrada)
        self.assertIsNone(t["error"])
        r = por_que_no_es(t, espera, entrada)
        self.assertIsNotNone(r, t["salida"])
        return r, codigo.split("\n"), t

    def test_los_dos_lenguajes(self):
        for n, (py, cpp, entrada, espera, dice, linea) in LOS_DOS.items():
            for lenguaje, codigo in [("python", py)] + [("cpp", cpp)] * (not falta()):
                with self.subTest(n, lenguaje=lenguaje):
                    r, lineas, t = self.dice(lenguaje, codigo, entrada, espera)
                    self.assertIn(dice, r["mensaje"])
                    self.assertIn(linea, lineas[r["linea"] - 1])
                    self.assertIn(f"línea {r['linea']}", r["mensaje"] + f" línea {r['linea']}" * (n in ("una cuenta", "sigue con lo del caso anterior")))
                    self.assertLess(r["paso"], len(t["pasos"]))

    def test_como_se_escriba_la_respuesta(self):
        for py, cpp, espera, dice in FORMAS:
            for lenguaje, codigo in [("python", LEE_PY + py)] + [("cpp", LEE_CPP + cpp + "\n}")] * (not falta()):
                with self.subTest(py, lenguaje=lenguaje):
                    self.assertIn(dice, self.dice(lenguaje, codigo, "5\n3 7 9 2 4\n", espera)[0]["mensaje"])
        for py, espera, dice in (("print(len(set(a)))", "2", "El «5» es cuántos distintos hay en a, que sale de la línea 2"), ("print(a[0] == 3)", "False", "El «True» es a[0] == 3, con a[0] = 3, que sale de la línea 2"),
                                 ("d = {}\nd[7] = 1\nprint(d.get(6, 0))", "2", "El «0» es d.get(6, 0): en d no está 6"),
                                 ('print("YES" if any(x % 2 for x in a) else "NO")', "NO", "El «YES» sale porque any(x % 2 for x in a) sí se cumple"),
                                 ('def par(x):\n    return x % 2 == 0\nprint("YES" if par(n) else "NO")', "YES", "El «NO» sale porque par(x=5) devuelve False, en el paso ")):
            with self.subTest(py):
                self.assertIn(dice, (por_que_no_es(trazar("python", LEE_PY + py, "5\n3 7 9 2 4\n"), espera) or {}).get("mensaje", ""))
        self.assertIsNone(por_que_no_es(trazar("python", LEE_PY + "print(sum(1 for x in a if x > 3))", "5\n3 7 9 2 4\n"), "9"))      # 3 es también a[0], pero no tiene que ver

    def test_como_se_escribe(self):
        for lenguaje, codigo, espera, dice in COMO:
            if lenguaje == "python" or not falta():
                with self.subTest(codigo):
                    self.assertIn(dice, self.dice(lenguaje, codigo, "", espera)[0]["mensaje"])

    def test_sin_decimales(self):
        r, _, _ = self.dice("python", "n = int(input())\ns = sum(map(int, input().split()))\nprint(s // n)\n", "2\n1 2", "1.5")
        self.assertEqual((r["mensaje"], r["linea"]), ("Se espera con decimales, y // los tira: s / n", 3))
        if not falta():
            r, _, _ = self.dice("cpp", "int main() {\n  int n, s = 0;\n  cin >> n;\n  for (int i = 0; i < n; i++) { int x; cin >> x; s += x; }\n  cout << s / n;\n}", "2\n1 2", "1.5")
            self.assertEqual((r["mensaje"], r["linea"]), ("Se espera con decimales, y entre dos enteros, / los tira: (double) s / n", 7))

    def test_con_texto_de_mas(self):
        """«Dame n: 6» en lugar de «6». Lo que escribe input("…") también cuenta."""
        r, _, _ = self.dice("python", 'n = int(input("Dame n: "))\nprint("El doble es", 2 * n)\n', "3", "6")
        self.assertEqual((r["mensaje"], r["linea"]), ("La respuesta está bien, pero sobra «Dame n: El doble es»: input() también escribe lo que lleva dentro, y el juez lo ve. En la línea 1, input() a secas", 1))
        for codigo in ('n = int(input())\nprint(f"El doble es {2 * n}")\n', "n = int(input())\nprint('El doble es', 2 * n)\n"):
            self.assertEqual(self.dice("python", codigo, "3", "6")[0]["mensaje"], "La respuesta está bien, pero sobra «El doble es»: el juez solo quiere los datos")
        if not falta():
            r, _, _ = self.dice("cpp", 'int main() {\n  int n;\n  cout << "Dame n: ";\n  cin >> n;\n  cout << 2 * n;\n}', "3", "6")
            self.assertEqual((r["mensaje"], r["linea"]), ("La respuesta está bien, pero sobra «Dame n:»: el juez solo quiere los datos", 5))
        for codigo, espera in ("print('NO')\nprint('YES')\n", "NO"), ("for x in ['ana', 'eva', 'luz']:\n    print(x)\n", "ana luz"), ("print('caso', 1, 5)\n", "5"):
            r = por_que_no_es(trazar("python", codigo), espera)
            self.assertNotIn("La respuesta está bien", (r or {}).get("mensaje", ""))

    @unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
    def test_leido_a_medias(self):
        """cin >> s es una palabra, y un char, una letra."""
        casos = [("int main() {\n  string s;\n  cin >> s;\n  cout << s.size();\n}", "hola que tal", "12", "cin >> s solo lee hasta el primer espacio, «hola», y en esa línea queda «que tal»: getline(cin, s) la lee entera"),
                 ("int main() {\n  string op;\n  cin >> op;\n  cout << op.size();\n}", "mete 5\n", "5", "cin >> op solo lee hasta el primer espacio, «mete», y en esa línea queda «5» sin leer"),
                 ("int main() {\n  char c;\n  cin >> c;\n  cout << c - '0';\n}", "12\n", "12", "c es un char, y solo coge una letra: de «12», la «1». ¿Un int, o un string?")]
        for codigo, entrada, espera, dice in casos:
            with self.subTest(entrada):
                r, _, _ = self.dice("cpp", codigo, entrada, espera)
                self.assertEqual((r["mensaje"], r["linea"], r["lee"]), (dice, 5, True))
        r, _, _ = self.dice("cpp", "int main() {\n  int n;\n  string s;\n  cin >> n >> s;\n  cout << n;\n}", "3 hola\n4 adios\n", "7")      # quedan líneas enteras: es otra cosa
        self.assertNotIn("lee", r)

    def test_sigue_despues_de_la_respuesta(self):
        py = "a = [1, 3, 2]\nfor i in range(1, 3):\n    if a[i] < a[i - 1]:\n        print('NO')\nprint('YES')\n"
        r, _, _ = self.dice("python", py, "", "NO")
        self.assertEqual((r["mensaje"], r["linea"]), ("Sobra el «YES» de la línea 5: la línea 4 ya había escrito la respuesta. ¿No tenía que acabar ahí, con exit()?", 4))
        r, _, _ = self.dice("python", "def f():\n    " + py.replace("\n", "\n    ") + "\nf()\n", "", "NO")
        self.assertIn("acabar ahí, con un return?", r["mensaje"])
        if not falta():
            r, _, _ = self.dice("cpp", 'int main() {\n  vector<int> a = {1, 3, 2};\n  for (int i = 1; i < 3; i++)\n    if (a[i] < a[i - 1]) cout << "NO\\n";\n  cout << "YES\\n";\n}', "", "NO")
            self.assertEqual((r["mensaje"], r["linea"]), ("Sobra el «YES» de la línea 7: la línea 6 ya había escrito la respuesta. ¿No tenía que acabar ahí, con un return?", 6))

    def test_no_se_inventa_nada(self):
        """Una multiplicación que va creciendo no es una cuenta a la que le falte un if, y sumar entre todas las vueltas no es olvidarse de empezar otra vez."""
        r, _, _ = self.dice("python", "n = int(input())\np = 1\nfor _ in range(n):\n    a, b = map(int, input().split())\n    p *= a + b\nprint(p)\n", "2\n1 2\n3 4\n", "7")
        self.assertNotIn("¿", r["mensaje"])
        r, _, _ = self.dice("python", "f = [1, 0, 0, 0]\nfor i in range(1, 4):\n    f[3] += f[0]\nprint(f[3])\n", "", "7")
        self.assertNotIn("¿", r["mensaje"])
        r, _, _ = self.dice("python", "n = 0\nfor x in 4, 5, 6:\n    if x % 2 == 0:\n        n += 1\nprint(n)\n", "", "1")
        self.assertNotIn("¿", r["mensaje"])
        self.assertIn("le suma 1, y lo ha hecho 2 veces", r["mensaje"])
        t = trazar("python", "print(7)\n")
        self.assertIsNone(por_que_no_es(t, "7"))
        self.assertIsNone(por_que_no_es(t, ""))
