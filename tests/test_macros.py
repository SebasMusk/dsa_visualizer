"""Las macros de las plantillas de concurso. Una macro puede esconder media instrucción, y una sonda puesta donde no toca cambiaría lo
que hace el programa: aquí se comprueba que la salida es la de verdad y que se ven las variables."""
import unittest

from cpp import falta
from cpp.instrumentar import Instrumentador
from traza import NoCompila, trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
# nombre → (programa, entrada, salida, variables que se tienen que ver)
MACROS = {
    "tipos": ("""#define ll long long
#define vi vector<int>
#define vt vector
#define pii pair<int, int>
#define INF 1000000000
#define N 105
#define MAL 5;
ll a[N], s = INF, *p = a;
vi v(3), w;
vt<vt<int>> g(2);
map<ll, pii> m;
int k = MAL
int main() { a[1] = 4; s -= p[1]; v[2] = 1; w.push_back(k); g[1].push_back(2); m[s] = {1, 2}; k++; ll t = a[1]; cout << s << t << k; }""", "", "99999999646", "a s p v w g m k t"),
    "int es long long": ("#define int long long\nint a[5], b;\nint32_t main() { int n = 3; a[1] = n; b = 1e18; cout << a[1] + b; }", "", "1000000000000000003", "a b n"),
    "todos los casos": ("""#define test ll t; cin >> t; while (t--)
#define ll long long
#define fast ios_base::sync_with_stdio(false); cin.tie(NULL);
void solve() { ll n; cin >> n; cout << n * 2 << endl; }
int main() {
    fast
    test {
        solve();
    }
}""", "3\n1 2 3\n", "2 4 6", "t n"),
    "casos sin llaves": ("void solve() { int n; cin >> n; cout << n + 1 << ' '; }\n#define w(t) int t; cin >> t; while (t--)\nint main() {\n    w(t) solve();\n    int fin = 7;\n    cout << fin;\n}", "3\n1 2 3\n", "2 3 4 7", "t n fin"),
    "casos con for": ("#define CASOS int tt; cin >> tt; for (int caso = 1; caso <= tt; caso++)\nint main() {\n    CASOS {\n        int n; cin >> n;\n        if (n == 2) continue;\n        cout << caso << ':' << n << ' ';\n    }\n}", "3\n1 2 3\n", "1:1 3:3", "tt caso n"),
    "elif": ("#define elif else if\nint main() {\n    int n, s = 0; cin >> n;\n    for (int i = 0; i < n; i++) if (i % 3 == 0) s++; elif (i % 3 == 1) s += 10; else s += 100;\n"
             "    if (n > 9) { s++; }\n    elif (n > 5) { s += 1000; n--; }\n    elif (n > 3) s = 0;\n    cout << s << ' ' << n;\n}", "6\n", "1222 5", "n s i"),
    "en castellano": ("#define si if\n#define sino else\n#define mientras while\n#define entero int\n#define devuelve return\nentero f(entero x) { si (x < 2) devuelve 1; sino devuelve x * f(x - 1); }\n"
                      "entero main() {\n    entero n = 5, c = 0;\n    mientras (n > 0) { si (n % 2) c++; sino { c += f(n); } n--; }\n    cout << c;\n}", "", "29", "n c x"),
    "leer": ("#define LEE(x) int x; cin >> x;\n#define in(a, n) for (int i = 0; i < n; i++) cin >> a[i];\n#define vin(a, n) vector<int> a(n); in(a, n)\n#define out(a) for (auto& x : a) cout << x << ' '; cout << '|';\n"
             "int main() {\n    LEE(n)\n    vin(a, n)\n    vin(b, n);\n    LEE(k);\n    for (int i = 0; i < n; i++) a[i] += b[i] * k;\n    out(a)\n    if (n > 2) out(b)\n    for (int q = 0; q < 2; q++) out(a);\n}",
             "3\n1 2 3\n4 5 6\n10\n", "41 52 63 |4 5 6 |41 52 63 41 52 63 |", "n a b k"),
    # if (x) DOS(…);  La segunda instrucción de la macro queda fuera del if. Es un error muy típico, y hay que verlo tal cual.
    "solo la primera": ("#define DOS(a, b) a = 1; b = 2\nint main() {\n    int x = 0, y = 0, z = 0;\n    if (z) DOS(x, y);\n    cout << x << y;\n}", "", "02", "x y z"),
    "intercambiar": ("#define SWAP(a, b) do { int t = a; a = b; b = t; } while (0)\n#define CHMAX(a, b) if ((a) < (b)) (a) = (b)\nint main() {\n    int a = 3, b = 7, m = 0;\n    if (a < b) SWAP(a, b); else SWAP(b, a);\n"
                     "    CHMAX(m, a);\n    for (int i = 0; i < 3; i++) CHMAX(m, i * 9);\n    if (a > 9) CHMAX(m, 100); else m++;\n    cout << a << b << m;\n}", "", "7318", "a b m i"),
    "salir con una macro": ("#define RET(x) { cout << x << ' '; return; }\n#define SI RET(\"SI\")\n#define NO RET(\"NO\")\nvoid solve() { int n; cin >> n; if (n % 2) NO if (n > 10) SI\n    for (int i = 0; i < n; i++) if (i * i == n) SI\n    NO }\n"
                            "int main() { int t; cin >> t; while (t--) solve(); }", "4\n3 12 4 6\n", "NO SI SI NO", "t n i"),
    "bucles": ("#define FOR(i, a, b) for (int i = (a); i <= (b); ++i)\n#define REP(i, n) FOR(i, 0, (n) - 1)\n#define EACH(x, a) for (auto &x : a)\n#define PARES(i, n) REP(i, n) if (i % 2 == 0)\nint main() {\n    int n = 3, s = 0;\n    vector<vector<int>> g(n);\n"
               "    REP(i, n) REP(j, i) g[i].push_back(j);\n    REP(i, n) { EACH(x, g[i]) x++; }\n    PARES(k, 5) s += k;\n    PARES(k, 5) s++; else s += 100;\n    cout << s << g[2][1];\n}", "", "2092", "n s g i j x k"),
    "dos bucles en una": ("#define CASILLAS(i, j, n, m) for (int i = 0; i < n; i++) for (int j = 0; j < m; j++)\nint a[3][4];\nint main() {\n    int s = 0;\n    CASILLAS(i, j, 3, 4) a[i][j] = i * j;\n    CASILLAS(f, c, 3, 4) {\n        if (f == c) continue;\n        s += a[f][c];\n    }\n    cout << s;\n}", "", "13", "s a i j f c"),
    "llaves": ("#define BEGIN {\n#define END }\nint doble(int x) { int y = 2 * x; return y; }\nint main() BEGIN int x = 3; if (x) BEGIN x++; END else x--; cout << doble(x); END", "", "8", "x y"),
    "dentro de las cuentas": ("#define mid ((lo + hi) / 2)\n#define ok(x) ((x) * (x) >= n)\n#define mem(a, v) memset(a, v, sizeof a)\nint d[4];\nint main() { int n = 50, lo = 0, hi = 50; mem(d, -1); while (lo < hi) if (ok(mid)) hi = mid; else lo = mid + 1; cout << lo + d[0]; }", "", "7", "n lo hi d"),
}


