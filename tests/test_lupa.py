"""La línea que acaba de correr, con lo que valía cada cosa: web/lupa.js."""
import shutil
import unittest

from cpp import falta
from tests.test_visor import dibuja
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Lupa(unittest.TestCase):
    maxDiff = None

    def en(self, lenguaje, codigo, espera, decide):
        """`espera`: lo primero que se enseña arriba de cada línea que empiece así, y None si no hay nada que enseñar. `decide`: lo que se pone junto a un if."""
        t = {**trazar(lenguaje, codigo), "lupa": 1}
        self.assertIsNone(t["error"])
        r = dibuja({"t": t})["t"]
        for quiere, hay in (espera, [(x[0], " ".join(x[1]).strip()) for x in r["lupa"]]), (decide, [(x[0], f"{x[1]} {x[2]}".strip()) for x in r["decide"]]):
            for linea, que in quiere.items():
                with self.subTest(linea):
                    self.assertEqual(next((" ".join(x.split()) for l, x in hay if t["codigo"][l - 1].strip().startswith(linea)), None), que)

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_lo_que_hay_detras_de_un_puntero(self):
        self.en("cpp", H + """
int main() {
    vector<int> v = {4, 7};
    set<int> c = {3, 8};
    int s = 0, k = 5, *p = &k;
    for (auto it = v.begin(); it != v.end(); ++it) {
        if (*it > 6) s = s * *p + 1;
        s += *it;
    }
    auto q = c.lower_bound(5);
    s = 2 * *q - k;
    if (p == &s) s = 1;
    *p = s;
}""", {"if (*it > 6)": "7 > 6 ✓ s = 4 * 5 + 1 → 21", "s += *it": "s += 4 → 4", "s = 2 * *q": "s = 2 * 8 - 5 → 11", "*p = s": None}, {"if (*it > 6)": "4 > 6 ✗"})

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_cpp(self):
        self.en("cpp", H + """
const int MOD = 1e9 + 7;
struct N { int val; N* sig; };
int doble(int x) { return 2 * x; }
int cuenta(vector<int>& lista, int k) {
    int n = 0;
    for (int x : lista) if (x > k) n++;
    if (lista[n - n] < 0 || k == 4)
        n = n + lista[0];
    return n;
}
int main() {
    vector<vector<int>> dp(2, vector<int>(4));
    vector<int> a = {5, 3, 8, 3}, veces(26);
    string s = "hola";
    int i = 1, j = 2, w = 1, r = 0;
    dp[0][1] = 4;
    dp[i][j] = max(dp[i - 1][j], dp[i-1][j-w] + a[i]);
    if (a[j] > a[i]) swap(a[i], a[j]);
    if (a[j] < a[i]) r = a[i] * 10;
    r += a[0];
    r = (r * w + s[1] - 'a') % MOD;
    j = i;
    int m = (0 + 7) / 2;
    int k = doble(a[1]) + 1;
    int p = 1, q = p + 2;
    a[p++] = a[0] + 1;
    int mask = 5;
    if (mask >> i & 1) mask = 0;
    if (!veces[s[0] - 'a']) r = 0;
    deque<pair<int, int>> cola = {{3, 4}};
    if (cola.front().second <= (int)a.size() - 1) k++;
    while (r * r <= 5) {
        r++;
    }
    for (int d = 2; d * d <= 10; d++) {
        k -= d;
    }
    for (int d = 0; d < 2; d++) k -= d;
    auto suma = [&](int x) { return x + r; };
    N* nodo = new N{4, nullptr};
    nodo->val = nodo->val * 2;
    while (nodo && nodo->val != 8) nodo = nodo->sig;
    cout << suma(1) + k + cuenta(a, 4) + m + q;
}""", {"dp[i][j]": "dp[1][2] = max(0 , 4 + 3 ) → 7", "if (a[j] > a[i])": "8 > 3 ✓", "if (a[j] < a[i])": "3 < 8 ✓ r = 8 * 10 → 80", "r += a[0]": "r += 5 → 85", "r = (r * w": "r = (85 * 1 + 'o' - 'a') % MOD → 99",
              "j = i": None, "int m": None, "int k = doble": "k = doble(8 ) + 1 → 17", "int p": None, "a[p++]": "a[p++] = 5 + 1 → 6", "for (int d = 2": "2 * 2 <= 10", "for (int d = 0": "k -= 1 → 11", "auto suma": None,
              "nodo->val": "nodo->val = 4 * 2 → 8", "n = n + lista": "n = 2 + 5 → 7", "for (int x : lista)": "5 > 4 ✓"},
             {"if (a[j] > a[i])": "8 > 3 ✓", "if (mask": "101₂ >> 1 & 1 ✗", "if (!veces": "!veces['h' - 'a'] ✓", "if (cola": "4 <= 4 - 1 ✗", "if (lista[n - n]": "5 < 0 || 4 == 4 ✓"})

    def test_python(self):
        self.en("python", """
def suma(a, k):
    t = 0
    t = a[k] + a[-1]
    return t
a = [5, 3, 8]
INF = 10**9
d = {'x': 2}
n, m = 18, 12
i, letras = 1, '27'
n, m = m, n % m
if a[i] < a[i + 1] and not d['x'] == 3:
    n = n * 2
if i < len(a) - 1:
    a[i] = a[i] if i > 5 else -a[0]
v = sum(x for x in a if x > i)
a[i], a[i + 1] = a[i + 1], a[i] + 1
c = letras[0]
r = int(c) + min(a[2], INF)
d['x'] += len(a)
b = [i * 2 for i in range(3)]
r = suma(a, i)
mejor = max(a, key=lambda t: -t)
class Caja:
    def __init__(self, n):
        self.v = [n] * n
        self.v[0] = self.v[1] + n
        if any(self.v[i] > n for i in range(n)):
            self.v[1] = 0
Caja(3)
""", {"t = a[k]": "t = 8 + (-4) → 4", "n, m = m": "n, m = 12, 18 % 12 → 12, 6", "n = n * 2": "n = 12 * 2 → 24", "a[i] = a[i] if": "a[1] = 3 if 1 > 5 else -5 → -5", "v = sum": "v = sum(x for x in a if x > 1) → 13",
      "a[i], a[i + 1]": "a[1], a[1 + 1] = 8 , -5 + 1 → 8, -4", "c =": None, "r = int": "r = int('2') + min(-4, INF) → -2", "d['x']": "d['x'] += 3 → 5", "b =": None, "r = suma": "r = suma(a, 1) → 4", "mejor": None, "INF": None, "self.v[0]": "self.v[0] = 3 + 3 → 6"},
                {"if a[i]": "3 < 8 and not 2 == 3 ✓", "if i < len": "1 < 3 - 1 ✓", "if any": "any(self.v[i] > 3 for i in range(3)) ✓"})

    def decide(self, lenguaje, codigo):
        """{principio de la línea: lo que se ha puesto junto a ella cada vez}"""
        t, res = {**trazar(lenguaje, codigo), "lupa": 1}, {}
        self.assertIsNone(t["error"])
        for linea, con, que in dibuja({"t": t})["t"]["decide"]:
            res.setdefault(" ".join(t["codigo"][linea - 1].split()[:3]), []).append(f"{con} {que}".strip())
        return res

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_bucles_cpp(self):
        codigo = H + """
int main() {
    int l = 0, r = 3, x = 7, s = 0, t = 3, suma = 0;
    vector<int> a = {1, 5, 7, 9}, veces(10);
    while (l < r) {
        int m = (l + r) / 2;
        if (a[m] < x) l = m + 1;
        else r = m;
    }
    while (a[s] < 7) s++;
    while (s < 4) {
        if (a[s] == 9) break;
        s++;
    }
    while (t--) x += t;
    for (int y : a) veces[y]++;
    for (int y : a) suma += y * 2;
    for (int i = 3; i >= 0; i--) if (a[i] % 3 == 0) x = a[i] - i;
    for (int& y : a) y = y - 1;
    for (t = 2; t > 0; t--) for (int i = 0; i < 2; i++) suma -= a[i] * t;
    while (r > 0) if (a[--r] > 3) x = 0;
    cout << l << x;
}"""
        self.en("cpp", codigo, {"while (a[s] < 7)": "1 < 7 ✓", "while (t--)": None, "for (int y : a) veces": "veces[1]++ → 1", "for (int y : a) suma": "suma += 1 * 2 → 2",
                                "for (int i = 3": "9 % 3 == 0 ✓ x = 9 - 3 → 6", "for (int& y": "y = 1 - 1 → 0", "for (t = 2": "suma -= 4 * 2 → 36", "while (r > 0)": "4 > 3 ✓"}, {})
        d = self.decide("cpp", codigo)
        self.assertEqual({k: d.get(k) for k in ("while (l <", "while (a[s] <", "while (s <", "while (t--) x", "for (int i", "while (r >")},
                         {"while (l <": ["0 < 3 ✓", "2 < 3 ✓", "2 < 2 ✗"], "while (a[s] <": ["1 < 7 ✓", "5 < 7 ✓", "7 < 7 ✗"], "while (s <": ["2 < 4 ✓", "3 < 4 ✓"],       # de este sale con el break
                          "while (t--) x": None, "for (int i": ["9 % 3 == 0 ✓", "7 % 3 == 0 ✗", "5 % 3 == 0 ✗", "1 % 3 == 0 ✗"], "while (r >": ["4 > 3 ✓", "0 > 3 ✗"]})

    def test_bucles_python(self):
        self.assertEqual(self.decide("python", """
a = [1, 5, 7, 9]
l, r, x = 0, 3, 7
while l < r:
    m = (l + r) // 2
    if a[m] < x:
        l = m + 1
    else:
        r = m
while True:
    x -= 3
    if x < 0: break
while (l >= 0 and
       a[l] > 5):
    l -= 1
while a:
    a.pop()
    if len(a) == 2:
        break
"""), {"while l <": ["0 < 3 ✓", "2 < 3 ✓", "2 < 2 ✗"], "if a[m] <": ["5 < 7 ✓", "7 < 7 ✗"], "while (l >=": ["✓", "✗"], "while a:": ["✓", "✓"], "if len(a) ==": ["3 == 2 ✗", "2 == 2 ✓"]})

    def test_con_dos_objetos(self):
        """En un método, p es la del objeto con el que se le ha llamado, aunque haya otro de la misma clase."""
        python = "class DSU:\n    def __init__(self, v):\n        self.p = v\n        self.n = len(v)\n    def busca(self, x):\n        while self.p[x] != x:\n            x = self.p[x]\n        y = x + self.n\n        return y\nrojo, azul = DSU([2, 0, 2]), DSU([1, 1, 1, 1])\na = rojo.busca(1)\nb = azul.busca(3)\n"
        cpp = H + "struct DSU {\nvector<int> p;\nint n;\nDSU(vector<int> v) : p(v), n(v.size()) {}\nint busca(int x) {\nwhile (p[x] != x) {\nx = p[x];\n}\nint y = x + n;\nreturn y;\n}\n};\nint main() {\nDSU rojo({2, 0, 2}), azul({1, 1, 1, 1});\nint a = rojo.busca(1);\nint b = azul.busca(3);\n}"
        for lenguaje, codigo in (("python", python), ("cpp", cpp)):
            if lenguaje == "cpp" and falta():
                continue
            with self.subTest(lenguaje):
                r = dibuja({"t": {**trazar(lenguaje, codigo), "lupa": 1}})["t"]
                self.assertEqual([f"{x[1]} {x[2]}" for x in r["decide"]], ["0 != 1 ✓", "2 != 0 ✓", "2 != 2 ✗", "1 != 3 ✓", "1 != 1 ✗"])
                self.assertEqual([" ".join(" ".join(x[1]).split()) for x in r["lupa"]], ["y = 2 + 3 → 5", "y = 1 + 4 → 5"])


if __name__ == "__main__":
    unittest.main()
