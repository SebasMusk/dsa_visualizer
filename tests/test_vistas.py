"""Qué dibujo le toca a cada variable: por lo que hace el código, no por cómo se llama."""
import unittest

from cpp import falta
from traza import trazar
from vistas.aprender import MINIMO, Consejero, Ejemplo, evalua

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
# (dibujo esperado, variable, programa). Los nombres están puestos a mala idea.
PYTHON = [
    ("bosque", "zz", "zz = [0, 0, 1, 2]\ndef f(q):\n    while zz[q] != q:\n        q = zz[q]\n    return q\nf(3)\nzz[2] = 0\n"),
    ("bosque", "e", "e = [-1] * 4\ndef r(x):\n    if e[x] < 0:\n        return x\n    e[x] = r(e[x])\n    return e[x]\ne[2] = 1\nr(2)\n"),
    ("fenwick", "k", "k = [0] * 9\nw = 3\nwhile w < 9:\n    k[w] += 1\n    w += w & -w\n"),
    ("segmentos", "h", "h = [0] * 16\np = 13\nh[p] = 5\nwhile p > 1:\n    p //= 2\n    h[p] = h[2 * p] + h[2 * p + 1]\n"),
    ("grafo", "conexiones", "conexiones = [[] for _ in range(4)]\nfor a, b in ((1, 2), (2, 3), (1, 3)):\n    conexiones[a].append(b)\ns = [0] * 4\nfor x in range(4):\n    for y in conexiones[x]:\n        s[y] = s[x] + 1\n"),
    ("rejilla", "m", "m = [[0] * 3 for _ in range(3)]\nfor i in range(3):\n    for j in range(3):\n        m[i][j] = i * j\n"),
    (None, "parent", "parent = [0, 5, 2, 7]\nfor i in range(4):\n    parent[i] += 1\n"),                      # se llama parent, pero no lo es
    (None, "cnt", "cnt = [0] * 10\nn = 90210\nwhile n:\n    cnt[n % 10] += 1\n    n //= 10\n"),         # n //= 10 no recorre cnt
    ("oculta", "dx", "dx = [1, -1, 0, 0]\nx = 5\nfor i in range(4):\n    x += dx[i]\n"),
    ("bosque", "q", "q = [0, 0] + list(map(int, '1 1 3 3 5'.split()))\nw = [1] * 7\nfor i in range(6, 1, -1):\n    w[q[i]] += w[i]\n"),          # cada uno, lo suyo al de arriba
    (None, "a", "a = [0, 0] + list(map(int, '1 1 3 3 5'.split()))\nw = [1] * 7\nc = [0] * 7\nfor i in range(1, 7):\n    c[a[i]] += w[i]\n"),     # contar cuántos hay de cada uno
]
CPP = [
    ("bosque", "q.a", H + "struct Q{ vector<int> a; Q(int n):a(n,-1){} int f(int x){ return a[x]<0?x:a[x]=f(a[x]); } }; int main(){ Q q(5); q.a[1]=0; q.f(1); }"),
    ("fenwick", "t", H + "int t[50]; int main(){ for(int i=3;i<50;i+=i&-i) t[i]++; }"),
    ("fenwick", "s", H + "int main(){ vector<int> s(9); for(int p=2;p<9;p|=p+1) s[p]++; }"),
    ("segmentos", "t", H + "int t[40]; void b(int v,int l,int r){ if(l==r){ t[v]=l; return; } int m=(l+r)/2, iz=2*v, de=2*v+1; b(iz,l,m); b(de,m+1,r); t[v]=t[iz]+t[de]; } int main(){ b(1,0,5); }"),
    ("trie", "to", H + "int to[50][26],c=1; int main(){ for(string s:{\"ab\",\"ac\"}){ int u=0; for(char x:s){ if(!to[u][x-'a']) to[u][x-'a']=c++; u=to[u][x-'a']; } } }"),
    ("rejilla", "up", H + "int up[9][3]; int main(){ for(int v=1;v<9;v++) up[v][0]=v/2; for(int j=1;j<3;j++) for(int v=1;v<9;v++) up[v][j]=up[up[v][j-1]][j-1]; int u=8; for(int j=2;j>=0;j--) u=up[u][j]; cout<<u; }"),
    ("grafo", "g", H + "int main(){ vector<pair<int,int>> g[5]; g[1].push_back({2,7}); g[2].push_back({3,1}); vector<int> d(5,99); d[1]=0; for(int u=1;u<4;u++) for(auto& e:g[u]){ int v=e.first; d[v]=min(d[v],d[u]+e.second); } cout<<d[3]; }"),
    (None, "padre", H + "int main(){ vector<int> padre{3,1,2}; sort(padre.begin(),padre.end()); int m=0; for(int i=0;i<3;i++) m=max(m,padre[i]); cout<<m; }"),
]


