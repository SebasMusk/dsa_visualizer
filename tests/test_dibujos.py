"""Qué dibujo le toca a cada estructura, y que se pueda pintar en todos sus pasos.

Un caso por manera de escribirla. Si algo se dibuja mal, añade aquí el programa más pequeño que lo enseñe.
"""
import json
import shutil
import subprocess
import unittest

import galeria
from cpp import falta
from tests.test_visor import AQUI, dibuja
from traza import trazar
from vistas.reglas import DIBUJOS

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
CASOS = []


def caso(titulo, lenguaje, codigo, entrada="", **vistas):
    CASOS.append((titulo, lenguaje, H + codigo if lenguaje == "cpp" else codigo, entrada, vistas))


caso('viajante', 'python',
     'n = 4\n'
     'd = [[0, 3, 7, 4], [3, 0, 2, 9], [7, 2, 0, 5], [4, 9, 5, 0]]\n'
     'INF = 10**9\n'
     'dp = [[INF] * n for _ in range(1 << n)]\n'
     'dp[1][0] = 0\n'
     'for mask in range(1 << n):\n'
     '    for u in range(n):\n'
     '        if dp[mask][u] == INF or not mask >> u & 1:\n'
     '            continue\n'
     '        for v in range(n):\n'
     '            if mask >> v & 1:\n'
     '                continue\n'
     '            otra = mask | (1 << v)\n'
     '            dp[otra][v] = min(dp[otra][v], dp[mask][u] + d[u][v])\n'
     'print(min(dp[-1][u] + d[u][0] for u in range(n)))\n',
     '', dp='rejilla', d='rejilla')
caso('área', 'python',
     'n = int(input())\n'
     'p = [tuple(map(int, input().split())) for _ in range(n)]\n'
     'area = 0\n'
     'for i in range(n):\n'
     '    j = (i + 1) % n\n'
     '    area += p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1]\n'
     'print(abs(area) / 2)\n',
     '5\n0 0\n6 1\n7 5\n3 7\n-1 4\n', p='puntos')
caso('Aho-Corasick', 'cpp',
     'int to[99][26],link_[99],fin[99],n=1;\n'
     "void add(const string& s){ int u=0; for(char c:s){ int k=c-'a'; if(!to[u][k]) to[u][k]=n++; u=to[u][k]; } fin[u]++; }\n"
     'int main(){ int k; cin>>k; while(k--){ string s; cin>>s; add(s);} string t; cin>>t;\n'
     ' queue<int> q; for(int c=0;c<26;c++) if(to[0][c]) q.push(to[0][c]);\n'
     ' while(!q.empty()){ int u=q.front(); q.pop(); for(int c=0;c<26;c++){ int v=to[u][c]; if(v){ link_[v]=to[link_[u]][c]; q.push(v);} else to[u][c]=to[link_[u]][c]; } }\n'
     " int u=0,r=0; for(char c:t){ u=to[u][c-'a']; for(int v=u;v;v=link_[v]) r+=fin[v]; } cout<<r; }",
     '3\nab\nbab\nabc\nababc\n', to='trie')
caso('trie structs', 'cpp',
     'struct N{int next[26]; bool fin=false; N(){ memset(next,0,sizeof next);} };\n'
     'vector<N> t(1);\n'
     "void add(string s){ int u=0; for(char c:s){ int k=c-'a'; if(!t[u].next[k]){ t[u].next[k]=t.size(); t.emplace_back(); } u=t[u].next[k]; } t[u].fin=true; }\n"
     'int main(){ int n; cin>>n; while(n--){ string s; cin>>s; add(s);} int u=0; for(char c:string("sala")) u=t[u].next[c-\'a\']; cout<<t[u].fin; }',
     '4\ncasa\ncaso\nsol\nsala\n', t='trie')
caso('envolvente', 'cpp',
     'struct P{ long long x,y; };\n'
     'long long cruz(P o,P a,P b){ return (a.x-o.x)*(b.y-o.y)-(a.y-o.y)*(b.x-o.x); }\n'
     'int main(){ int n; cin>>n; vector<P> p(n); for(auto& q:p) cin>>q.x>>q.y; sort(p.begin(),p.end(),[](P a,P b){ return a.x<b.x||(a.x==b.x&&a.y<b.y); });\n'
     ' vector<P> h;\n'
     ' for(P q:p){\n'
     ' while(h.size()>=2&&cruz(h[h.size()-2],h.back(),q)<=0) h.pop_back();\n'
     ' h.push_back(q); }\n'
     ' cout<<h.size(); }',
     '8\n0 0\n2 1\n5 -2\n3 4\n7 1\n1 3\n6 5\n4 1\n', p='puntos', h='puntos')
caso('par más cercano', 'python',
     'pts = [(0, 0), (5, 4), (3, 1), (9, 6), (2, 7), (6, 5)]\n'
     'mejor = 10**18\n'
     'for i in range(len(pts)):\n'
     '    for j in range(i):\n'
     '        dx = pts[i][0] - pts[j][0]\n'
     '        dy = pts[i][1] - pts[j][1]\n'
     '        d = dx * dx + dy * dy\n'
     '        if d < mejor:\n'
     '            mejor = d\n'
     'print(mejor)\n',
     '', pts='puntos')

caso('pila y cola en un array', 'cpp',
     'int st[50], n = 0, c[50], h = 0, t = 0;\n'
     'int main(){ for(int i=1;i<5;i++) st[n++]=i;\n'
     ' while(n>0){ int x=st[--n]; if(x==3) st[n++]=9; }\n'
     ' c[t++]=1; while(h<t){ int u=c[h++]; if(u<6) c[t++]=u+1; } cout<<t; }',
     '', st='pila', c='lista')
