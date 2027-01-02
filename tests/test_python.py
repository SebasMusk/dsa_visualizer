"""El trazador de Python: clases, nodos, variables de fuera de la función y sandbox."""
import sys
import threading
import time
import unittest
from unittest import mock

from instrumentor import CodeInstrumentor, _Clock
from tracker import StateTracker
from traza import NoCompila, trazar


def final(traza):
    """Estado al acabar: aplica todos los cambios."""
    v = {}
    for p in traza["pasos"]:
        v.update(p.get("cambia", {}))
        for q in p.get("quita", []):
            v.pop(q, None)
    return v


class Python(unittest.TestCase):
    def test_un_ordenador_cargado(self):
        """Lo que cuenta es lo que trabaja el programa: si el ordenador está ocupado y no le deja, aún le queda tiempo. Si es él quien no para, no."""
        reloj = _Clock(.05, 1.0)
        time.sleep(.1)
        self.assertGreater(reloj.left(), .01)
        reloj, hasta = _Clock(.05, 1.0), time.process_time() + .1
        while time.process_time() < hasta:
            pass
        self.assertLessEqual(reloj.left(), 0)
        reloj = _Clock(.05, .05)
        time.sleep(.15)
        self.assertLessEqual(reloj.left(), 0)                    # tampoco se le espera sin fin

    def test_se_acaba_el_tiempo_al_romperse(self):
        """Una recursión sin fin, a la que se le acaba el tiempo justo cuando se está rompiendo: siempre se dice algún error, y en la terminal no sale nada."""
        codigo, avisos = "import sys\nsys.setrecursionlimit(10 ** 6)\ndef f(n, x):\n    return f(n + 1, [x]) + 1\nf(0, [])\n", []
        with mock.patch.object(sys, "unraisablehook", avisos.append), mock.patch.object(threading, "excepthook", avisos.append):
            for k in range(200):
                r = CodeInstrumentor(StateTracker(), timeout_seconds=.0001 * k).run_plain(codigo, deepest=4000)
                self.assertIn((r["error"] or {}).get("type"), ("RecursionError", "TimeoutError"))
        self.assertEqual(avisos, [])

    def test_objetos(self):
        """Un objeto se llama siempre igual: también mientras se construye, dentro de sus métodos y si lo cambia otra función."""
        t = trazar("python", "class Pila:\n    def __init__(self, n):\n        self.tope = -1\n        self.v = [0] * n\n    def mete(self, x):\n        self.tope += 1\n        self.v[self.tope] = x\n"
                             "def llena(p):\n    p.mete(5)\n    p.nombre = 'llena'\ns = Pila(3)\ns.mete(4)\nllena(s)\nprint(s.tope)\n")
        self.assertIsNone(t["error"])
        self.assertEqual({k for p in t["pasos"] for k in p.get("cambia", {})}, {"n", "x", "s.tope", "s.v", "s.nombre"})
        self.assertEqual([(p["tras"], p["cambia"]["s.tope"]) for p in t["pasos"] if "s.tope" in p.get("cambia", {})], [(3, -1), (6, 0), (6, 1)])
        self.assertEqual([p["cambia"]["s.nombre"] for p in t["pasos"] if "s.nombre" in p.get("cambia", {})], ["llena"])
        t = trazar("python", "class Nota:\n    def __init__(self, v):\n        self.v = v\nclass Caja:\n    def __init__(self):\n        self.n = 1\n        self.nota = Nota(7)\n        self.n = 2\n"
                             "    def sube(self):\n        self.nota.v += 1\n        return self.nota.v\nprint(Caja().sube())\nc = Caja()\nc.sube()\n")
        self.assertIsNone(t["error"])
        ultimo = {}
        for p in t["pasos"]:
            ultimo.update(p.get("cambia", {}))
        self.assertEqual({k: v for k, v in ultimo.items() if k[:2] == "c."}, {"c.n": 2, "c.nota.v": 8})
        self.assertEqual({k: v for k, v in ultimo.items() if k[:5] == "self."}, {"self.n": 2, "self.nota.v": 8, "self.v": 7} if "self.v" in ultimo else {"self.n": 2, "self.nota.v": 8})

    def test_objetos_dentro_de_objetos(self):
        """Dos construidos en la misma línea, y otros dentro de uno: cada campo con el nombre que tendrá, y el del de fuera no se pierde."""
        t = trazar("python", "class F:\n    def __init__(self, n):\n        self.t = [0] * n\n        self.n = n\n    def pon(self, i):\n        self.t[i] = 1\n"
                             "class G:\n    def __init__(self, n):\n        self.n = n\n        self.a = F(n)\n        self.b = F(n + 1)\n        self.a.pon(0)\n"
                             "x, y = F(2), F(3)\ny.pon(1)\ng = G(1)\ng.b.pon(1)\n")
        self.assertIsNone(t["error"])
        self.assertEqual({k: v for k, v in final(t).items() if "." in k}, {"x.t": [0, 0], "x.n": 2, "y.t": [0, 1, 0], "y.n": 3, "g.n": 1, "g.a.t": [1], "g.a.n": 1, "g.b.t": [0, 1], "g.b.n": 2})
        self.assertEqual({k for p in t["pasos"] for k in p.get("cambia", ())} & {"self.t", "self.n", "self.a.t"}, set())

    def test_campos_de_una_clase(self):
        t = trazar("python", "class DSU:\n    def __init__(self, n):\n        self.p = list(range(n))\n    def une(self, a, b):\n        self.p[a] = b\nd = DSU(3)\nd.une(0, 2)\n")
        self.assertEqual(final(t), {"d.p": [2, 1, 2]})
        self.assertEqual(t["variables"]["d.p"]["clase"], "DSU")

    def test_nodos(self):
        t = trazar("python", "class Node:\n    def __init__(self, v):\n        self.v = v\n        self.next = None\na = Node(1)\na.next = Node(2)\na = a.next\n")
        self.assertIsNone(t["error"])
        nodos = {}
        for p in t["pasos"]:
            nodos.update(p.get("nodos", {}))
        self.assertEqual(sorted(n["c"]["v"] if n else 0 for n in nodos.values()), [0, 2])      # el primero deja de existir
        self.assertEqual(final(t)["a"], {"@": 2})

    def test_conjunto_global_dentro_de_una_funcion(self):
        """visited cambia dentro de dfs(): tiene que verse en ese momento, no al volver."""
        t = trazar("python", "g = {1: [2], 2: [3], 3: []}\nvisited = set()\ndef dfs(u):\n    visited.add(u)\n    for v in g[u]:\n        dfs(v)\ndfs(1)\n")
        vistos = [(p.get("nivel", 0), p["cambia"]["visited"]) for p in t["pasos"] if "visited" in p.get("cambia", {})]
        self.assertEqual(vistos, [(0, []), (1, [1]), (2, [1, 2]), (3, [1, 2, 3])])

    def test_la_misma_lista_una_vez(self):
        t = trazar("python", "def pon(v, i):\n    v[i] = 9\n    i += 1\narr = [1, 2, 3]\npon(arr, 1)\n")
        self.assertNotIn("v", {n for p in t["pasos"] for n in p.get("cambia", {})})
        self.assertIn("i", t["variables"]["arr"]["indices"])                 # v[i] señala en arr

    def test_diccionarios_anidados(self):
        t = trazar("python", "t = {}\nfor w in ('casa', 'cal'):\n    d = t\n    for c in w:\n        d = d.setdefault(c, {})\n")
        self.assertTrue(any(p.get("nodos") for p in t["pasos"]))
        t = trazar("python", "g = {1: {2: 5}, 2: {1: 5}}\ng[1][2] = 7\n")
        self.assertEqual(final(t)["g"], {"1": [[2, 7]], "2": [[1, 5]]})        # u → [(v, peso)]
        self.assertEqual((t["variables"]["g"]["tipo"], t["variables"]["g"]["mapas"]), ("weighted_adj", True))

    def recuerda(self, codigo, entrada="", f="f()"):
        t = trazar("python", codigo, entrada)
        return t, [p["cambia"][f] for p in t["pasos"] if f in p.get("cambia", {})]

    def test_lo_que_recuerda_una_funcion(self):
        """Lo que guarda @cache se ve como una tabla: cada resultado aparece al volver, en orden, y la llamada va en la línea del def."""
        t, v = self.recuerda("from functools import cache\n@cache\ndef f(i, j):\n    if i == 0 or j == 0:\n        return 1\n    return f(i - 1, j) + f(i, j - 1)\nprint(f(2, 1))\n")
        self.assertEqual((t["error"], t["salida"]), (None, "3\n"))
        self.assertEqual((v[0], v[1], v[-1]), ({}, {"(0, 1)": 1}, {"(0, 1)": 1, "(1, 0)": 1, "(1, 1)": 2, "(2, 0)": 1, "(2, 1)": 3}))
        self.assertEqual({p["linea"] for p in t["pasos"] if p.get("llamada", {}).get("tipo") == "entra"}, {3})
        d = t["variables"]["f()"]
        self.assertEqual((d["recuerda"], d["vista"], d["malla"]["filas"], d["malla"]["columnas"]), ("f", "rejilla", [0, 2], [0, 1]))
        self.assertEqual([x[:3] for x in d["malla"]["partes"]], [["(i,j)", "i", "j"], ["(i-1,j)", "i-1", "j"], ["(i,j-1)", "i", "j-1"], ["(2,1)", "2", "1"]])

    def test_cada_funcion_recuerda_lo_suyo(self):
        """Una dentro de otra empieza de cero en cada llamada, y desaparece con ella; y cache_clear() la vacía."""
        t, v = self.recuerda("import functools\ndef solve(n):\n    @functools.lru_cache(maxsize=None)\n    def f(k):\n        return k if k < 2 else f(k - 1) + f(k - 2)\n    return f(n)\nprint(solve(3), solve(2))\nx = 1\n")
        self.assertEqual((t["error"], t["salida"], [len(x) for x in v]), (None, "2 1\n", [0, 1, 2, 3, 4, 0, 1, 2, 3]))
        self.assertTrue(any("f()" in p.get("quita", ()) for p in t["pasos"]))
        t, v = self.recuerda("from functools import cache\n@cache\ndef f(k):\n    return k and f(k - 1) + k\nprint(f(2))\nf.cache_clear()\nprint(f(1))\n")
        self.assertEqual((t["salida"], [len(x) for x in v]), ("3\n1\n", [0, 1, 2, 3, 0, 1, 2]))

    def test_recordar_en_otros_sitios(self):
        for codigo, ultimo in (("from functools import cache\nclass S:\n    @cache\n    def f(self, i):\n        return 0 if i > 2 else i + self.f(i + 1)\nprint(S().f(0))\n", {"0": 3, "1": 3, "2": 2, "3": 0}),      # un método
                               ("from functools import cache\n@cache\ndef f(s):\n    s = s[1:]\n    return 1 + f(s) if s else 1\nprint(f('abc'))\n", {"abc": 3, "bc": 2, "c": 1}),                      # lo que vale al llamarla, no luego
                               ("from functools import cache\n@cache\ndef f(i, s):\n    return i\nf(1, 'a')\nf(0, 'b')\nf(1, (2, 3))\n", {"(1, 'a')": 1, "(0, 'b')": 0, "(1, (2, 3))": 1})):              # no se pueden ordenar
            with self.subTest(codigo):
                t, v = self.recuerda(codigo)
                self.assertEqual((t["error"], v[-1]), (None, ultimo))
        t, v = self.recuerda("from functools import cache\n@cache\ndef f(n):\n    return [1][5] if n == 1 else f(n - 1)\nprint(f(2))\n")
        self.assertEqual((t["error"]["linea"], v), (4, [{}]))
        self.assertNotIn("f()", trazar("python", "from functools import cache\n@cache\ndef f():\n    return 7\nprint(f() + f())\n")["variables"])      # sin argumentos no hay tabla que enseñar

    def test_numeros_enormes(self):
        """El factorial de 2000 tiene 5736 cifras, y Python no escribe más de 4300: se ven las primeras y las últimas, y el programa sigue."""
        t = trazar("python", "def f(n):\n    return n\nx = 1\nfor i in range(1, 2001):\n    x *= i\ny = f(x + 7)\nd = {-x: 1}\nv = [y, 10 ** 100, 10 ** 99 - 1]\nprint(x % 1000003)\n")
        self.assertIsNone(t["error"])
        v = {n: x for p in t["pasos"] for n, x in p.get("cambia", {}).items()}
        self.assertEqual((v["x"], v["y"], v["d"]), ("331627…000000 (5736 cifras)", "331627…000007 (5736 cifras)", {"-331627…000000 (5736 cifras)": 1}))
        self.assertEqual(v["v"][1:], ["100000…000000 (101 cifras)", "9" * 99])
        self.assertIn("f(n=331627…000007 (5736 cifras)) → 331627…000007 (5736 cifras)", [p["llamada"]["texto"] for p in t["pasos"] if "llamada" in p])
        if hasattr(sys, "set_int_max_str_digits"):                   # el Python 3.9 que traen los Mac aún no tiene ese límite
            self.assertIn("más de 4300 cifras", trazar("python", "print(10 ** 5000)\n")["error"]["mensaje"])

    def test_objetos_que_se_apuntan_entre_si(self):
        """Con self.otros = [], que son nodos no se sabe hasta que se mete a uno: entonces se empieza otra vez, aunque el programa lo atrape todo. Si no, cada uno
        se copiaría con todos los suyos dentro, y los de ellos."""
        clase = "class N:\n    def __init__(self, i):\n        self.i = i\n        self.otros = []\nred = [N(i) for i in range(30)]\n"
        for codigo in (clase + "for a in red:\n    for b in red:\n        if a is not b:\n            a.otros.append(b)\nprint(len(red))\n",
                       clase + "try:\n    for i in range(29):\n        red[i].otros.append(red[i + 1])\n        red[i + 1].otros.append((red[i], 5))\nexcept:\n    print('mal')\nprint(len(red))\n"):
            t = trazar("python", codigo)
            self.assertEqual((t["error"], t["salida"]), (None, "30\n"))
            self.assertLess(t["ms"], 6000)
            red = [p["cambia"]["red"] for p in t["pasos"] if "red" in p.get("cambia", {})]
            self.assertTrue(red and all("@" in x for v in red for x in v), "nodos de principio a fin")
        t = trazar("python", clase + "d = {red[0]: 1}\nd[red[1]] = 2\nred[0].otros.append(red[1])\nprint(len(d))\n")      # un nodo como clave: por su dato, no por su dirección
        self.assertEqual([p["cambia"]["d"] for p in t["pasos"] if "d" in p.get("cambia", {})], [{"→ 0": 1}, {"→ 0": 1, "→ 1": 2}])

    def test_comparar_no_es_una_llamada_que_haya_que_ver(self):
        """El < que heapq llama una y otra vez, o un + de una línea, no se siguen por dentro. El producto de dos matrices, sí."""
        c = "import heapq\nclass E:\n    def __init__(self, d):\n        self.d = d\n    def __lt__(self, o):\n        return self.d < o.d\n    def __add__(self, o):\n        return E(self.d + o.d)\n    def __mul__(self, o):\n        t = 0\n        for i in range(o.d):\n            t += self.d\n        return E(t)\n" \
            "h = []\nfor x in 5, 3, 4, 1:\n    heapq.heappush(h, E(x))\ny = heapq.heappop(h) + h[0]\nz = y * h[0]\nprint(z.d, sorted(h)[0].d)\n"
        t = trazar("python", c)
        self.assertEqual((t["salida"], t["variables"]["h"]["vista"]), ("12 3\n", "monticulo"))
        self.assertEqual({p["llamada"]["texto"].split("(")[0].split(".")[-1] for p in t["pasos"] if "llamada" in p}, {"E", "__mul__"})

    def test_otro_nombre_para_si_mismo(self):
        """b = self, al elevar una matriz: el objeto que se crea en r @ b puede tener nombre antes de que se haya visto ningún paso en el que solo era «self»."""
        c = "class M:\n    def __init__(self, f):\n        self.f = f\n    def __matmul__(self, o):\n        n = len(self.f)\n        r = [[0] * n for _ in range(n)]\n        for i in range(n):\n            for j in range(n):\n                for k in range(n):\n                    r[i][j] += self.f[i][k] * o.f[k][j]\n        return M(r)\n" \
            "    def __pow__(self, e):\n        r = M([[1, 0], [0, 1]])\n        b = self\n        while e:\n            if e & 1:\n                r = r @ b\n            b = b @ b\n            e >>= 1\n        return r\nprint((M([[1, 1], [1, 0]]) ** 10).f[0][1])\n"
        t = trazar("python", c)
        self.assertEqual((t["error"], t["salida"]), (None, "55\n"))
        self.assertEqual({n: t["variables"][n].get("vista") or t["variables"][n]["tipo"] for n in ("r.f", "b.f")}, {"r.f": "rejilla", "b.f": "rejilla"})

    def test_un_objeto_como_clave(self):
        """d[Casilla(0, 1)] se guarda como d[(0, 1)]: es una pareja con nombre."""
        for clase in ("from typing import NamedTuple\nclass C(NamedTuple):\n    f: int\n    c: int\n", "from dataclasses import dataclass\n@dataclass(frozen=True)\nclass C:\n    f: int\n    c: int\n"):
            t = trazar("python", clase + "d = {C(0, 1): 5}\nd[C(1, 1)] = 6\nprint(d[C(1, 1)])\n")
            self.assertEqual([p["cambia"]["d"] for p in t["pasos"] if "d" in p.get("cambia", {})], [{"(0, 1)": 5}, {"(0, 1)": 5, "(1, 1)": 6}])

    def test_se_quita_el_ultimo_nodo(self):
        """Al hacer x.sig = None el nodo que había detrás desaparece en ese mismo paso, y el enlace también."""
        t = trazar("python", "class N:\n    def __init__(self, v):\n        self.v = v\n        self.sig = None\na = N(1)\na.sig = N(2)\na.sig.sig = N(3)\nx = a.sig\nx.sig = None\nprint(x.sig)\n")
        self.assertEqual([p["nodos"] for p in t["pasos"] if p.get("tras") == 9], [{"3": None, "2": {"t": "N", "c": {"v": 2, "sig": None}}}])

    def test_mientras_se_ordena(self):
        """Python vacía la lista mientras sort llama a la función. Eso no lo ha hecho el programa, así que no se ve; lo que apunta la función, sí."""
        for codigo, espera in (("def clave(p):\n    return p[1]\nv = [('a', 3), ('b', 1)]\nv.sort(key=clave)\n", [[["a", 3], ["b", 1]], [["b", 1], ["a", 3]]]),
                               ("v = [1, 3, 2]\nv.sort(key=lambda x: -x)\n", [[1, 3, 2], [3, 2, 1]]),
                               ("v = []\ndef f(x):\n    v.append(x * x)\n    return x\nw = list(map(f, [3, 1]))\n", [[], [9], [9, 1]]),
                               ("v = []\nw = list(map(lambda x: v.append(x) or x, [3, 1]))\n", [[], [3], [3, 1]]),
                               ("def ordena(a):\n    for i in range(len(a) - 1):\n        if a[i] > a[i + 1]:\n            a[i], a[i + 1] = a[i + 1], a[i]\nv = [3, 1, 2]\nf = ordena\nf(v)\n", [[3, 1, 2], [1, 3, 2], [1, 2, 3]])):
            with self.subTest(codigo):
                t = trazar("python", codigo)
                self.assertIsNone(t["error"])
                self.assertEqual([p["cambia"]["v"] for p in t["pasos"] if "v" in p.get("cambia", {})], espera)

    def test_listas_enormes(self):
        t = trazar("python", "n = 3\na = [0] * 200005\nfor i in range(n):\n    a[i] = i + 1\n")
        self.assertEqual({len(p["cambia"]["a"]) for p in t["pasos"] if "a" in p.get("cambia", {})}, {4})
        self.assertIsNone(trazar("python", "dp = [[0] * 2000 for _ in range(2000)]\nfor i in range(50):\n    dp[i][i] = 1\n")["error"])

    def test_errores(self):
        t = trazar("python", "a = [1]\nprint(a[3])\n")
        self.assertEqual((t["error"]["tipo"], t["error"]["linea"]), ("IndexError", 2))
        with self.assertRaises(NoCompila) as c:
            trazar("python", "x = (1,\ny = 2\n")
        self.assertIn(c.exception.linea, (1, 2))
        self.assertEqual(trazar("python", "while True:\n    pass\n", limite=.3)["error"]["tipo"], "TimeoutError")

    def test_como_estaba_al_fallar(self):
        """El último paso enseña las variables de la función que ha fallado, con lo que esa línea ya había hecho."""
        t = trazar("python", "a = [1]\ndef f(k):\n    a.append(2); a[k]\ndef g(k):\n    f(k + 1)\ng(6)\n")
        self.assertEqual((final(t), t["error"]["linea"], t["pasos"][-1]["fin"]), ({"a": [1, 2], "k": 7}, 3, True))
        self.assertEqual([p["llamada"]["tipo"] for p in t["pasos"] if "llamada" in p], ["entra", "entra"], "no se sale de las funciones: se ha parado dentro")

    def test_error_que_se_captura(self):
        t = trazar("python", "def f(n):\n    if n == 0:\n        raise ValueError\n    return f(n - 1)\ntry:\n    f(1)\nexcept ValueError:\n    y = 1\nz = 2\n")
        self.assertIsNone(t["error"])
        self.assertEqual([p["llamada"]["texto"] for p in t["pasos"] if p.get("llamada", {}).get("tipo") == "sale"], ["f(n=0) ✗", "f(n=1) ✗"])
        self.assertEqual(final(t), {"y": 1, "z": 2})

    def test_mensajes(self):
        """En castellano y con qué hacer. El de Python se guarda aparte."""
        for codigo, dice in (("cola = deque()", "from collections import deque"), ("suma = 1\nprint(sumaa)", "¿querías decir «suma»?"), ("a = [1]\na.push(2)", "¿append?"), ("a = [3, 1].sort()\na[0]", "None"),
                             ("a = [1, 2]\na[len(a) / 2]", "//"), ("n = int('3 4')", "split()"), ("d = {}\nd[[1]] = 2", "tupla"), ("a, b = 1, 2, 3", "más de 2 valores"), ("print('a' + 1)", "str(…)"),
                             ("def f(a, b):\n    pass\nf(1)", "le falta «b»"), ("x = 0\ndef f():\n    x += 1\nf()", "global x"), ("input()", "se ha acabado la entrada"), ("1 / 0", "división entre cero"),
                             ("prnt(3)", "¿querías decir «print»?"), ("x = true", "«True»"), ("a = [1]\na.apend(2)", "«append»"), ("from collections import deque\nd = deque()\nd.apendleft(1)", "una deque no tiene «apendleft»: ¿querías decir «appendleft»?"),
                             ("class N:\n    izquierda = None\nprint(N().izquerda)", "«izquierda»"), ("import math\nmath.sqr(4)", "math no tiene «sqr»: ¿querías decir «sqrt»?"), ("from collections import dequeue", "«deque»"),
                             ("import colections", "¿querías decir «collections»?"), ("import numpy", "«numpy» no se puede importar aquí. Se puede: bisect"), ("import sys\nsys.setrecursionlimits(9)", "«setrecursionlimit»")):
            with self.subTest(codigo):
                e = trazar("python", codigo + "\n")["error"]
                self.assertIn(dice, e["mensaje"])
                self.assertRegex(e["original"], r"^\w+Error: ")
        for codigo, dice in (("for i in range(3)\n    pass", "«:»"), ("if x = 3:\n    pass", "=="), ("print(1", "«(»"), ("def f():\npass", "sangría"), ("print 'hola'", "print(…)"), ("s = 'hola", "comillas"), ("return 1", "función")):
            with self.subTest(codigo):
                with self.assertRaises(NoCompila) as e:
                    trazar("python", codigo + "\n")
                if sys.version_info >= (3, 10):              # las de antes solo dicen «invalid syntax»
                    self.assertIn(dice, e.exception.mensaje)

    def test_sandbox(self):
        for malo in ("import os", "open('x')", "import subprocess", "eval('1')"):
            self.assertIsNotNone(trazar("python", malo + "\n")["error"], malo)

    def test_if_con_un_any(self):
        """Lo que corre dentro de un any(… for …) no es lo que decide el if."""
        t = trazar("python", "a = [1, 5, 2]\nr = 0\nif any(x > 4 for x in a):\n    r = 1\nif all(x > 4 for x in a):\n    r = 2\nprint(r)\n", "")
        self.assertEqual([x for p in t["pasos"] for x in p.get("si", ())], [[3, True], [5, False]])


    def test_el_orden_de_un_ordereddict(self):
        """En una caché LRU, lo que importa es el orden. Un objeto de JavaScript pone los números de menor a mayor: va aparte. Mover una clave de sitio también es un cambio."""
        t = trazar("python", "from collections import OrderedDict\nd = OrderedDict()\nd[5] = 1\nd[3] = 2\nd.move_to_end(5)\nd.popitem(last=False)\nnormal = {9: 1}\n")
        self.assertEqual([p["orden"]["d"] for p in t["pasos"] if "orden" in p], [[], ["5"], ["5", "3"], ["3", "5"], ["5"]])
        self.assertFalse(any("normal" in p.get("orden", {}) for p in t["pasos"]))
        t = trazar("python", "from collections import OrderedDict\nclass LRU:\n    def __init__(self):\n        self.d = OrderedDict()\n    def usa(self, k):\n        self.d[k] = k\n        self.d.move_to_end(k)\nc = LRU()\nc.usa(7)\nc.usa(2)\nc.usa(7)\n")
        self.assertEqual([p["orden"] for p in t["pasos"] if "orden" in p][-1], {"c.d": ["2", "7"]})


    def test_una_clase_con_sus_listas_no_es_un_nodo(self):
        """Un campo que se llama padre, hijos o sig no hace de su clase un nodo si es una lista de posiciones: lo que se dibuja son esas listas."""
        for campo, vale in (("padre, tam", "list(range(4)), [1] * 4"), ("hijos", "[[] for _ in range(4)]"), ("sig", "[{}]"), ("izq, der", "[10 ** 9] * 4, [INF] * 4"), ("padre", "[-1] * 4"), ("ch", "[[0] * 26]")):
            with self.subTest(campo):
                nombres = [x.strip() for x in campo.split(",")]
                codigo = "INF = 99\nclass Problema:\n    def corre(self):\n        " + ", ".join("self." + x for x in nombres) + f" = {vale}\n        return 1\np = Problema()\np.corre()\n"
                t = trazar("python", codigo)
                self.assertFalse(any(p.get("nodos") for p in t["pasos"]))
                self.assertTrue({f"p.{x}" for x in nombres} <= set(t["variables"]), t["variables"])
        t = trazar("python", "class Nodo:\n    def __init__(self, v):\n        self.v, self.sig = v, None\na = Nodo(1)\na.sig = Nodo(2)\n")
        self.assertTrue(any(p.get("nodos") for p in t["pasos"]))
        t = trazar("python", "class Trie:\n    def __init__(self):\n        self.hijos = [None] * 26\n        self.fin = False\nr = Trie()\nr.hijos[2] = Trie()\n")
        self.assertTrue(any(p.get("nodos") for p in t["pasos"]))


if __name__ == "__main__":
    unittest.main()
