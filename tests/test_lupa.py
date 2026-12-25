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
              "j = i": None, "int m": None, "int k = doble": "k = doble(8 ) + 1 → 17", "int p": None, "a[p++]": "a[p++] = 5 + 1 → 6", "for (int d = 2": "2 * 2 <= 10", "for (int d = 0": None, "auto suma": None,
              "nodo->val": "nodo->val = 4 * 2 → 8", "n = n + lista": "n = 2 + 5 → 7", "for (int x : lista)": None},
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


if __name__ == "__main__":
    unittest.main()
