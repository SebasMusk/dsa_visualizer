"""Objetos que no son nodos de nada, sino aristas u otros datos: se ven como si no hubiera punteros (vistas/plegar.py)."""
import shutil
import unittest

from cpp import falta
from tests.test_visor import dibuja
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
RED = "{{0, 1, 3}, {0, 2, 2}, {1, 2, 1}, {1, 3, 2}, {2, 3, 4}}"
# Un flujo, con la vuelta como posición, g[e.to][e.rev], y como puntero, e->rev
VALORES = H + ("struct Edge { int to, cap, rev; };\nvector<vector<Edge>> g(4);\nvector<bool> vis;\nint dfs(int u, int t, int f) {\nif (u == t) return f;\nvis[u] = true;\nfor (Edge& e : g[u]) if (e.cap > 0 && !vis[e.to]) {\nint d = dfs(e.to, t, min(f, e.cap));\n"
               "if (d) {\ne.cap -= d;\ng[e.to][e.rev].cap += d;\nreturn d;\n}\n}\nreturn 0;\n}\nint main() {\nfor (auto [u, v, c] : vector<array<int, 3>>" + RED + ") {\ng[u].push_back({v, c, (int)g[v].size()});\ng[v].push_back({u, 0, (int)g[u].size() - 1});\n}\n"
               "int f = 0, d;\ndo { vis.assign(4, false); d = dfs(0, 3, 100); f += d; } while (d);\ncout << f;\n}")
PUNTEROS = (VALORES.replace("cap, rev; }", "cap; Edge* rev; }").replace("vector<vector<Edge>> g", "vector<vector<Edge*>> g").replace("Edge& e", "Edge* e").replace("g[e.to][e.rev].cap", "e->rev->cap").replace("e.", "e->")
            .replace("g[u].push_back({v, c, (int)g[v].size()});\ng[v].push_back({u, 0, (int)g[u].size() - 1});", "Edge* a = new Edge{v, c, nullptr};\nEdge* b = new Edge{u, 0, a};\na->rev = b;\ng[u].push_back(a);\ng[v].push_back(b);"))
OBJETOS = ("class Arista:\n    def __init__(self, a, cap):\n        self.a = a\n        self.cap = cap\n        self.vuelta = None\ng = [[] for _ in range(4)]\nfor u, v, c in " + RED.translate(str.maketrans("{}", "()")) + ":\n    x, y = Arista(v, c), Arista(u, 0)\n    x.vuelta, y.vuelta = y, x\n"
           "    g[u].append(x)\n    g[v].append(y)\ndef dfs(u, t, f, vis):\n    if u == t:\n        return f\n    vis[u] = True\n    for e in g[u]:\n        if e.cap > 0 and not vis[e.a]:\n            d = dfs(e.a, t, min(f, e.cap), vis)\n            if d:\n                e.cap -= d\n"
           "                e.vuelta.cap += d\n                return d\n    return 0\nf = 0\nwhile True:\n    d = dfs(0, 3, 100, [False] * 4)\n    if not d:\n        break\n    f += d\nprint(f, end='')\n")


def valores(t, n):
    """Todo lo que vale `n`, sin repetir."""
    res = []
    for v in (p["cambia"][n] for p in t["pasos"] if n in p.get("cambia", {})):
        if not res or res[-1] != v:
            res.append(v)
    return res