caso('llamarse st no basta', 'cpp', 'int main(){ vector<int> st(8), q; st[3]=2; for(int i=0;i<4;i++) q.push_back(i); cout<<st[q[3]]; }', '', st='lista', q='lista')
caso('flujo con números de arista', 'cpp',
     'struct E{int v,cap;}; vector<E> es; vector<int> ady[9]; int niv[9];\n'
     'void une(int a,int b,int c){ ady[a].push_back(es.size()); es.push_back({b,c}); ady[b].push_back(es.size()); es.push_back({a,0}); }\n'
     'int dfs(int u){ int r=1;\n for(int i:ady[u]) if(es[i].cap>0&&!niv[es[i].v]){\n niv[es[i].v]=1; es[i].cap--; es[i^1].cap++; r+=dfs(es[i].v); }\n return r; }\n'
     'int main(){ une(1,2,3); une(2,3,1); une(1,3,2); niv[1]=1; cout<<dfs(1); }',
     '', ady='grafo', es='tabla')
caso('un mapa de listas no siempre es un grafo', 'python',
     'grupos, donde, dist = {}, {}, {"a": (0, None)}\n'
     'for i, s in enumerate(["eat", "tan", "tea"]):\n'
     '    k = "".join(sorted(s))\n'
     '    if k not in grupos:\n'
     '        grupos[k] = []\n'
     '        donde[k] = [i, i]\n'
     '    grupos[k].append(s)\n'
     '    donde[k][1] = i\n'
     'for x, y, w in [("a", "b", 3), ("b", "c", 1)]:\n'
     '    dist[y] = (dist[x][0] + w, x)\n'
     'ady = {1: [2, 3], 2: [1], 3: [1]}\n'
     'print(len(ady[1]))\n'
     'suma = {}\n'
     'for i in range(3):\n'
     '    for j in range(3):\n'
     '        suma[i * i + j * j] = (i, j)\n'                                        # {0: (0, 0), 1: (1, 0), 2: (1, 1), …}: que la i sea otra clave es casualidad
     'print(suma[5])\n',
     '', grupos='cubetas', donde='mapa', dist='mapa', ady='grafo', suma='mapa')
caso('vértices más allá de las filas usadas', 'cpp',
     'vector<int> g[50]; int h[50];\nvoid dfs(int u){ for(int v:g[u]){ h[v]=h[u]+1; dfs(v); } }\n'
     'int main(){ for(int i=2;i<=9;i++) g[i/2].push_back(i); dfs(1); cout<<h[9]; }',
     '', g='grafo')
# La misma arista con peso, guardada de las maneras que se ven por ahí. Del último vértice no sale nada, y no hay ninguna n que diga cuántos son
CORTO = """GUARDA
int d[1005];
int main() {
    memset(d, 63, sizeof d);
    for (auto [a, b, c] : vector<array<int, 3>>{{1, 2, 70}, {1, 3, 20}, {3, 2, 30}, {2, 4, 90}}) METE;
    queue<int> q;
    q.push(1);
    d[1] = 0;
    while (q.size()) {
        int u = q.front(); q.pop();
        for (auto &e : g[u]) if (d[u] + PESO < d[QUIEN]) { d[QUIEN] = d[u] + PESO; q.push(QUIEN); }
    }
    cout << d[4];
}
"""
for titulo, guarda, mete, peso, quien in (("el peso delante", "vector<pair<int, int>> g[1005];", "g[a].push_back({c, b})", "e.first", "e.second"),
                                          ("un array en vez de una pareja", "vector<array<int, 2>> g[1005];", "g[a].push_back({b, c})", "e[1]", "e[0]"),
                                          ("una tupla", "vector<tuple<int, int, int>> g[1005];", "g[a].push_back({7, b, c})", "get<2>(e)", "get<1>(e)"),
                                          ("un struct con el peso delante", "struct A { int peso, a; };\nvector<A> g[1005];", "g[a].push_back({c, b})", "e.peso", "e.a"),
                                          ("un vector dentro de otro", "vector<vector<int>> g[1005];", "g[a].push_back({c, b})", "e[0]", "e[1]"),
                                          ("un mapa de vecinos", "map<int, int> g[1005];", "g[a][b] = c", "e.second", "e.first")):
    caso("grafo: " + titulo, "cpp", CORTO.replace("GUARDA", guarda).replace("METE", mete).replace("PESO", peso).replace("QUIEN", quien), "", g="grafo")
