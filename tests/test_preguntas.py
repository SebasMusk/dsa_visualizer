"""«Pregúntame»: qué se pregunta antes de cada línea, y qué se da por bueno. web/preguntas.js."""
import json
import shutil
import subprocess
import unittest
from collections import Counter
from pathlib import Path

from cpp import falta
from tests.test_visor import dibuja
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
WEB = Path(__file__).resolve().parent.parent / "web"
PY = """
from heapq import heappush, heappop
from collections import deque
a = list(map(int, input().split()))
mejor = 0
for i, x in enumerate(a):
    if x > mejor:
        mejor = x
visto = {}
cola = [(3, 1), (5, 2), (4, 0)]
while cola:
    d, u = heappop(cola)
    visto[u] = d
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
s = fib(3)
"""


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Preguntas(unittest.TestCase):
    maxDiff = None

    def pregunta(self, lenguaje, codigo, entrada="", contesta="bien"):
        t = {**trazar(lenguaje, codigo, entrada), "contesta": contesta}
        self.assertIsNone(t["error"])
        r = dibuja({"t": t})["t"]
        self.assertEqual(r["mal"], [])
        return r["examen"]

    def test_python(self):
        q = self.pregunta("python", PY, "3 1 4 1 5")
        self.assertEqual(q, [["if x > mejor:", "si", "", "false"], ["if x > mejor:", "si", "", "true"],                              # la primera vez no pregunta: sirve de ejemplo
                             ["d, u = heappop(cola)", "saca", "cola", "3 1"], ["d, u = heappop(cola)", "saca", "cola", "4 0"],       # con uno solo dentro no hay nada que pensar
                             ["if n < 2:", "si", "", "false"], ["if n < 2:", "si", "", "true"],
                             ["return fib(n - 1) + fib(n - 2)", "devuelve", "fib(n=2)", "1"], ["return fib(n - 1) + fib(n - 2)", "devuelve", "fib(n=3)", "2"]])

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_cpp(self):
        codigo = H + """
int main() {
    int n, w; cin >> n >> w;
    vector<int> p(n), v(n);
    for (int i = 0; i < n; i++) cin >> p[i] >> v[i];
    vector<vector<int>> dp(n + 1, vector<int>(w + 1));
    for (int i = 1; i <= n; i++)
        for (int j = 0; j <= w; j++) {
            dp[i][j] = dp[i - 1][j];
            if (j >= p[i - 1])
                dp[i][j] = max(dp[i][j], dp[i - 1][j - p[i - 1]] + v[i - 1]);
        }
    queue<int> q;
    for (int i = 0; i < n; i++) q.push(p[i]);
    int total = 0;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        total += u * u;
    }
    long long grande = 1000000;
    for (int i = 0; i < 40; i++) grande = grande * 7 % 1000000007;
    cout << dp[n][w] + total;
}"""
        q = self.pregunta("cpp", codigo, "3 5\n2 3\n1 2\n3 4\n")
        self.assertEqual(q, [["if (j >= p[i - 1])", "si", "", "false"], ["if (j >= p[i - 1])", "si", "", "true"],
                             ["dp[i][j] = max(dp[i][j], dp[i - 1][j - p[i - 1]] + v[i - 1]);", "vale", "dp[i][j]", "3"], ["dp[i][j] = max(dp[i][j], dp[i - 1][j - p[i - 1]] + v[i - 1]);", "vale", "dp[i][j]", "3"],
                             ["int u = q.front();", "saca", "q", "2"], ["int u = q.front();", "saca", "q", "1"],
                             ["total += u * u;", "vale", "total", "5"], ["total += u * u;", "vale", "total", "14"]])      # «grande» no se pregunta: es cosa de calculadora
        self.assertFalse(any("grande" in x[0] or "q.empty" in x[0] for x in q))
        # Si se falla, se sigue preguntando por la misma línea, pero no para siempre.
        veces = Counter(x[0] for x in self.pregunta("cpp", codigo, "3 5\n2 3\n1 2\n3 4\n", "mal"))
        self.assertEqual((veces["if (j >= p[i - 1])"], veces["dp[i][j] = max(dp[i][j], dp[i - 1][j - p[i - 1]] + v[i - 1]);"]), (6, 6))

    def test_devuelve_varios(self):
        """Si devuelve una pareja o un struct de números, se contestan todos, sin paréntesis ni nada."""
        q = self.pregunta("python", "def parte(a, b):\n    return a // b, a % b\nfor k in (17, 23, 9):\n    c, r = parte(k, 5)\n")
        self.assertEqual([x for x in q if x[1] == "devuelve"], [["return a // b, a % b", "devuelve", f"parte(a={a}, b=5)", vale] for a, vale in ((23, "4 3"), (9, "1 4"))])
        if not falta():
            q = self.pregunta("cpp", H + "struct P { int x, y; };\nP resta(P a, P b) { return {a.x - b.x, a.y - b.y}; }\nint main() {\n    P o{0, 0};\n    for (int i = 1; i < 4; i++)\n        o = resta(o, {i, 2});\n}\n")
            self.assertEqual([x[2:] for x in q if x[1] == "devuelve"], [["resta(a={-1,-2}, b={2,2})", "-3 -4"], ["resta(a={-3,-4}, b={3,2})", "-6 -6"]])

    def test_acierta(self):
        """Lo que se da por bueno: da igual cómo se separe, y las comillas."""
        casos = [([7], "7", True), ([7], " 7 ", True), ([7], "+7", True), ([7], "8", False), ([7], "", False), ([7], "siete", False), ([-3], "−3", True), ([-3], "-3", True), ([-3], "3", False),
                 ([3, 5], "3 5", True), ([3, 5], "(3, 5)", True), ([3, 5], "3,5", True), ([3, 5], "5 3", False), ([3, 5], "3", False), (["a"], "a", True), (["a"], "'a'", True), (["a"], "b", False),
                 (["("], "(", True), (["("], ")", False), (["a b"], "a b", True), (["x", 2], "x 2", True), ([True], True, True), ([True], False, False), ([True], "", False)]
        guion = "const Lupa={};" + (WEB / "preguntas.js").read_text(encoding="utf-8") + "\nconsole.log(JSON.stringify(JSON.parse(process.argv[1]).map(([v, t]) => Preguntas.acierta({vale: v}, t))));"
        r = subprocess.run(["node", "-e", guion, json.dumps([c[:2] for c in casos])], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.stderr, "")
        self.assertEqual([(*c[:2], x) for c, x in zip(casos, json.loads(r.stdout))], casos)


if __name__ == "__main__":
    unittest.main()