class Plegar(unittest.TestCase):
    def nodos(self, t):
        self.assertIsNone(t["error"])
        return {n["t"] for p in t["pasos"] for n in p.get("nodos", {}).values() if n}

    @unittest.skipIf(falta(), "hace falta un compilador de C++")
    def test_aristas_con_punteros(self):
        """Con Edge* y e->rev se ve lo mismo que con Edge y g[e.to][e.rev]: todos los valores de g, uno por uno."""
        a, b = trazar("cpp", VALORES), trazar("cpp", PUNTEROS)
        self.assertEqual((a["salida"], b["salida"], self.nodos(b)), ("5", "5", set()))
        self.assertEqual([[[{k: x[k] for k in ("to", "cap")} for x in f] for f in v] for v in valores(a, "g")], valores(b, "g"))
        self.assertEqual({k: b["variables"]["g"].get(k) for k in ("vista", "campo", "capacidad", "visto")}, {"vista": "grafo", "campo": "to", "capacidad": "cap", "visto": {"lista": "vis", "vacio": 0}})
        self.assertIn(3, valores(b, "e.to"))
        self.assertNotIn("e", b["variables"])

    @unittest.skipIf(falta() or not shutil.which("node"), "hace falta un compilador de C++, y node")
    def test_la_posicion_de_la_vuelta_no_es_un_coste(self):
        """g[e.to][e.inversa] se sabe qué es por cómo se usa, se llame como se llame."""
        t = trazar("cpp", VALORES.replace("rev", "opuesta"))
        self.assertEqual(t["variables"]["g"]["vuelta"], "opuesta")
        r = dibuja({"t": t})["t"]
        self.assertEqual((r["mal"], sorted(r["redes"]["g"])), ([], ["0>1 3/3", "0>2 2/2", "1>2 1/1", "1>3 2/2", "2>3 3/4"]))

    def test_aristas_con_su_vuelta_en_python(self):
        t = trazar("python", OBJETOS)
        self.assertEqual((t["salida"], self.nodos(t)), ("5", set()))
        self.assertEqual(valores(t, "g")[-1][0], [{"a": 1, "cap": 0}, {"a": 2, "cap": 0}])
        self.assertEqual({k: t["variables"]["g"].get(k) for k in ("vista", "campo", "capacidad")}, {"vista": "grafo", "campo": "a", "capacidad": "cap"})
        if shutil.which("node"):
            r = dibuja({"t": t})["t"]
            self.assertEqual((r["mal"], sorted(r["redes"]["g"])), ([], ["0>1 3/3", "0>2 2/2", "1>2 1/1", "1>3 2/2", "2>3 3/4"]))

    @unittest.skipIf(falta(), "hace falta un compilador de C++")
    def test_lo_que_no_lleva_a_ningun_sitio(self):
        """vector<Nodo*> con números dentro: el grafo del campo se ve como con vector<Nodo>. Y las cubetas de una tabla hash."""
        t = trazar("cpp", H + "struct Nodo { int id; vector<int> ady; bool visto = false; };\nvector<Nodo*> red;\nvoid dfs(int u) {\nred[u]->visto = true;\nfor (int v : red[u]->ady) if (!red[v]->visto) dfs(v);\n}\nint main() {\nfor (int i = 0; i < 4; i++) red.push_back(new Nodo{i});\n"
                                "for (auto [a, b] : vector<pair<int, int>>{{0, 1}, {1, 2}, {0, 2}, {2, 3}}) {\nred[a]->ady.push_back(b);\nred[b]->ady.push_back(a);\n}\ndfs(0);\n}")
        self.assertEqual((self.nodos(t), t["variables"]["red[].ady"]["vista"], valores(t, "red[].ady")[-1]), (set(), "grafo", [[1, 2], [0, 2], [1, 0, 3], [2]]))
        self.assertEqual([x["visto"] for x in valores(t, "red")[-1]], [True] * 4)
        t = trazar("cpp", H + "struct Nodo { int clave, valor; };\nint main() {\nvector<Nodo*> t[3];\nfor (int k : {4, 7, 2}) t[k % 3].push_back(new Nodo{k, k * k});\nNodo* p = t[1][0];\np->valor = 5;\np = nullptr;\n}")
        self.assertEqual((self.nodos(t), valores(t, "t")[-1]), (set(), [[], [{"clave": 4, "valor": 5}, {"clave": 7, "valor": 49}], [{"clave": 2, "valor": 4}]]))
        self.assertEqual((valores(t, "p.valor"), [q for p in t["pasos"] for q in p.get("quita", ()) if q[0] == "p"]), ([16, 5], ["p.clave", "p.valor"]))

    @unittest.skipIf(falta(), "hace falta un compilador de C++")
    def test_aristas_entre_nodos(self):
        """Vert* y Arista*: la arista está en las listas de los dos, y sabe quiénes son. Es un grafo de vértices, no de vértices y aristas."""
        t = trazar("cpp", H + "struct Arista;\nstruct Vert { int id; vector<Arista*> inc; };\nstruct Arista { Vert *u, *v; int w; };\nint main() {\nvector<Vert*> g;\nfor (int i = 0; i < 4; i++) g.push_back(new Vert{i});\nfor (auto [a, b] : vector<pair<int, int>>{{0, 1}, {1, 2}, {0, 2}, {2, 3}}) {\n"
                                "Arista* e = new Arista{g[a], g[b], 7};\ng[a]->inc.push_back(e);\ng[b]->inc.push_back(e);\n}\n}")
        self.assertEqual(self.nodos(t), {"Vert"})
        if shutil.which("node"):
            r = dibuja({"t": t})["t"]
            self.assertEqual((r["mal"], sorted(r["redes"]["__nodos"])), ([], ["1>2 7", "1>3 7", "2>3 7", "3>4 7"]))

    def test_los_que_si_son_nodos(self):
        """Una lista de listas también puede llevar nodos de verdad: los niveles de un árbol, trozos de una lista enlazada, o parejas que se señalan."""
        arbol = "class N:\n    def __init__(self, x):\n        self.x, self.izq, self.der = x, None, None\nr = N(4)\nr.izq, r.der = N(2), N(6)\nniveles = [[r]]\nwhile niveles[-1]:\n    niveles.append([h for t in niveles[-1] for h in (t.izq, t.der) if h])\n"
        t = trazar("python", arbol)
        self.assertEqual(self.nodos(t), {"N"})
        if shutil.which("node"):
            self.assertEqual(dibuja({"t": t})["t"]["textos"]["niveles"], ["→4", "→2", "→6"])
        self.assertEqual(self.nodos(trazar("python", "class N:\n    def __init__(self, x):\n        self.x, self.sig = x, None\na, b, c = N(1), N(2), N(3)\na.sig = b\nb.sig = c\ngrupos = [[a, b], [c]]\nprint(len(grupos))\n")), {"N"})
        self.assertEqual(self.nodos(trazar("python", "class P:\n    def __init__(self, x):\n        self.x, self.con = x, None\nh, m = [P(1), P(2)], [P(3), P(4)]\nfor a, b in (0, 1), (1, 0):\n    h[a].con, m[b].con = m[b], h[a]\nprint(h[0].con.x)\n")), {"P"})
        if not falta():
            self.assertEqual(self.nodos(trazar("cpp", H + "struct E { int id; E* padre; };\nint main() {\nvector<vector<E*>> v(2);\nfor (int i = 0; i < 4; i++) { E* e = new E{i, nullptr}; e->padre = e; v[i % 2].push_back(e); }\nv[0][0]->padre = v[1][0];\n}")), {"E"})
            self.assertEqual(self.nodos(trazar("cpp", H + "struct N { int x; N* sig; };\nint main() {\nvector<N*> v;\nv.push_back(new N{1, nullptr});\n}")), {"N"}, "aún no hay más que uno, pero es una lista")


if __name__ == "__main__":
    unittest.main()