caso("grafo: un diccionario de diccionarios", "python", """from collections import defaultdict, deque
g = defaultdict(dict)
for a, b, c in [("s", "a", 7), ("s", "b", 2), ("b", "a", 3), ("a", "t", 9)]:
    g[a][b] = c
d = {"s": 0}
q = deque(["s"])
while q:
    u = q.popleft()
    for v, c in g[u].items():
        if v not in d or d[u] + c < d[v]:
            d[v] = d[u] + c
            q.append(v)
print(d["t"])
""", "", g="grafo")
caso("la matriz de un Dijkstra sin cola", "cpp", """int g[505][505], d[505];
bool ya[505];
int main() {
    int n = 4;
    memset(g, 0x3f, sizeof g);
    memset(d, 0x3f, sizeof d);
    for (auto [a, b, c] : vector<array<int, 3>>{{1, 2, 70}, {1, 3, 20}, {3, 2, 30}, {2, 4, 90}}) g[a][b] = c;
    d[1] = 0;
    for (int i = 0; i < n; i++) {
        int t = -1;
        for (int j = 1; j <= n; j++) if (!ya[j] && (t == -1 || d[j] < d[t])) t = j;
        ya[t] = true;
        for (int j = 1; j <= n; j++) d[j] = min(d[j], d[t] + g[t][j]);
    }
    cout << d[4];
}
""", "", g="matriz")
caso("un DSU con nombres", "python", """padre = {}
def raiz(x):
    padre.setdefault(x, x)
    while padre[x] != x:
        padre[x] = padre[padre[x]]
        x = padre[x]
    return x
for a, b in [("ana", "luis"), ("eva", "ana"), ("pepe", "juan")]:
    padre[raiz(a)] = raiz(b)
print(raiz("eva"))
""", "", padre="bosque")
caso("un DSU con textos", "cpp", """map<string, string> p;
string raiz(string x) { if (p[x] == x) return x; return p[x] = raiz(p[x]); }
int main() {
    for (string s : {"ana", "luis", "eva"}) p[s] = s;
    p[raiz("ana")] = raiz("luis");
    p[raiz("eva")] = raiz("ana");
    cout << raiz("eva");
}
""", "", p="bosque")
caso("un trie con un mapa en cada nodo", "cpp", """struct N { map<char, int> h; bool fin = false; };
vector<N> t(1);
void mete(string s) { int u = 0; for (char c : s) { if (!t[u].h.count(c)) { t[u].h[c] = t.size(); t.emplace_back(); } u = t[u].h[c]; } t[u].fin = true; }
int main() { mete("sol"); mete("sal"); mete("solar"); cout << t.size(); }
""", "", t="trie")
caso("un triángulo de Pascal", "python", "t = [[1]]\nfor i in range(4):\n    t.append([1] + [t[i][j] + t[i][j + 1] for j in range(i)] + [1])\nprint(t[4][2])\n", "", t="rejilla")
caso("la memoria de una recursión", "cpp", """map<pair<int,int>, int> memo;
int f(int i, int j) {
    if (!i || !j) return 1;
    auto it = memo.find({i, j});
    if (it != memo.end()) return it->second;
    return memo[{i, j}] = f(i - 1, j) + f(i, j - 1);
}
int main() { cout << f(3, 3); }
""", "", memo="rejilla")
caso("parejas sueltas", "python", "m = {}\nfor x in (1, 50, 900):\n    m[x, x * x] = 1\nprint(len(m))\n", "", m="mapa")
caso("un laberinto en un solo texto", "python", "n, m = 2, 3\ng = '.#.' + '..#'\ns = 0\nfor i in range(n):\n    for j in range(m):\n        s += g[i * m + j] == '#'\nprint(s)\n", "", g="rejilla")
caso("una tabla dentro de un array de sobra", "cpp", "int n = 2, m = 3, g[10005];\nint main() { for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) g[i * m + j] = i + j; cout << g[5]; }", "", g="rejilla")
caso("direcciones con otro nombre", "cpp", """const int mx[4] = {0, 1, 0, -1}, my[4] = {1, 0, -1, 0};
int main() {
    vector<string> a{"..#", "..."};
    int n = 0;
    for (int d = 0; d < 4; d++) {
        int x = 1 + mx[d], y = 1 + my[d], i = 1, j = 1;
        int u = i + mx[d], v = j + my[d];
        if (u < 0 || v < 0 || u > 1 || v > 2) continue;
        n += a[u][v] == '.' && x + y;
    }
    cout << n;
}
""", "", mx="oculta", my="oculta", a="rejilla")
caso("una lista const con los datos", "cpp", "const int monedas[] = {1, 3, 4};\nint main() { vector<int> dp(7, 99); dp[0] = 0; for (int i = 1; i < 7; i++) for (int m : monedas) if (m <= i) dp[i] = min(dp[i], dp[i - m] + 1); cout << dp[6]; }", "", monedas="lista", dp="lista")
caso("make_heap", "cpp", "int main(){ vector<int> v{5,2,8,1};\n make_heap(v.begin(),v.end(),greater<int>());\n while(!v.empty()){\n pop_heap(v.begin(),v.end(),greater<int>());\n cout<<v.back();\n v.pop_back(); } }", "", v="monticulo")
caso("marcas de un byte", "cpp", """vector<int> g[1005];
char vis[1005];
vector<vector<char>> pisada(2, vector<char>(3));
void dfs(int u) { vis[u] = 1; for (int v : g[u]) if (!vis[v]) dfs(v); }
int main() { g[1] = {2, 3}; g[3] = {2}; dfs(1); pisada[1][2] = 1; cout << (int)vis[3] << (int)pisada[1][2]; }
""", "", g="grafo", vis="lista", pisada="rejilla")
# Un autómata de sufijos, de tres maneras: st con structs, con arrays y con objetos de Python
SUFIJOS = {
    "cpp struct": ("cpp", H + """
struct E { int len, link; map<char, int> next; };
int main() {
    string s; cin >> s;
    vector<E> st = {{0, -1, {}}};
    int last = 0;
    for (char c : s) {
        int cur = st.size(), p = last;
        st.push_back({st[last].len + 1, 0, {}});
        while (p != -1 && !st[p].next.count(c)) { st[p].next[c] = cur; p = st[p].link; }
        if (p != -1) {
            int q = st[p].next[c];
            if (st[q].len == st[p].len + 1) st[cur].link = q;
            else {
                int clone = st.size();
                st.push_back(st[q]); st[clone].len = st[p].len + 1;
                while (p != -1 && st[p].next[c] == q) { st[p].next[c] = clone; p = st[p].link; }
                st[q].link = st[cur].link = clone;
            }
        }
        last = cur;
    }
}"""),
    "cpp arrays": ("cpp", H + """
int st[60][26], link_[60], len[60], sz = 1, last = 0;
void mete(int c) {
    int cur = sz++, p = last;
    len[cur] = len[last] + 1;
    while (p != -1 && !st[p][c]) { st[p][c] = cur; p = link_[p]; }
    if (p != -1) {
        int q = st[p][c];
        if (len[q] == len[p] + 1) link_[cur] = q;
        else {
            int clone = sz++;
            memcpy(st[clone], st[q], sizeof st[q]); len[clone] = len[p] + 1; link_[clone] = link_[q];
            while (p != -1 && st[p][c] == q) { st[p][c] = clone; p = link_[p]; }
            link_[q] = link_[cur] = clone;
        }
    }
    last = cur;
}
int main() { link_[0] = -1; string s; cin >> s; for (char c : s) mete(c - 'a'); }"""),
    "python": ("python", """
class Estado:
    def __init__(self, len_):
        self.len = len_
        self.link = -1
        self.next = {}
st = [Estado(0)]
last = 0
for ch in input():
    cur, p = len(st), last
    st.append(Estado(st[last].len + 1))
    while p != -1 and ch not in st[p].next:
        st[p].next[ch] = cur
        p = st[p].link
    st[cur].link = 0
    if p != -1:
        q = st[p].next[ch]
        if st[q].len == st[p].len + 1:
            st[cur].link = q
        else:
            clone = len(st)
            st.append(Estado(st[p].len + 1))
            st[clone].next, st[clone].link = dict(st[q].next), st[q].link
            while p != -1 and st[p].next.get(ch) == q:
                st[p].next[ch] = clone
                p = st[p].link
            st[q].link = st[cur].link = clone
    last = cur
"""),
}


