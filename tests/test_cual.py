"""De la línea que falla, qué trozo tiene la culpa: qué índice se sale, qué vale 0, qué es nulo. Tiene que ser verdad siempre, y si no se sabe, no se dice."""
import unittest

from cpp import falta
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"

# (Python, C++, lo que se dice de los dos). El fallo está en la última línea que se ejecuta de cada uno.
LOS_DOS = {
    "a[i + 1]": ("a = [1, 2, 3]\nfor i in range(3):\n    if a[i] > a[i + 1]:\n        print(i)\n", "int main() {\n  vector<int> a = {1, 2, 3};\n  for (int i = 0; i < 3; i++)\n    if (a[i] > a[i + 1]) cout << i;\n}",
                 "a[i + 1]: i + 1 vale 3, y «a» tiene 3 (del 0 al 2)"),
    "el parámetro de una función": ("def f(v, k):\n    return v[k]\nx = [4, 5]\nf(x, 7)\n", "int f(vector<int>& v, int k) {\n  return v[k];\n}\nint main() {\n  vector<int> x = {4, 5};\n  cout << f(x, 7);\n}", "v[k]: k vale 7, y v tiene 2 (del 0 al 1)"),
    "una columna": ("g = [[0] * 3 for _ in range(2)]\nfor i in range(2):\n    for j in range(4):\n        x = g[i][j]\n", "int main() {\n  vector<vector<int>> g(2, vector<int>(3));\n  for (int i = 0; i < 2; i++)\n    for (int j = 0; j < 4; j++)\n      cout << g[i][j];\n}",
                    "g[i][j]: j vale 3, y g[0] tiene 3 (del 0 al 2)"),
    "la fila de abajo": ("g = [[0] * 3 for _ in range(4)]\nfor i in range(4):\n    for j in range(3):\n        g[i][j] = g[i][j - 1] + g[i + 1][j]\n",
                         "int main() {\n  vector<vector<int>> g(4, vector<int>(3));\n  for (int i = 0; i < 4; i++)\n    for (int j = 0; j < 3; j++)\n      g[i][j] = (j ? g[i][j - 1] : 0) + g[i + 1][j];\n}", "g[i + 1]: i + 1 vale 4, y g tiene 4 (del 0 al 3)"),
    "un texto": ("s = 'hola'\ni = 0\nwhile s[i] != 'z':\n    i += 1\n", "int main() {\n  string s = \"hola\";\n  for (int i = 0; i < 9; i++)\n    if (s.at(i) == 'z') cout << i;\n}", "i vale 4, y s tiene 4 letras (de la 0 a la 3)"),
    "detrás de un and que no se cumple": ("a = [5, 6]\ni = 0\nif i > 0 and a[i + 7] == 1 or a[i + 2] == 3:\n    print(1)\n", "int main() {\n  vector<int> a = {5, 6};\n  int i = 0;\n  if (i > 0 && a[i + 7] == 1 || a[i + 2] == 3) cout << 1;\n}", "a[i + 2]: i + 2 vale 2"),
    "la otra rama": ("a, b = [1, 2, 3], [1, 2]\ni = 2\nx = a[i + 1] if i > 5 else b[i]\n", "int main() {\n  vector<int> a = {1, 2, 3}, b = {1, 2};\n  int i = 2;\n  int x = i > 5 ? a[i + 1] : b[i];\n}", "b[i]: i vale 2, y b tiene 2 (del 0 al 1)"),
    "vacía": ("v = []\nprint(v[0])\n", "int main() {\n  deque<int> v;\n  cout << v[0];\n}", "v[0]: v está vacía"),
    "un índice que sale de otra": ("d = [0] * 5\nes = [(1, 2), (4, 8)]\nfor i in range(2):\n    d[es[i][1]] = 1\n", "int main() {\n  vector<int> d(5);\n  vector<pair<int, int>> es = {{1, 2}, {4, 8}};\n  for (int i = 0; i < 2; i++)\n    d[es[i].second] = 1;\n}",
                                   " vale 8, y d tiene 5 (del 0 al 4)"),
    "más larga de lo que se ve": ("a = list(range(100))\ns = 0\nfor i in range(100):\n    s += a[i + 1] - a[i]\n", "int main() {\n  vector<int> a(100);\n  int s = 0;\n  for (int i = 0; i < 100; i++) a[i] = i;\n  for (int i = 0; i < 100; i++)\n    s += a[i + 1] - a[i];\n}",
                                  "i + 1 vale 100, y «a» tiene 100 (del 0 al 99)"),
    "en un campo": ("class S:\n    def __init__(self, n):\n        self.t = [0] * n\n    def lee(self, i):\n        return self.t[i]\nS(5).lee(9)\n", "struct S {\n  vector<int> t;\n  S(int n) : t(n) {}\n  int lee(int i) { return t[i]; }\n};\nint main() {\n  S s(5);\n  cout << s.lee(9);\n}", "t[i]: i vale 9"),
    "entre cero": ("n = 5\nfor d in range(4, -1, -1):\n    if n % d == 0:\n        print(d)\n", "int main() {\n  int n = 5;\n  for (int d = 4; d >= 0; d--)\n    if (n % d == 0) cout << d;\n}", "ivisión entre cero. d vale 0"),
    "entre una cuenta que da cero": ("a, b = 7, 3\nprint(a // (b - 3))\n", "int main() {\n  int a = 7, b = 3;\n  cout << a / (b - 3);\n}", "ivisión entre cero. b - 3 vale 0"),
    "una cola vacía": ("from collections import deque\nq = deque()\nprint(q.popleft())\n", "int main() {\n  queue<int> q;\n  cout << q.front();\n}", "q está vacía"),
    "el último no tiene siguiente": ("class N:\n    def __init__(self, v):\n        self.v = v\n        self.sig = None\np = N(1)\np.sig = N(2)\nwhile p.sig.v != 7:\n    p = p.sig\n",
                                     "struct N {\n  int v;\n  N* sig = nullptr;\n};\nint main() {\n  N* p = new N{1};\n  p->sig = new N{2};\n  while (p->sig->v != 7)\n    p = p->sig;\n}", "sig es "),
}
PYTHON = {
    "contar sin empezar": ("d = {}\nfor x in [1, 2, 1]:\n    d[x] += 1\n", 3, "no está la clave 1 en d. La primera vez no hay nada que cambiar: d[x] = d.get(x, 0) + 1"),
    "append sin empezar": ("g = {}\ng[3].append(4)\n", 2, "defaultdict(list)"),
    "una clave que es una pareja": ("d = {(1, 2): 3}\nx, y = 3, 4\nprint(d[x, y])\n", 3, "no está la clave (3, 4) en d"),
    "dentro de los corchetes": ("a = [1, 2, 3]\nprint([a[i + 1] - a[i] for i in range(3)])\n", 2, "a[i + 1]: i + 1 vale 3"),
    "en una lambda": ("a = [1, 2, 3]\nb = sorted(range(4), key=lambda i: a[i])\n", 2, "a[i]: i vale 3"),
    "desde el final": ("a = [5, 6]\nprint(a[-3])\n", 2, "a[-3]: «a» tiene 2 (del -2 al -1)"),
    "poner fuera de una lista vacía": ("a = []\na[0] = 4\n", 2, "Para añadir, append"),
    "veces[ord(c)]": ("veces = [0] * 26\nfor c in 'hola':\n    veces[ord(c)] += 1\n", 3, "El número de «h» es el 104: ord(c) - ord('a')"),
    "una letra de índice": ("veces = [0] * 26\nfor c in 'hola':\n    veces[c] += 1\n", 3, "si es una letra, ord(x) - ord('a')"),
    "heappop de nada": ("import heapq\nh = []\nheapq.heappop(h)\n", 3, "h está vacío"),
    "remove de lo que no está": ("s = {1, 2}\nx = 5\ns.remove(x)\n", 3, "5 no está en s. Con discard() no falla"),
    "b = a.sort()": ("a = [3, 1, 2]\nb = a.sort()\nprint(b[0])\n", 3, "b es None, porque a.sort() no devuelve nada"),
    "sin return": ("def f(x):\n    x + 1\ny = f(3)\nprint(y + 1)\n", 4, "«y» es None, porque f() no devuelve nada. ¿Le falta un return?"),
    "un camino sin return": ("def f(x):\n    if x > 5:\n        return 3\nprint(f(3) + 1)\n", 4, "f() ha acabado sin pasar por ningún return"),
    "recorrer lo que no hay": ("def f():\n    pass\nfor x in f():\n    print(x)\n", 3, "f() no devuelve nada"),
    "comparar con None": ("best = None\nfor x in [3, 1]:\n    if x < best:\n        best = x\n", 3, "best es None"),
}
NOMBRES = {
    "más abajo": ("print(suma(3))\ndef suma(n):\n    return n + 1\n", 1, "«suma» se define más abajo, en la línea 2"),
    "sin empezar en 0": ("for i in range(3):\n    total += i\n", 2, "a «total» le falta un valor con el que empezar: total = 0, antes del bucle"),
    "de otra función": ("def f():\n    x = 3\nf()\nprint(x)\n", 4, "«x» es de la función f (línea 2), y fuera de ella no existe"),
    "solo si se cumple": ("n = 1\nif n > 3:\n    y = 3\nprint(y)\n", 4, "«y» solo recibe un valor en la línea 3, y no se ha pasado por ahí"),
    "un método sin self.": ("class A:\n    def g(self):\n        return 3\n    def f(self):\n        return g() + 1\nA().f()\n", 5, "self.g()"),
    "un campo sin self.": ("class A:\n    def __init__(self):\n        self.n = 3\n    def f(self):\n        return n + 1\nA().f()\n", 5, "«n» es un campo de la clase A: self.n"),
    "un campo que se pierde": ("class A:\n    def __init__(self):\n        x = 3\n    def f(self):\n        return self.x\nA().f()\n", 5, "en la línea 3 pone x = … sin self."),
    "_init_": ("class A:\n    def _init_(self, x):\n        self.x = x\nA(3)\n", 4, "es __init__, con dos guiones a cada lado"),
    "sin self entre los parámetros": ("class A:\n    def f(x):\n        return x\nA().f(3)\n", 4, "a f() le falta self en la línea 2: def f(self, x)"),
    "falta global": ("n = 0\ndef f():\n    n += 1\nf()\n", 3, "«global n»"),
    "falta nonlocal": ("def g():\n    n = 0\n    def f():\n        n += 1\n    f()\ng()\n", 4, "«nonlocal n»"),
    "en una función, sin empezar": ("def f(a):\n    for x in a:\n        s += x\n    return s\nf([1])\n", 3, "a «s» le falta un valor con el que empezar"),
    "la de los corchetes": ("a = [i for i in range(3)]\nprint(i)\n", 2, "«i» solo existe dentro de los corchetes de la línea 1"),
    "en mayúscula": ("a = 3\nprint(A)\n", 2, "¿querías decir «a»?"),
}
CPP = {
    "un array": ("int a[5];\nint main() {\n  int s = 0;\n  for (int i = 0; i <= 5; i++) s += a[i];\n}", 6, "a[i]: i vale 5, y «a» tiene 5 (del 0 al 4)"),
    "antes del primero": ("int main() {\n  vector<int> v(3);\n  int n = 3;\n  while (n--) v[n] = n;\n  cout << v[n];\n}", 7, "v[n]: n vale -1, y v empieza en el 0"),
    "la condición, después del paso": ("int main() {\n  vector<int> v = {1, 2, 3};\n  for (int i = 0; v[i] < 5; i++) {\n    cout << v[i];\n  }\n}", 5, "v[i]: i vale 3"),
    "direcciones": ("const int DF[4] = {1, 0, -1, 0};\nint main() {\n  int s = 0;\n  for (int d = 0; d <= 4; d++) s += DF[d];\n}", 6, "DF[d]: d vale 4, y DF tiene 4 (del 0 al 3)"),
    "at() de un mapa": ("int main() {\n  map<string, int> m;\n  m[\"ana\"] = 4;\n  string q = \"eva\";\n  cout << m.at(q);\n}", 7, "no está la clave eva"),
    "de vuelta de una llamada": ("int dp[10][10];\nint f(int i, int j) {\n  if (i == 0 && j == 0)\n    return 1;\n  return dp[i][j] = f(i - 1, j) + dp[i][j - 1];\n}\nint main() {\n  cout << f(3, 0);\n}", 7, "dp[i][j - 1]: j - 1 vale -1, y dp[0] empieza en el 0"),
    "una macro": ("#define sz(x) (int)(x).size()\nint main() {\n  vector<int> v(5);\n  v[sz(v)] = 3;\n}", 6, "v[sz(v)]: sz(v) vale 5"),
    "el que se multiplica": ("int main() {\n  int a = 100000, b = 100000;\n  long long c = a * b;\n  cout << c;\n}", 5, "a * b da 10.000.000.000, y en un int cabe hasta 2.147.483.647"),
    "veces[c]": ("int main() {\n  int veces[26] = {};\n  string s = \"hola\";\n  for (char c : s) veces[c]++;\n}", 6, "El número de «h» es el 104: c - 'a'"),
    "una cifra": ("int main() {\n  vector<int> veces(10);\n  string s = \"705\";\n  veces[s[1]]++;\n}", 6, "El número de «0» es el 48: s[1] - '0'"),
    "una mayúscula": ("int main() {\n  vector<int> veces(26);\n  string s = \"Hola\";\n  veces[s[0] - 'a']++;\n}", 6, "s[0] - 'a' vale -25, y veces empieza en el 0. Esa letra es «H», mayúscula"),
    "ni en un long long": ("int main() {\n  long long f = 1;\n  for (int i = 1; i < 30; i++)\n    f *= i;\n  cout << f;\n}", 6, "f * i da 51.090.942.171.709.440.000, y en un long long cabe hasta 9.223.372.036.854.775.807"),
    "accumulate": ("int main() {\n  vector<int> a(100000, 100000);\n  long long s = accumulate(a.begin(), a.end(), 0);\n  cout << s;\n}", 5, "0LL"),
    "un índice sin valor": ("int main() {\n  vector<int> a(3);\n  int i;\n  stringstream(\"\") >> i;\n  for (int k = 0; k < 2; k++) cout << a[i];\n}", 7, "a[i]: i no tiene ningún valor: ni se le ha dado uno, ni se ha leído"),
    "dentro de una lambda con nombre": ("int main() {\n  vector<vector<int>> a(2, vector<int>(2));\n  auto f = [&](const vector<vector<int>>& b) {\n    int s = 0;\n    for (int i = 0; i <= 2; i++)\n      if (b[0][i] < 5 && a[1][i] < 5) s++;\n    return s;\n  };\n  cout << f(a);\n}", 8, "b[0][i]: i vale 2, y b[0] tiene 2"),
    "después de volver de una función": ("int f(int x) {\n  return x + 1;\n}\nint main() {\n  int n = 3;\n  vector<int> v(n);\n  v[n] = f(n);\n}", 9, "v[n]: n vale 3, y v tiene 3"),
    "sumar sin haber leído": ("int main() {\n  int s = 0, x;\n  stringstream ss(\"\");\n  for (int k = 0; k < 3; k++) {\n    ss >> x;\n    s += x * 500;\n  }\n}", 8, "x no tiene ningún valor"),
    "la casilla de un array": ("int main() {\n  int a[5], b[3] = {1, 2, 3};\n  a[0] = 1;\n  cout << b[a[2]];\n}", 6, "a[2] no tiene ningún valor"),
    "un puntero sin valor": ("struct N {\n  int v;\n  N* sig;\n};\nint main() {\n  N* p = new N;\n  p->v = 1;\n  cout << p->sig->v;\n}", 10, "p->sig no apunta a nada: no se le ha dado ningún valor"),
    "un índice que sale de una variable sin valor": ("int main() {\n  vector<int> v(5);\n  int i = 3, b;\n  cout << v[i - b - 1];\n}", 6, "v[i - b - 1]: b no tiene ningún valor: ni se le ha dado"),
    "una lambda con nombre, en una línea": ("int main() {\n  vector<int> v = {4, 5};\n  auto f = [&](int i) { return v[i] + v[i + 1]; };\n  cout << f(0) << f(1);\n}", 5, "v[i + 1]: i + 1 vale 2, y v tiene 2"),
    "una function, en una línea": ("int main() {\n  vector<int> v = {4, 5};\n  function<int(int)> f = [&](int i) { return i > 1 ? v[i] : f(i + 1); };\n  cout << f(0);\n}", 5, "v[i]: i vale 2, y v tiene 2"),
    "un tamaño sin valor": ("int main() {\n  int n;\n  stringstream(\"\") >> n;\n  vector<int> a(n);\n  cout << a.size();\n}", 6, "Pide más memoria de la que hay. n no tiene ningún valor"),
    "un tamaño negativo": ("int main() {\n  int n = 3;\n  vector<int> a;\n  a.resize(n - 5);\n}", 6, "Pide más memoria de la que hay. n - 5 vale -2"),
    "new con un tamaño negativo": ("int main() {\n  int n = -4;\n  int* a = new int[n];\n  cout << a[0];\n}", 5, "Pide más memoria de la que hay. n vale -4"),
    "1 << k": ("int main() {\n  int k = 40;\n  long long x = 1 << k;\n  cout << x;\n}", 5, "k vale 40, y 1 << k no cabe en un int: 1LL << k"),
}
# Aquí no se sabe, y no se inventa nada: solo se dice lo de siempre
CALLA = {
    ("python", "import random\na = [1]\nprint(a[random.randint(5, 6)])\n"): "índice fuera de rango",
    ("python", "def f():\n    return 7\na = [1]\nprint(a[f()])\n"): "índice fuera de rango",
    ("python", "print(5 / 0)\n"): "división entre cero",
    ("python", "def f():\n    return 7\na, b = [1], [2]\nif f() > 9 and a[3] == 1 or b[f()] == 2:\n    print(1)\n"): "índice fuera de rango",
    ("cpp", "int f() { return 7; }\nint main() {\n  vector<int> a = {1}, b = {2};\n  if (f() > 9 && a[3] == 1 || b[f()] == 2) cout << 1;\n}"): "Índice fuera de rango",
    ("cpp", "int main() {\n  int x;\n  vector<int> v = {1, 2, 3};\n  cin >> x >> v[x];\n}"): "Índice fuera de rango",
}


