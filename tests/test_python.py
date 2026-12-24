"""El trazador de Python: clases, nodos, variables de fuera de la función y sandbox."""
import unittest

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
        self.assertEqual(t["variables"]["g"]["tipo"], "weighted_adj")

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

    def test_sandbox(self):
        for malo in ("import os", "open('x')", "import subprocess", "eval('1')"):
            self.assertIsNotNone(trazar("python", malo + "\n")["error"], malo)


if __name__ == "__main__":
    unittest.main()
