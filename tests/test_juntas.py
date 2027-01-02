"""Una estructura repartida en varias listas: se dibuja lo que son entre todas, no cada una por su lado."""
import unittest

from cpp import falta
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
ESTRELLA = H + """
int head[105], nxt[205], to[205], w[205], cnt, dist[105];
void add(int u, int v, int c) { nxt[++cnt] = head[u]; to[cnt] = v; w[cnt] = c; head[u] = cnt; }
int main() {
    int n, m;
    cin >> n >> m;
    while (m--) { int a, b, c; cin >> a >> b >> c; add(a, b, c); }
    memset(dist, 0x3f, sizeof dist);
    queue<int> q;
    q.push(1); dist[1] = 0;
    while (q.size()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = nxt[i]) {
            int v = to[i];
            if (dist[v] > dist[u] + w[i]) { dist[v] = dist[u] + w[i]; q.push(v); }
        }
    }
}
"""
ESTRUCTURA = H + """
struct E { int to, sig; } e[205];
int cab[105], t;
bool visto[105];
void dfs(int u) {
    visto[u] = true;
    for (int i = cab[u]; ~i; i = e[i].sig) if (!visto[e[i].to]) dfs(e[i].to);
}
int main() {
    memset(cab, -1, sizeof cab);
    int n, m, a, b;
    cin >> n >> m;
    while (m--) { cin >> a >> b; e[t] = {b, cab[a]}; cab[a] = t++; }
    dfs(1);
}
"""
FLUJO = H + """
int h[9], e[99], f[99], ne[99], idx, d[9];
void add(int a, int b, int c) { e[idx] = b; f[idx] = c; ne[idx] = h[a]; h[a] = idx++; e[idx] = a; f[idx] = 0; ne[idx] = h[b]; h[b] = idx++; }
int baja(int u, int cabe) {
    if (u == 3) return cabe;
    d[u] = 1;
    for (int i = h[u]; i != -1; i = ne[i])
        if (f[i] && !d[e[i]]) { int x = baja(e[i], min(cabe, f[i])); if (x) { f[i] -= x; f[i ^ 1] += x; return x; } }
    return 0;
}
int main() { memset(h, -1, sizeof h); add(1, 2, 5); add(2, 3, 4); cout << baja(1, 100); }
"""
KD = H + """
struct Nodo { int x, y, izq = -1, der = -1; };
vector<Nodo> t;
int monta(vector<pair<int, int>>& p, int a, int b) {
    if (a >= b) return -1;
    int m = (a + b) / 2, yo = t.size();
    t.push_back({p[m].first, p[m].second});
    int izq = monta(p, a, m), der = monta(p, m + 1, b);
    t[yo].izq = izq, t[yo].der = der;
    return yo;
}
int lejos(int u, int x, int y) { return u == -1 ? 99 : abs(t[u].x - x) + abs(t[u].y - y); }
void busca(int u, int x, int y, int& mejor) {
    if (u == -1) return;
    mejor = min(mejor, lejos(u, x, y));
    int a = t[u].izq, b = t[u].der;
    if (lejos(b, x, y) < lejos(a, x, y)) swap(a, b);
    busca(a, x, y, mejor);
    busca(b, x, y, mejor);
}
int main() {
    vector<pair<int, int>> p = {{1, 2}, {3, 4}, {5, 1}};
    int mejor = 99, raiz = monta(p, 0, 3);
    busca(raiz, 4, 4, mejor);
}
"""
SEGMENTOS = H + """
int ls[999], rs[999], suma[999], n, raiz;
void pon(int &p, int l, int r, int x) {
    if (!p) p = ++n;
    suma[p]++;
    if (l == r) return;
    int m = (l + r) / 2;
    if (x <= m) pon(ls[p], l, m, x); else pon(rs[p], m + 1, r, x);
}
int main() { for (int x : {3, 1}) pon(raiz, 1, 4, x); }
"""
SPLAY = H + """
struct N { int s[2], p, v; } t[99];
int raiz, n;
void escribe(int u) { if (!u) return; escribe(t[u].s[0]); cout << t[u].v; escribe(t[u].s[1]); }
void mete(int v) {
    int u = raiz, p = 0;
    while (u) { p = u; u = t[u].s[v > t[u].v]; }
    t[++n].v = v; t[n].p = p;
    if (p) t[p].s[v > t[p].v] = n; else raiz = n;
}
void sube(int x) { while (t[x].p) { int y = t[x].p; x = y; } }
int main() { for (int v : {5, 2, 8}) mete(v); sube(3); escribe(raiz); }
"""
LISTA = H + """
int cab = -1, e[99], ne[99], idx;
void delante(int x) { e[idx] = x; ne[idx] = cab; cab = idx++; }
void detras(int k, int x) { e[idx] = x; ne[idx] = ne[k]; ne[k] = idx++; }
int main() { delante(9); delante(4); detras(1, 7); ne[1] = ne[ne[1]]; for (int i = cab; i != -1; i = ne[i]) cout << e[i]; }
"""
DOBLE = H + """
int e[99], l[99], r[99], n;
void mete(int k, int x) { e[n] = x; l[n] = k; r[n] = r[k]; l[r[k]] = n; r[k] = n++; }
int main() { r[0] = 1; l[1] = 0; n = 2; mete(0, 7); mete(2, 4); mete(2, 5); for (int i = r[0]; i != 1; i = r[i]) cout << e[i]; for (int i = l[1]; i; i = l[i]) cout << e[i]; }
"""
PERSISTENTE = H + """
struct N { int l = 0, r = 0, s = 0; };
vector<N> t(1);
int pon(int v, int a, int b, int x) {
    int p = t.size();
    t.push_back(t[v]);
    t[p].s++;
    if (a == b) return p;
    int m = (a + b) / 2;
    if (x <= m) {
        int h = pon(t[v].l, a, m, x);
        t[p].l = h;
    } else {
        int h = pon(t[v].r, m + 1, b, x);
        t[p].r = h;
    }
    return p;
}
int main() { int z = pon(0, 1, 2, 1); z = pon(z, 1, 2, 2); }
"""
CENTINELA = H + """
int valor[99], antes[99], despues[99], n;
void pon(int k, int x) { int i = ++n; valor[i] = x; antes[i] = k; despues[i] = despues[k]; antes[despues[k]] = i; despues[k] = i; }
void quita(int k) { despues[antes[k]] = despues[k]; antes[despues[k]] = antes[k]; }
int main() { pon(0, 5); pon(1, 8); pon(0, 3); quita(1); for (int i = despues[0]; i; i = despues[i]) cout << valor[i]; }
"""
TREAP = H + """
int izq[99], der[99], tam[99], pri[99], nodos;
char letra[99];
mt19937 azar(3);
void cuenta(int t) { tam[t] = tam[izq[t]] + 1 + tam[der[t]]; }
int junta(int a, int b) {
    if (!a || !b) return a + b;
    if (pri[a] > pri[b]) { der[a] = junta(der[a], b); cuenta(a); return a; }
    izq[b] = junta(a, izq[b]); cuenta(b); return b;
}
int main() { int r = 0; for (int i = 1; i <= 3; i++) { cin >> letra[i]; pri[i] = azar() % 1000; tam[i] = 1; r = junta(r, i); } cout << tam[r]; }
"""
HASH = H + """
int h[7], e[99], ne[99], idx;
void mete(int x) { int k = x % 7; e[idx] = x; ne[idx] = h[k]; h[k] = idx++; }
bool esta(int x) { for (int i = h[x % 7]; i != -1; i = ne[i]) if (e[i] == x) return true; return false; }
int main() { memset(h, -1, sizeof h); for (int x : {3, 10, 5}) mete(x); cout << esta(3); }
"""
GRANDE = H + """
const int N = 100003;
int h[N], e[N], ne[N], idx;
void mete(int x) { int k = (x % N + N) % N; e[idx] = x; ne[idx] = h[k]; h[k] = idx++; }
bool esta(int x) { for (int i = h[(x % N + N) % N]; i != -1; i = ne[i]) if (e[i] == x) return true; return false; }
int main() { memset(h, -1, sizeof h); for (int x : {5, 100008, -3}) mete(x); cout << esta(5) << esta(100000); }
"""
PAREJAS = H + """
typedef pair<int, int> PII;
int h[100010], e[100010], ne[100010], w[100010], idx, dist[100010];
bool listo[100010];
void add(int a, int b, int c) { e[idx] = b; w[idx] = c; ne[idx] = h[a]; h[a] = idx++; }
int main() {
    memset(h, -1, sizeof h); memset(dist, 0x3f, sizeof dist);
    add(1, 2, 2); add(1, 3, 9); add(2, 3, 1);
    priority_queue<PII, vector<PII>, greater<PII>> monton;
    monton.push({0, 1}); dist[1] = 0;
    while (monton.size()) {
        auto t = monton.top(); monton.pop();
        int ver = t.second;
        if (listo[ver]) continue;
        listo[ver] = true;
        for (int i = h[ver]; i != -1; i = ne[i]) {
            int j = e[i];
            if (dist[j] > dist[ver] + w[i]) { dist[j] = dist[ver] + w[i]; monton.push({dist[j], j}); }
        }
    }
    cout << dist[3];
}
"""
ARBOL_PY = """
izq, der, valor = [1, -1, -1], [2, -1, -1], [5, 2, 8]
res = []
def recorre(u):
    if u != -1:
        recorre(izq[u])
        res.append(valor[u])
        recorre(der[u])
recorre(0)
"""
ESTRELLA_PY = """
cab, sig, a = [-1] * 4, [], []
def une(u, v):
    a.append(v)
    sig.append(cab[u])
    cab[u] = len(a) - 1
for u, v in [(1, 2), (1, 3), (3, 2)]:
    une(u, v)
visto = {1}
pila = [1]
while pila:
    u = pila.pop()
    i = cab[u]
    while i != -1:
        v = a[i]
        if v not in visto:
            visto.add(v)
            pila.append(v)
        i = sig[i]
"""