caso("rectas de un struct", "cpp", """struct R { long long m, c; long long en(long long x) const { return x * m + c; } };
int main() {
    vector<R> v = {{2, 1}, {-1, 9}};
    deque<R> cola;
    for (R r : v) cola.push_back(r);
    for (int x = 0; x < 5; x++) {
        while (cola.size() > 1 && cola[0].en(x) > cola[1].en(x)) cola.pop_front();
        cout << cola[0].en(x);
    }
}
""", v="rectas", cola="rectas")
caso("rectas en Python", "python", """def en(r, x):
    return r[0] * x + r[1]
rectas = [(2, 1), (-1, 9), (0, 4)]
for x in range(5):
    print(min(en(r, x) for r in rectas))
i = 0
while i < 2:
    print(en(rectas[i], 3))
    i += 1
""", rectas="rectas")
caso("un árbol de segmentos con una lista en cada nodo", "cpp", """int a[4] = {3, 1, 4, 2};
vector<int> t[16];
void crea(int p, int l, int r) {
    if (l == r) { t[p] = {a[l]}; return; }
    int m = (l + r) / 2;
    crea(2 * p, l, m);
    crea(2 * p + 1, m + 1, r);
    merge(t[2 * p].begin(), t[2 * p].end(), t[2 * p + 1].begin(), t[2 * p + 1].end(), back_inserter(t[p]));
}
int cuenta(int p, int l, int r, int x, int y, int k) {
    if (y < l || r < x) return 0;
    if (x <= l && r <= y) return upper_bound(t[p].begin(), t[p].end(), k) - t[p].begin();
    int m = (l + r) / 2;
    return cuenta(2 * p, l, m, x, y, k) + cuenta(2 * p + 1, m + 1, r, x, y, k);
}
int main() { crea(1, 0, 3); cout << cuenta(1, 0, 3, 1, 3, 2); }
""", t="segmentos")


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Dibujos(unittest.TestCase):
    def test_automata_de_sufijos(self):
        """A un estado se llega desde varios: se ven todas las letras, no solo la primera que llevó a él."""
        letras = {"0>1 a", "0>2 b", "1>2 b", "2>3 a", "1>4 a", "3>4 a"}
        trazas = {k: trazar(lenguaje, codigo, "abaa") for k, (lenguaje, codigo) in SUFIJOS.items() if lenguaje == "python" or not falta()}
        for k, r in dibuja(trazas).items():
            with self.subTest(k):
                self.assertEqual((r["mal"], r["vistas"]["st"], r["choques"]), ([], "trie", 0))
                self.assertEqual({e for e in r["redes"]["st"] if "…" not in e}, letras)
                self.assertEqual({e for e in r["redes"]["st"] if "…" in e}, {"1>0 …", "2>0 …", "3>1 …", "4>1 …"}, "los enlaces")

    def test_vuelta_a_vuelta(self):
        """Con números sueltos, la tabla que se haría a mano: una fila por vuelta, con lo que vale todo al acabarla."""
        trazas = {"collatz": trazar("python", "n = int(input())\nwhile n != 1:\n    print(n)\n    if n % 2 == 0:\n        n //= 2\n    else:\n        n = 3 * n + 1\n", "3")}
        if not falta():
            trazas["potencia"] = trazar("cpp", H + "int main() {\nlong long a, b, r = 1;\ncin >> a >> b;\nwhile (b) {\nif (b & 1) r = r * a;\na = a * a;\nb >>= 1;\n}\ncout << r;\n}", "3 6")
            trazas["suma"] = trazar("cpp", H + "int main() {\nint n, suma = 0;\ncin >> n;\nfor (int i = 1; i <= n; i++) {\nint x;\ncin >> x;\nsuma += x;\n}\ncout << suma;\n}", "3 5 2 9")
            trazas["funciones"] = trazar("cpp", H + "int doble(int x) {\nint y = 2 * x;\nreturn y;\n}\nint main() {\nint n, s = 0;\ncin >> n;\nfor (int i = 1; i <= n; i++) {\nint d = doble(i);\ns += d;\n}\ncout << s;\n}", "3")
            trazas["en una función"] = trazar("cpp", H + "int mcd(int a, int b) {\nwhile (b) {\nint r = a % b;\na = b;\nb = r;\n}\nreturn a;\n}\nint main() {\nint a, b;\ncin >> a >> b;\ncout << mcd(a, b);\n}", "18 12")
        espera = {"collatz": [["n"], [3], [10], [5], [16], [8], [4], [2], [1]], "suma": [["suma", "i", "x"], [5, 1, 5], [7, 2, 2], [16, 3, 9]],
                  "funciones": [["s", "i", "d"], [2, 1, 2], [6, 2, 4], [12, 3, 6]], "en una función": [["a", "b", "r"], [12, 6, 6], [6, 0, 0]],
                  "potencia": [["a", "b", "r"], [3, 6, 1], [9, 3, 1], [81, 1, 9], [6561, 0, 729]]}
        for k, r in dibuja(trazas).items():
            with self.subTest(k):
                self.assertEqual((r["tabla"], r["mal"]), (espera[k], []))

    def test_numeros_largos(self):
        """Lo que sale al trabajar módulo un primo, y los infinitos, se leen enteros."""
        r = dibuja({"t": trazar("python", "MOD = 10**9 + 7\na = [[MOD - 1, 5 * 10**8 + 4], [837261512, 4 * 10**18]]\nb = [-MOD, 10**5, 6800000, 1000001, 99]\nprint(a[0][1], b[2])\n")})["t"]
        self.assertEqual(r["textos"], {"a": ["1e9+6", "500000004", "837261512", "4e18"], "b": ["-1e9-7", "1e5", "68e5", "1e6+1", "99"]})

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_filas_y_vertices_que_son_letras(self):
        """Donde cada fila, cada vértice o cada conjunto es una letra, se ve la letra, y solo las que se usan."""
        r = dibuja({"t": trazar("cpp", H + """
vector<int> ady[26], sitios[26];
int p[26], hasta[26][7];
int busca(int x) { return p[x] == x ? x : p[x] = busca(p[x]); }
int main() {
    string s = "banana";
    for (int i = 0; i < 26; i++) p[i] = i;
    for (int i = 0; i < 6; i++) sitios[s[i] - 'a'].push_back(i);
    for (int i = 0; i < 6; i++) for (int c = 0; c < 26; c++) hasta[c][i + 1] = hasta[c][i] + (c == s[i] - 'a');
    ady['b' - 'a'].push_back('d' - 'a');
    for (int v : ady[1]) p[busca('c' - 'a')] = busca(v);
    cout << hasta['n' - 'a'][6];
}""")})["t"]
        self.assertEqual((r["mal"], r["vistas"]["sitios"], r["rotulos"]["sitios"], r["rotulos"]["ady"], r["rotulos"]["p"], r["rotulos"]["hasta"][:3]), ([], "cubetas", ["a", "b", "n"], ["b", "d"], ["c", "d"], ["a", "b", "c"]))

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_cola_de_prioridad_llamada_q(self):
        """El tipo manda sobre el nombre, y los infinitos de una lista devuelta se leen."""
        r = dibuja({"t": trazar("cpp", H + "vector<long long> f(int n) { vector<long long> d(n, 4e18); d[0] = 0; return d; }\nint main() { priority_queue<int> q; q.push(3); q.push(5); q.pop(); set<int> st; st.insert(2); st.erase(2); auto a = f(2); cout << a[0]; }")})["t"]
        self.assertEqual((r["vistas"]["q"], r["vistas"]["st"], r["llamadas"]), ("prioridad", "lista", ["f(n=2)", "f(n=2) → [0,4e18]"]))

    def test_a_que_nodo_lleva(self):
        """En las llamadas, de un puntero se dice qué hay en su nodo, y las letras de un trie se leen."""
        trazas = {"python": trazar("python", """
class Nodo:
    def __init__(self, val, izq=None, der=None):
        self.val, self.left, self.right = val, izq, der
def suma(t):
    if not t:
        return 0
    return t.val + suma(t.left) + suma(t.right)
print(suma(Nodo(5, Nodo(2), None)))
""")}
        if not falta():
            trazas["cpp"] = trazar("cpp", H + """
struct N { N* hijo[26] = {}; int veces = 0; };
void mete(N* u, const string& s, int i) { if (i == (int)s.size()) { u->veces++; return; } if (!u->hijo[s[i] - 'a']) u->hijo[s[i] - 'a'] = new N; mete(u->hijo[s[i] - 'a'], s, i + 1); }
int main() { N* raiz = new N; mete(raiz, "sal", 0); mete(raiz, "si", 0); }""")
        r = dibuja(trazas)
        self.assertEqual([x for x in r["python"]["llamadas"] if x.startswith("suma")][:3] + r["python"]["llamadas"][-1:], ["suma(t→5)", "suma(t→2)", "suma(t=None)", "suma(t→5) → 7"])
        if "cpp" in r:
            self.assertEqual({e.split()[1] for e in next(iter(r["cpp"]["redes"].values()))}, set("sali"))

    @unittest.skipIf(falta(), "hace falta g++ y libclang")
    def test_flujo_dentro_de_una_clase(self):
        """Dinic.aristas se ve como d.aristas. Se dibuja cuánto pasa y cuánto cabe, y no de dónde sale cada arista, que ya se ve."""
        r = dibuja({"t": trazar("cpp", H + """
struct Arista { int de, a; long long cap, pasa = 0; };
struct Dinic {
    vector<Arista> aristas;
    vector<vector<int>> ady;
    vector<int> nivel;
    Dinic(int n) : ady(n), nivel(n, -1) {}
    void une(int a, int b, int c) {
        ady[a].push_back(aristas.size()); aristas.push_back({a, b, c});
        ady[b].push_back(aristas.size()); aristas.push_back({b, a, 0});
    }
    bool dfs(int u, int t) {
        if (u == t) return true;
        nivel[u] = 1;
        for (int i : ady[u]) {
            if (aristas[i].pasa == aristas[i].cap || nivel[aristas[i].a] != -1) continue;
            if (dfs(aristas[i].a, t)) { aristas[i].pasa++; aristas[i ^ 1].pasa--; return true; }
        }
        return false;
    }
};
int main() { Dinic d(4); d.une(1, 2, 3); d.une(2, 3, 2); d.une(1, 3, 5); cout << d.dfs(1, 3); }
""")})["t"]
        self.assertEqual((r["mal"], r["vistas"]["d.ady"]), ([], "grafo"))
        self.assertEqual({e for e in r["redes"]["d.ady"] if "/0" not in e}, {"1>2 1/3", "2>3 1/2", "1>3 0/5"})

    def test_los_vertices_son_casillas(self):
        """ady[(0, 1)] = [(0, 0), (1, 1)]: (0, 0) es un vecino, y no el vértice 0 con peso 0. Y en padre[(0, 1)] = (0, 0), de quién cuelga. Los de al lado, uno al lado del otro."""
        trazas = {"python": trazar("python", """
from collections import deque
casillas = [(0, 0), (0, 1), (1, 1), (2, 1), (2, 0)]
ady, padre = {}, {c: c for c in casillas}
for i, j in casillas:
    ady[(i, j)] = [v for v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if v in padre]
def raiz(x):
    while padre[x] != x:
        x = padre[x]
    return x
padre[raiz((0, 1))] = raiz((0, 0))
padre[raiz((1, 1))] = raiz((0, 1))
visto, cola = {(0, 0)}, deque([(0, 0)])
while cola:
    u = cola.popleft()
    for v in ady[u]:
        if v not in visto:
            visto.add(v)
            cola.append(v)
            break
print(len(visto))
""")}
        if not falta():
            trazas["cpp"] = trazar("cpp", H + """
typedef pair<int, int> pii;
map<pii, vector<pair<pii, int>>> ady;
map<pii, pii> padre;
pii raiz(pii x) { return padre[x] == x ? x : raiz(padre[x]); }
int main() {
    for (pii c : vector<pii>{{0, 0}, {0, 1}, {1, 1}, {2, 1}, {2, 0}}) padre[c] = c;
    for (auto& [c, x] : padre) for (pii d : vector<pii>{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) if (padre.count({c.first + d.first, c.second + d.second})) ady[c].push_back({{c.first + d.first, c.second + d.second}, 7});
    padre[raiz({0, 1})] = raiz({0, 0});
    padre[raiz({1, 1})] = raiz({0, 1});
    priority_queue<pair<int, pii>> q;
    set<pii> visto;
    q.push({0, {0, 0}});
    while (visto.size() < 5) {
        auto [d, u] = q.top(); q.pop();
        visto.insert(u);
        for (auto [v, w] : ady[u]) if (!visto.count(v)) q.push({d - w, v});
        q.push({-99, {9, 9}});
    }
    cout << visto.size();
}""")
        for t in trazas.values():
            t["marcas"] = True
        for k, r in dibuja(trazas).items():
            with self.subTest(k):
                nombra = lambda i, j: f"({i}, {j})" if k == "python" else f"[{i},{j}]"      # cómo está la clave en la traza
                camino, peso = [nombra(*c) for c in ((0, 0), (0, 1), (1, 1), (2, 1), (2, 0))], "" if k == "python" else " 7"
                self.assertEqual((r["mal"], r["choques"], r["vistas"]["ady"], r["vistas"]["padre"]), ([], 0, "grafo", "bosque"))
                self.assertEqual(set(r["redes"]["ady"]), {">".join(sorted(x)) + peso for x in zip(camino, camino[1:])})
                self.assertEqual(set(r["redes"]["padre"]), {camino[1] + ">" + camino[0], camino[2] + ">" + camino[0]})
                self.assertEqual(set(r["marcas"][-1]["ady"]["visited"]), set(camino))
                self.assertIn(camino[2], [m["ady"].get("current", [""])[0] for m in r["marcas"] if "ady" in m], "por dónde va u")
        if "cpp" in trazas:
            self.assertEqual((r["vistas"]["q"], r["textos"]["q"][-1]), ("prioridad", "-99,(9,9)"))

    AMIGOS = "0 1, 1 2, 2 3, 0 3, 3 4".split(", ")

    def test_llamarse_q_no_basta(self):
        """Una lista que se llama q y de la que no se saca nada no es una cola, aunque el código no mire ninguna de sus casillas."""
        r = dibuja({"t": trazar("python", "q = list(map(abs, [3, -1, 2]))\npila = sorted(q)\nst = [1]\nwhile st:\n    x = st.pop()\n    if x < 4:\n        st += [x + 1, x + 2]\n")})["t"]
        self.assertEqual((r["mal"], r["vistas"]), ([], {"q": "lista", "pila": "lista", "st": "pila"}))

    def test_objetos_que_guardan_a_sus_vecinos(self):
        """self.vecinos.append(otro): lo que forman es un grafo, y no un árbol ni una lista de structs. Con pesos, en parejas, como claves de un diccionario o en
        objetos de otra clase, Arista(destino, peso), aunque cada una sepa sus dos extremos."""
        lee = "red = [Nodo(i) for i in range(5)]\nfor linea in " + repr(self.AMIGOS) + ":\n    a, b = map(int, linea.split())\n    %s\n    %s\n"
        clase = "class Nodo:\n    def __init__(self, i):\n        self.i = i\n        self.vecinos = %s\n        self.visto = False\n"
        recorre = "def dfs(u):\n    u.visto = True\n    for v in %s:\n        if not v.visto:\n            dfs(v)\ndfs(red[0])\n"
        cola = "red[0].visto = True\ncola = [red[0]]\nwhile cola:\n    u = cola.pop(0)\n    for v in u.vecinos:\n        if not v.visto:\n            v.visto = True\n            cola.append(v)\n"
        trazas = {"lista": clase % "[]" + lee % ("red[a].vecinos.append(red[b])", "red[b].vecinos.append(red[a])") + recorre % "u.vecinos",
                  "cola": clase % "[]" + lee % ("red[a].vecinos.append(red[b])", "red[b].vecinos.append(red[a])") + cola,
                  "parejas": clase % "[]" + lee % ("red[a].vecinos.append((red[b], 7))", "red[b].vecinos.append((red[a], 7))") + recorre.replace("for v in %s", "for v, w in u.vecinos"),
                  "diccionario": clase % "{}" + lee % ("red[a].vecinos[red[b]] = 7", "red[b].vecinos[red[a]] = 7") + recorre % "u.vecinos",
                  "aristas": "class Arista:\n    def __init__(self, destino, peso):\n        self.destino, self.peso = destino, peso\n" + clase % "[]" +
                             lee % ("red[a].vecinos.append(Arista(red[b], 7))", "red[b].vecinos.append(Arista(red[a], 7))") + recorre.replace("for v in %s:", "for e in u.vecinos:\n        v = e.destino"),
                  "extremos": "class Arista:\n    def __init__(self, u, v, peso):\n        self.u, self.v, self.peso = u, v, peso\n" + clase % "[]" +
                              lee % ("e = Arista(red[a], red[b], 7)", "red[a].vecinos.append(e); red[b].vecinos.append(e)") + recorre.replace("for v in %s:", "for e in u.vecinos:\n        v = e.v if e.u is u else e.u")}
        trazas = {k: {**trazar("python", c), "colores": True} for k, c in trazas.items()}
        if not falta():
            trazas["cpp"] = {**trazar("cpp", H + "struct Nodo { int i; vector<Nodo*> vecinos; bool visto = false; };\nvoid dfs(Nodo* u) {\nu->visto = true;\nfor (Nodo* v : u->vecinos) if (!v->visto) dfs(v);\n}\nint main() {\nvector<Nodo*> red;\nfor (int i = 0; i < 5; i++) red.push_back(new Nodo{i});\n"
                                      "for (auto [a, b] : vector<pair<int, int>>{{0, 1}, {1, 2}, {2, 3}, {0, 3}, {3, 4}}) {\nred[a]->vecinos.push_back(red[b]);\nred[b]->vecinos.push_back(red[a]);\n}\ndfs(red[0]);\n}"), "colores": True}
            trazas["cpp, aristas"] = {**trazar("cpp", H + "struct Nodo;\nstruct Arista { Nodo* a; int peso; };\nstruct Nodo { int i; vector<Arista> salen; bool visto = false; };\nvoid dfs(Nodo* u) {\nu->visto = true;\nfor (auto& e : u->salen) if (!e.a->visto) dfs(e.a);\n}\nint main() {\nvector<Nodo*> red;\n"
                                               "for (int i = 0; i < 5; i++) red.push_back(new Nodo{i});\nfor (auto [a, b] : vector<pair<int, int>>{{0, 1}, {1, 2}, {2, 3}, {0, 3}, {3, 4}}) {\nred[a]->salen.push_back({red[b], 7});\nred[b]->salen.push_back({red[a], 7});\n}\ndfs(red[0]);\n}"), "colores": True}
        for k, r in dibuja(trazas).items():
            with self.subTest(k):
                self.assertEqual((trazas[k]["error"], r["mal"], r["choques"]), (None, [], 0))
                peso = " 7" if k in ("parejas", "diccionario", "aristas", "extremos", "cpp, aristas") else ""
                self.assertEqual({tuple(sorted(x.replace(peso, "").split(">"))) for x in r["redes"]["__nodos"]}, {tuple(str(int(q) + 1) for q in x.split()) for x in self.AMIGOS})
                self.assertEqual(all(x.endswith(peso) for x in r["redes"]["__nodos"]), True)
                verde = r["colores"]["__nodos"][-1]
                self.assertEqual((sorted(verde), len(set(verde.values()))), (["0", "1", "2", "3", "4"], 1), "todos visitados")
                self.assertNotEqual(set(verde.values()), set(r["colores"]["__nodos"][0].values()))

    def test_un_arbol_de_objetos_sigue_siendo_un_arbol(self):
        """Cada persona guarda la lista de los que tiene a cargo y quién es su jefe: el jefe es la vuelta, y no otro hijo."""
        r = dibuja({"t": trazar("python", "class Persona:\n    def __init__(self, n):\n        self.n = n\n        self.a_cargo = []\n        self.manda = None\ngente = {x: Persona(x) for x in 'abcd'}\nfor a, b in 'ab', 'ac', 'cd':\n    gente[a].a_cargo.append(gente[b])\n    gente[b].manda = gente[a]\nprint(len(gente))\n")})["t"]
        self.assertEqual((r["mal"], set(r["redes"]["__nodos"])), ([], {"1>2", "1>3", "3>4"}))

    def test_el_grafo_esta_en_un_campo(self):
        """struct Nodo { vector<int> ady; bool visto; } red[N]: además de la tabla, el grafo; y lo visitado, en otro campo. También con nombre: x = red[u]."""
        clase = "class Nodo:\n    def __init__(self):\n        self.ady = []\n        self.d = -1\nred = [Nodo() for _ in range(5)]\nfor linea in " + repr(self.AMIGOS) + ":\n    a, b = map(int, linea.split())\n    red[a].ady.append(b)\n    red[b].ady.append(a)\n"
        trazas = {"python": trazar("python", clase + "red[0].d = 0\ncola = [0]\nwhile cola:\n    u = cola.pop(0)\n    x = red[u]\n    for v in x.ady:\n        if red[v].d == -1:\n            red[v].d = x.d + 1\n            cola.append(v)\n")}
        if not falta():
            trazas["cpp"] = trazar("cpp", H + "struct Nodo { vector<int> ady; bool visto = false; } red[5];\nvoid dfs(int u) {\nred[u].visto = true;\nfor (int v : red[u].ady) if (!red[v].visto) dfs(v);\n}\nint main() {\nfor (auto [a, b] : vector<pair<int, int>>{{0, 1}, {1, 2}, {2, 3}, {0, 3}, {3, 4}}) {\nred[a].ady.push_back(b);\nred[b].ady.push_back(a);\n}\ndfs(0);\n}")
        for t in trazas.values():
            t["marcas"] = True
        for k, r in dibuja(trazas).items():
            with self.subTest(k):
                self.assertEqual((r["mal"], r["vistas"]["red[].ady"], r["vistas"]["red"]), ([], "grafo", "tabla"))
                self.assertEqual({tuple(sorted(x.split(">"))) for x in r["redes"]["red[].ady"]}, {tuple(x.split()) for x in self.AMIGOS})
                hl = [m["red[].ady"] for m in r["marcas"] if "red[].ady" in m]
                self.assertEqual(sorted(map(str, hl[-1]["visited"])), ["0", "1", "2", "3", "4"])
                self.assertTrue(any(m.get("frontier") for m in hl))
        notas = trazar("python", "class Clase:\n    def __init__(self):\n        self.notas = []\nc = [Clase() for _ in range(3)]\nfor i in range(3):\n    c[i].notas.append(i)\nt = 0\nfor i in range(3):\n    for x in c[i].notas:\n        t += x\n")
        self.assertNotIn("c[].notas", notas["variables"], "unas notas no son vecinos")

    def test_hojas_desde_el_principio(self):
        """t = [0] * n + a: las hojas ya están antes de construir nada, y se dibujan aunque nadie las cambie."""
        r = dibuja({"t": trazar("python", "a = [3, 1, 4, 1, 5]\nn = len(a)\nt = [0] * n + a\nfor i in range(n - 1, 0, -1):\n    t[i] = t[2 * i] + t[2 * i + 1]\nprint(t[1])\n")})["t"]
        self.assertEqual((r["vistas"]["t"], r["rotulos"]["t"], r["textos"]["t"]), ("segmentos", [str(i) for i in range(1, 10)], ["14", "9", "5", "6", "3", "1", "4", "1", "5"]))

    def test_cada_estructura_con_su_dibujo(self):
        trazas, espera = {}, {}
        for titulo, lenguaje, codigo, entrada, vistas in CASOS:
            if lenguaje == "cpp" and falta():
                continue
            t = trazar(lenguaje, codigo, entrada)
            self.assertIsNone(t["error"], titulo)
            clave = f"{titulo} ({lenguaje}, {len(trazas)})"
            trazas[clave], espera[clave] = t, vistas
        for clave, r in dibuja(trazas).items():
            with self.subTest(clave):
                self.assertEqual(r["mal"], [])
                self.assertEqual({v: r["vistas"].get(v) for v in espera[clave]}, espera[clave])
                self.assertEqual(r["choques"], 0, "hay nodos encima de otros")

    def test_los_dibujos_existen(self):
        """Los nombres que usa Python son los que registra JavaScript, y todos se llaman de alguna manera en la galería."""
        r = subprocess.run(["node", str(AQUI / "visor.js"), "--dibujos"], capture_output=True, text=True, encoding="utf-8")
        hay = {d["id"] for d in json.loads(r.stdout) if not d["interno"]}
        self.assertEqual(hay, set(DIBUJOS) - {"oculta"})
        self.assertEqual(set(galeria.NOMBRES), hay | {"nodos"})


if __name__ == "__main__":
    unittest.main()