class Reglas(unittest.TestCase):
    def comprueba(self, lenguaje, casos):
        for esperado, variable, codigo in casos:
            with self.subTest(variable, codigo=codigo[:60]):
                t = trazar(lenguaje, codigo)
                self.assertIsNone(t["error"])
                self.assertEqual(t["variables"][variable].get("vista"), esperado, t["variables"][variable])

    def test_python(self):
        self.comprueba("python", PYTHON)

    @unittest.skipIf(falta(), falta() or "")
    def test_cpp(self):
        self.comprueba("cpp", CPP)

    def test_senala_solo_donde_toca(self):
        """La i del primer bucle no señala lo que se indexa en el segundo."""
        t = trazar("python", "a = [1, 2, 3]\nb = [4, 5, 6]\nfor i in range(3):\n    a[i] += 1\nfor i in range(3):\n    b[i] += 1\n")
        self.assertEqual((t["variables"]["a"]["indices"], t["variables"]["b"]["indices"]), ({"i": [[3, 4]]}, {"i": [[5, 6]]}))

    def test_dentro_de_una_clase(self):
        """En la clase, las listas se llaman nivel y aristas. En la traza, d.nivel y d.aristas: las del objeto."""
        t = trazar("python", "class Flujo:\n    def __init__(self, n):\n        self.ady = [[] for _ in range(n)]\n        self.aristas = []\n        self.nivel = [-1] * n\n    def une(self, a, b, c):\n        self.ady[a].append(len(self.aristas))\n"
                   "        self.aristas.append([b, c])\n        self.ady[b].append(len(self.aristas))\n        self.aristas.append([a, 0])\n    def bfs(self, s):\n        self.nivel[s] = 0\n        cola = [s]\n        for u in cola:\n            for i in self.ady[u]:\n"
                   "                v, c = self.aristas[i]\n                if c and self.nivel[v] == -1:\n                    self.nivel[v] = self.nivel[u] + 1\n                    cola.append(v)\nd = Flujo(4)\nd.une(0, 1, 5)\nd.une(1, 2, 3)\nd.une(2, 3, 4)\nd.bfs(0)\n")
        self.assertIsNone(t["error"])
        d = t["variables"]["d.ady"]
        self.assertEqual((d["vista"], d["aristas_en"], d["visto"], d["esperan"]), ("grafo", "d.aristas", {"lista": "d.nivel", "vacio": -1}, {"cola": [[]]}))

    def test_otros_vertices(self):
        """lca(a, b) no toca el grafo, pero a y b son vértices: miran las mismas listas que la u del DFS. La k de una lista que no va por vértices, no."""
        t = trazar("python", "n, q = map(int, input().split())\nady = [[] for _ in range(n + 1)]\nfor _ in range(n - 1):\n    x, y = map(int, input().split())\n    ady[x].append(y)\n    ady[y].append(x)\npadre = [0] * (n + 1)\nprof = [0] * (n + 1)\n"
                   "def dfs(u, p):\n    padre[u] = p\n    for v in ady[u]:\n        if v != p:\n            prof[v] = prof[u] + 1\n            dfs(v, u)\ndfs(1, 0)\ndef lca(a, b):\n    while a != b:\n        if prof[a] < prof[b]:\n            a, b = b, a\n        a = padre[a]\n    return a\n"
                   "res = [0] * q\nfor k in range(q):\n    c, d = map(int, input().split())\n    res[k] = lca(c, d)\nprint(*res)\n", "5 2\n1 2\n1 3\n3 4\n3 5\n4 5\n2 5\n")
        self.assertEqual(t["salida"].split(), ["3", "1"])
        d = t["variables"]["ady"]
        self.assertEqual((d["vista"], sorted(d["recorre"])), ("grafo", ["a", "b", "u", "v", "x", "y"]))
        linea = 1 + next(i for i, li in enumerate(t["codigo"]) if "a = padre[a]" in li)
        self.assertTrue(any(a <= linea <= b for a, b in d["recorre"]["a"]))


def corpus_inventado(n):
    """n programas con dos listas: una normal y otra, llamada alturas, que la gente corrige a barras."""
    res = []
    for k in range(n):
        res += [Ejemplo(f"p{k}", "a", "", ("1d", "crece", "list"), "lista"), Ejemplo(f"p{k}", "alturas", "", ("1d", "fija", "list"), "barras")]
    return res


class Aprender(unittest.TestCase):
    def test_basta_una_correccion_para_una_plantilla(self):
        """Quien use el mismo struct lo verá ya como lo corrigió otra persona."""
        antes, uno = Consejero(), Consejero([Ejemplo("x.cpp", "v.h", "Hist", ("1d", "list"), "barras")])
        self.assertEqual(antes.propone("otro.h", "Hist", ["1d", "list"], None), {})
        r = uno.propone("otro.h", "Hist", ["1d", "list"], None)
        self.assertEqual((r["vista"], r["por"]), ("barras", "memoria"))

    def test_el_modelo_se_gana_el_puesto(self):
        pocos, muchos = corpus_inventado(10), corpus_inventado(MINIMO // 2 + 5)
        self.assertFalse(evalua(pocos)["activo"])                             # gana a las reglas, pero ha visto poco
        r = evalua(muchos)
        self.assertTrue(r["activo"])
        self.assertGreater(r["aciertos"]["modelo+memoria"], r["aciertos"]["reglas+memoria"])
        self.assertEqual(Consejero(muchos).propone("alturas", "", ["1d", "fija", "list"], None)["por"], "modelo")

    def test_si_no_gana_no_se_usa(self):
        iguales = [Ejemplo(f"p{k}", "a", "", ("1d", "list"), "lista") for k in range(MINIMO + 50)]
        self.assertFalse(evalua(iguales)["activo"])


if __name__ == "__main__":
    unittest.main()