@unittest.skipIf(falta(), falta() or "")
class Macros(unittest.TestCase):
    def test_hacen_lo_mismo(self):
        for nombre, (codigo, entrada, salida, ven) in MACROS.items():
            with self.subTest(nombre):
                t = trazar("cpp", H + codigo, entrada)
                self.assertEqual((t["error"], t["salida"].split()), (None, salida.split()))
                self.assertLessEqual(set(ven.split()), {n for p in t["pasos"] for n in p.get("cambia", ())})

    def test_si_las_sondas_estorban(self):
        """Antes que decir que un programa está mal cuando no lo está, se quitan las sondas de donde estorban."""
        codigo = H + "int suma(int a, int b) {\n    int s = a + b;\n    return s;\n}\nint main() {\n    int t = 0;\n    for (int i = 0; i < 3; i++) t = suma(t, i);\n    cout << t;\n}\n"
        pon = Instrumentador.pon
        for sobra, por, ciegas in (("vz_ret<", "nada<", []), ('("suma")', "(suma", ["suma"]), ("vz_step", "nada", ["suma", "main"])):
            with self.subTest(sobra):
                Instrumentador.pon = lambda self, donde, texto: pon(self, donde, texto.replace(sobra, por))
                try:
                    t = trazar("cpp", codigo)
                finally:
                    Instrumentador.pon = pon
                self.assertEqual((t["error"], t["salida"], t.get("a_ciegas", [])), (None, "3", ciegas))

    def test_falta_escribirla(self):
        for codigo, linea, que in (("void f(int);\nint main() {\n    f(3);\n}\n", 3, "f(int)"), ("struct S { int g(int a); };\nint main() {\n    S s;\n    cout << s.g(2);\n}\n", 3, "S::g(int)")):
            with self.assertRaises(NoCompila) as e:
                trazar("cpp", H + codigo)
            self.assertEqual((e.exception.linea, e.exception.mensaje), (linea, f"«{que}» está declarada, pero falta escribirla"))


if __name__ == "__main__":
    unittest.main()