class Cual(unittest.TestCase):
    def falla(self, lenguaje, codigo, entrada=""):
        t = trazar(lenguaje, H + codigo if lenguaje == "cpp" else codigo, entrada)
        self.assertIsNotNone(t["error"])
        self.assertEqual(t["pasos"][-1]["error"], t["error"]["mensaje"])
        return t["error"]

    def test_los_dos_lenguajes(self):
        for n, (py, cpp, dice) in LOS_DOS.items():
            for lenguaje, codigo in [("python", py)] + [("cpp", cpp)] * (not falta()):
                with self.subTest(n, lenguaje=lenguaje):
                    e = self.falla(lenguaje, codigo)
                    self.assertIn(dice, e["mensaje"])

    def test_python(self):
        for n, (codigo, linea, dice) in {**PYTHON, **NOMBRES}.items():
            with self.subTest(n):
                e = self.falla("python", codigo)
                self.assertEqual(e["linea"], linea)
                self.assertIn(dice, e["mensaje"])

    @unittest.skipIf(falta(), falta() or "")
    def test_cpp(self):
        for n, (codigo, linea, dice) in CPP.items():
            with self.subTest(n):
                e = self.falla("cpp", codigo)
                self.assertEqual(e["linea"], linea)
                self.assertIn(dice, e["mensaje"])

    def test_si_no_se_sabe_no_se_dice(self):
        for (lenguaje, codigo), dice in CALLA.items():
            if lenguaje == "python" or not falta():
                with self.subTest(codigo):
                    self.assertEqual(self.falla(lenguaje, codigo, "9 1\n")["mensaje"], dice)