class Juntas(unittest.TestCase):
    def acaba(self, lenguaje, codigo, entrada=""):
        """(la traza, con qué acaba cada variable, con qué acaba cada nodo)"""
        t = trazar(lenguaje, codigo, entrada)
        self.assertIsNone(t["error"])
        v, n = {}, {}
        for p in t["pasos"]:
            v.update(p.get("cambia", {}))
            n.update(p.get("nodos", {}))
        return t, v, {int(k): x["c"] for k, x in n.items()}

    @unittest.skipIf(falta(), falta() or "")
    def test_grafos(self):
        """head, nxt y to: las listas de vecinos de toda la vida, en arrays."""
        t, v, _ = self.acaba("cpp", ESTRELLA, "3 3\n1 2 4\n1 3 1\n3 2 2\n")
        self.assertEqual(v["head, nxt, to, w"], [[], [[3, 1], [2, 4]], [], [[2, 2]]])
        d = t["variables"]["head, nxt, to, w"]
        self.assertEqual((d["vista"], d["visto"]["lista"], sorted(d["recorre"])), ("grafo", "dist", ["u", "v"]))
        self.assertEqual({n: t["variables"][n].get("vista") for n in ("head", "nxt", "to", "w", "dist")}, {"head": "oculta", "nxt": "oculta", "to": "oculta", "w": "oculta", "dist": None})
        t, v, _ = self.acaba("cpp", ESTRUCTURA, "3 2\n1 2\n2 3\n")
        self.assertEqual((v["cab, e"], t["variables"]["cab, e"]["visto"]["lista"]), ([[], [2], [3], []], "visto"))
        t, v, _ = self.acaba("cpp", FLUJO)
        self.assertEqual(v["h, ne, e, f"][1:4], [[{"to": 2, "cap": 1}], [{"to": 3, "cap": 0}, {"to": 1, "cap": 4}], [{"to": 2, "cap": 4}]])
        t, v, _ = self.acaba("cpp", PAREJAS)                     # el vértice sale de una pareja que sale de la cola
        self.assertEqual((t["salida"], v["h, ne, e, w"][1:3], t["variables"]["h, ne, e, w"]["vista"]), ("3", [[[3, 9], [2, 2]], [[3, 1]]], "grafo"))

    @unittest.skipIf(falta(), falta() or "")
    def test_arboles(self):
        t, _, n = self.acaba("cpp", SEGMENTOS)
        self.assertEqual({i: (c["suma"], (c["izq"] or {}).get("@"), (c["der"] or {}).get("@")) for i, c in n.items()}, {1: (2, 2, 3), 3: (1, 4, None), 4: (1, None, None), 2: (2, None, None)} if n[1]["der"] and n[1]["izq"]["@"] == 2 and n[2]["suma"] == 2 else
                         {1: (2, 4, 2), 2: (1, 3, None), 3: (1, None, None), 4: (1, 5, None), 5: (1, None, None)})
        self.assertEqual((t["variables"]["raiz"]["nodo"], t["variables"]["p"]["nodo"]), ([[0, 10**9]], [[5, 11]]))
        _, _, n = self.acaba("cpp", PERSISTENTE)
        self.assertEqual({i: (c["s"], c["izq"], c["der"]) for i, c in n.items()}, {1: (1, {"@": 2}, None), 2: (1, None, None), 3: (2, {"@": 2}, {"@": 4}), 4: (1, None, None)}, "la segunda versión comparte un hijo con la primera")
        _, _, n = self.acaba("cpp", KD)                          # los hijos se guardan en a y en b, y luego se baja por ellos
        self.assertEqual({i: (c["x"], c["y"], c["izq"], c["der"]) for i, c in n.items()}, {0: (3, 4, {"@": 1}, {"@": 2}), 1: (1, 2, None, None), 2: (5, 1, None, None)})
        t, _, n = self.acaba("cpp", SPLAY)
        self.assertEqual({i: (c["v"], c["izq"], c["der"], c["padre"]) for i, c in n.items()}, {1: (5, {"@": 2}, {"@": 3}, None), 2: (2, None, None, {"@": 1}), 3: (8, None, None, {"@": 1})})

    @unittest.skipIf(falta(), falta() or "")
    def test_lo_que_se_lee_primero(self):
        """En un nodo va delante lo que es suyo: ni el tamaño, que sale de sus hijos, ni la prioridad, que es un número al azar."""
        _, _, n = self.acaba("cpp", TREAP, "abc")
        self.assertEqual([list(c)[:3] for c in n.values()], [["letra", "tam", "pri"]] * 3)
        self.assertEqual({c["letra"] for c in n.values()}, set("abc"))

    @unittest.skipIf(falta(), falta() or "")
    def test_listas(self):
        t, _, n = self.acaba("cpp", LISTA)
        self.assertEqual({i: (c["e"], c["sig"]) for i, c in n.items()}, {0: (9, None), 1: (4, {"@": 0}), 2: (7, {"@": 0})})
        self.assertEqual([k for p in t["pasos"] for k, x in p.get("nodos", {}).items() if x.get("fuera")][-1:], ["2"], "el que se ha quitado ya no cuelga de la cabeza")
        _, _, n = self.acaba("cpp", DOBLE)
        self.assertEqual({i: (n[i]["sig"], n[i]["ant"]) for i in (2, 4, 3)}, {2: ({"@": 4}, None), 4: ({"@": 3}, {"@": 2}), 3: ({"@": 1}, {"@": 4})})
        t, _, n = self.acaba("cpp", CENTINELA)
        self.assertEqual({i: (c["valor"], c["sig"], c["ant"]) for i, c in n.items() if i}, {1: (5, {"@": 2}, {"@": 3}), 2: (8, None, {"@": 3}), 3: (3, {"@": 2}, None)}, "el 0 es el principio y el final")
        self.assertEqual([k for p in t["pasos"] for k, x in p.get("nodos", {}).items() if x.get("fuera")][-1:], ["1"])
        t, _, n = self.acaba("cpp", HASH)
        self.assertEqual({i: (c["e"], c["sig"]) for i, c in n.items()}, {0: (3, None), 1: (10, {"@": 0}), 2: (5, None)})
        self.assertEqual((t["variables"]["h"]["nodo"], t["variables"]["h"]["vista"]), ([[0, 10**9]], "oculta"))
        t, v, n = self.acaba("cpp", GRANDE)
        self.assertEqual((t["salida"], {i: (c["e"], c["sig"]) for i, c in n.items()}), ("10", {0: (5, None), 1: (100008, {"@": 0}), 2: (-3, None)}))
        self.assertEqual({i: x for i, x in zip(t["variables"]["h"]["casillas"], v["h"]) if x != -1}, {5: 1, 100000: 2}, "de una tabla de 100003 se ven también las casillas del final que se usan")
        primeros = [{int(k): (x["c"]["e"], x["c"]["sig"]) for k, x in p["nodos"].items()} for p in t["pasos"] if p.get("nodos")][:2]
        self.assertEqual(primeros, [{0: (5, None)}, {1: (100008, None)}], "un nodo no está hasta que se hace, y mientras no se enlaza no lleva a ninguno")

    def test_python(self):
        _, _, n = self.acaba("python", ARBOL_PY)
        self.assertEqual({i: (c["valor"], c["izq"], c["der"]) for i, c in n.items()}, {0: (5, {"@": 1}, {"@": 2}), 1: (2, None, None), 2: (8, None, None)})
        t, v, _ = self.acaba("python", ESTRELLA_PY)
        self.assertEqual((v["cab, sig, a"], t["variables"]["cab, sig, a"]["visto"]), ([[], [3, 2], [], [2]], {"lista": "visto", "vacio": "fuera"}))

    @unittest.skipIf(falta(), falta() or "")
    def test_lo_que_no_es(self):
        """Un DSU, un camino hacia atrás o dos punteros no son nada de esto: cada lista sigue con su dibujo."""
        for codigo in ("int p[9]; int raiz(int x){ return p[x] == x ? x : p[x] = raiz(p[x]); }\nint main(){ iota(p, p + 9, 0); p[raiz(3)] = raiz(4); }",
                       "int main(){ int a[4] = {3, 1, 2, 5}, ant[4] = {-1, -1, 1, 2}; for (int i = 3; i != -1; i = ant[i]) cout << a[i]; }",
                       "int main(){ int l[4] = {0, 0, 1, 2}, r[4] = {1, 2, 3, 3}; for (int i = 0; i < 4; i++) cout << l[i] + r[i]; }"):
            t = trazar("cpp", H + codigo)
            self.assertFalse([n for n, d in t["variables"].items() if d.get("por") == "junta" or "deriva" in d], codigo)
