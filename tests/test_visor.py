"""El visor: dibuja todos los pasos de todo el corpus, sin navegador (hace falta node)."""
import json
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

import contribuir
from cpp import falta
from js_renderer import html_de_traza, html_de_trazas
from tracker import StateTracker
from traza import desde_snapshots, trazar
from vistas.aprender import con_reglas
from vistas.reglas import DIBUJOS

AQUI = Path(__file__).resolve().parent


def dibuja(trazas):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "trazas.json"
        f.write_text(json.dumps(trazas), encoding="utf-8")
        r = subprocess.run(["node", str(AQUI / "visor.js"), str(f)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Visor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = contribuir.consejero()
        cls.fichas = {f.archivo: f for f in contribuir.todas() if f.lenguaje == "python" or not falta()}
        cls.trazas = {n: contribuir.ejecuta(f, c) for n, f in cls.fichas.items()}
        cls.r = dibuja(cls.trazas)

    def test_dibuja_todos_los_pasos(self):
        for n, r in self.r.items():
            with self.subTest(n):
                self.assertEqual(r["mal"], [])
                self.assertGreater(r["pintado"], 0)
                self.assertEqual(r["choques"], 0, "hay nodos encima de otros")

    def test_se_usan_todos_los_dibujos(self):
        """El corpus tiene al menos un ejemplo de cada dibujo que se elige solo."""
        usados = {d for r in self.r.values() for d in r["usados"]}
        self.assertEqual({*DIBUJOS, "nodos"} - {"oculta"} - usados, set())

    def test_python_y_javascript_eligen_lo_mismo(self):
        """Lo que se guarda en una ficha (Python) tiene que ser lo que se ha visto (JavaScript)."""
        for n, r in self.r.items():
            for v, d in self.trazas[n]["variables"].items():
                if d.get("senales") and v in r["vistas"]:
                    with self.subTest(n, variable=v):
                        self.assertEqual(r["vistas"][v], d.get("vista") or con_reglas(v, d["senales"]))


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Sueltas(unittest.TestCase):
    def test_una_recursion_que_no_acaba(self):
        """Con mil llamadas a medias cada paso las miraba todas desde cada una, y la página se quedaba pensando."""
        t = trazar("python", "memoria = {0: 0, 1: 1}\ndef fib(n):\n    if n not in memoria:\n        memoria[n] = fib(n - 1) + fib(n + 2)\n    return memoria[n]\nprint(fib(7))\n")
        self.assertEqual(t["error"]["tipo"], "RecursionError")
        # Y un DFS sobre un grafo, que se marca en el dibujo: por dónde va, lo visitado y lo que espera.
        g = trazar("python", "import sys\nsys.setrecursionlimit(10 ** 5)\nadj = [[], [2], [3], [1]]\ncolor = [0] * 4\ncamino = []\ndef dfs(u):\n    color[u] = 1\n    camino.append(u)\n    for v in adj[u]:\n"
                             "        if color[v] == 1:\n            return True\n        if color[v] == 0 and dfs(v - 1):\n            return True\n    color[u] = 2\n    return False\ndfs(1)\n")
        self.assertIn("vista", g["variables"]["adj"])
        self.assertEqual(g["error"]["tipo"], "RecursionError")
        t0 = time.monotonic()
        r = dibuja({"fib": t, "dfs": g})
        self.assertEqual((r["fib"]["mal"], r["dfs"]["mal"], "grafo" in r["dfs"]["usados"]), ([], [], True))
        self.assertLess(time.monotonic() - t0, 14)                        # tardaban tres minutos y veinte segundos

    def test_grafos(self):
        """Grafos de formas variadas: ningún nodo encima de otro ni fuera del dibujo."""
        formas = {"ciclo": [(i, (i + 1) % 9) for i in range(9)], "completo": [(i, j) for i in range(7) for j in range(i)], "estrella": [(0, i) for i in range(1, 12)],
                  "rejilla": [(4 * i + j, 4 * i + j + 1) for i in range(4) for j in range(3)] + [(4 * i + j, 4 * i + j + 4) for i in range(3) for j in range(4)],
                  "sueltos": [(0, 1), (3, 4), (6, 7), (7, 8), (8, 6)], "camino": [(i, i + 1) for i in range(19)]}
        trazas = {}
        for k, e in formas.items():
            n = max(max(a) for a in e) + 1
            for dirigido in (False, True):
                adj = [[b for a, b in e if a == u] + ([] if dirigido else [a for a, b in e if b == u]) for u in range(n)]
                trazas[f"{k} {dirigido}"] = {"formato": 1, "lenguaje": "python", "codigo": [""], "entrada": "", "salida": "", "variables": {"adj": {"tipo": "list", "vista": "grafo"}},
                                             "pasos": [{"linea": 1, "salida": 0, "cambia": {"adj": adj}}], "error": None, "truncada": False, "ms": 0}
        for k, r in dibuja(trazas).items():
            with self.subTest(k):
                self.assertEqual((r["mal"], r["choques"], list(r["usados"])), ([], 0, ["grafo"]))


    def test_a_mano(self):
        """Con StateTracker y sin código que leer, cada cosa se dibuja por su forma."""
        t = StateTracker()
        t.watch(graph={0: [1, 2], 1: [2], 2: []}, dist=[0, -1, -1], grid=[[0, 0, 1], [1, 0, 0]], queue=[0], w={"a": 1}, k=3)
        t.highlight(graph={"visited": [0]})
        t.snapshot("inicio")
        r = dibuja({"t": desde_snapshots(t.snapshots)})["t"]
        self.assertEqual((r["mal"], r["vistas"]), ([], {"graph": "grafo", "dist": "lista", "grid": "rejilla", "queue": "cola", "w": "mapa"}))


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Rango(unittest.TestCase):
    def test_busqueda_en_la_respuesta(self):
        """Se ve entre qué dos se busca, se llamen como se llamen y se escriba como se escriba. Si se busca en una lista ya se ve en ella, y bajar por un árbol o partir en dos no es buscar."""
        mitad = "n = 50\n%s\nwhile %s:\n    m = (%s) // 2\n    if m * m <= n:\n        %s\n    else:\n        %s\nprint(%s)\n"
        H = "#include <bits/stdc++.h>\nusing namespace std;\nbool vale(long long x) { return x * x <= 50; }\n"
        filas = [[0, 51, 25, "b=m"], [0, 25, 12, "b=m"], [0, 12, 6, "a=m"], [6, 12, 9, "b=m"], [6, 9, 7, "a=m"], [7, 9, 8, "b=m"]]
        saltos = [[0, 64, 32, "no"], [0, 32, 16, "no"], [0, 16, 8, "no"], [0, 8, 4, "x=4"], [4, 8, 6, "x=6"], [6, 8, 7, "x=7"]]
        casos = {
            "abierta": ("python", mitad % ("a, b = 0, n + 1", "b - a > 1", "a + b", "a = m", "b = m", "a"), filas, [7, 8]),
            "al revés": ("python", mitad % ("a, b = 0, n + 1", "b - a > 1", "b + a", "a = m", "b = m", "a"), filas, [7, 8]),
            "cerrada": ("python", mitad % ("bajo, alto = 0, 20", "bajo <= alto", "bajo + alto", "bajo = m + 1", "alto = m - 1", "alto"), [[0, 20, 10, "alto=m-1"], [0, 9, 4, "bajo=m+1"], [5, 9, 7, "bajo=m+1"], [8, 9, 8, "alto=m-1"]], [8, 7]),
            "con ? :": ("cpp", H + "int main() {\nlong long a = 0, b = 51;\nwhile (b - a > 1) {\nlong long m = (a + b) >> 1;\n(vale(m) ? a : b) = m;\n}\ncout << a;\n}", filas, [7, 8]),
            "a saltos": ("cpp", H + "int main() {\nlong long x = 0;\nfor (long long paso = 32; paso; paso /= 2)\nif (vale(x + paso)) x += paso;\ncout << x;\n}", saltos, [7, 8]),
            "bit a bit": ("cpp", H + "int main() {\nlong long x = 0;\nfor (int i = 5; i >= 0; i--)\nif (vale(x | 1LL << i)) x |= 1LL << i;\ncout << x;\n}", saltos, [7, 8]),
            "recursiva": ("cpp", H + "long long busca(long long a, long long b) {\nif (b - a == 1) return a;\nlong long m = a + (b - a) / 2;\nreturn vale(m) ? busca(m, b) : busca(a, m);\n}\nint main() { cout << busca(0, 51); }", filas, [7, 8]),
            "la segunda vez": ("python", "def raiz(n):\n" + "".join("    " + li + "\n" for li in (mitad % ("a, b = 0, 51", "b - a > 1", "a + b", "a = m", "b = m", "a")).replace("print(a)", "return a").split("\n")[1:-1]) + "raiz(9)\nraiz(50)\n", filas, [7, 8]),
            "ternaria": ("python", "def f(x): return (x - 7) ** 2\na, b = 0, 18\nwhile b - a > 2:\n    p = a + (b - a) // 3\n    q = b - (b - a) // 3\n    if f(p) < f(q):\n        b = q\n    else:\n        a = p\n", [[0, 18, 6, 12, "b=q"], [0, 12, 4, 8, "a=p"], [4, 12, 6, 10, "b=q"], [4, 10, 6, 8, "a=p"], [6, 10, 7, 9, "b=q"], [6, 9, 7, 8, "b=q"]], [6, 8]),
        }
        decimales = "a, b = 0.0, 16.0\nwhile b - a > 1:\n    m = %s\n    if m * m <= 50:\n        a = m\n    else:\n        b = m\n"
        de_cuatro = [[0, 16, 8, "b=m"], [0, 8, 4, "a=m"], [4, 8, 6, "a=m"], [6, 8, 7, "a=m"]]
        for m in ("(a + b) * 0.5", "a + (b - a) / 2.0", "0.5 * (a + b)"):
            casos[m] = ("python", decimales % m, de_cuatro, [7, 8])
        casos["guardando la mejor en una lista"] = ("python", (mitad % ("mejor = [0] * 4\na, b = 0, n + 1", "b - a > 1", "a + b", "a = m", "b = m", "a")).replace("a = m\n", "mejor[m - m + 1] = max(mejor[m - m + 1], m)\n        a = m\n"), filas, [7, 8])
        casos["con la mitad dentro de una llamada"] = ("python", "cuadra = [i <= 7 for i in range(60)]\ndef sube(v, k):\n    for _ in range(k):\n        v += 1\n    return v\n" + (mitad % ("a, b = 0, n + 1", "b - a > 1", "a + b", "a = m", "b = m", "a")).replace("m * m <= n", "cuadra[sube(0, m)]"), filas, [7, 8])
        no = {
            "en una lista": ("python", "v = [1, 3, 5, 7]\nlo, hi = 0, 4\nwhile lo < hi:\n    m = (lo + hi) // 2\n    if v[m] < 5:\n        lo = m + 1\n    else:\n        hi = m\n"),
            "por un árbol": ("python", "t = [0] * 16\np, l, r = 1, 0, 7\nwhile l < r:\n    m = (l + r) // 2\n    if 5 <= m:\n        p, r = 2 * p, m\n    else:\n        p, l = 2 * p + 1, m + 1\nt[p] = 1\n"),
            "por los dos lados": ("python", "def f(l, r):\n    if r - l < 2:\n        return 1\n    m = (l + r) // 2\n    return f(l, m) + f(m, r)\nf(0, 5)\n"),
        }
        hay = dibuja({k: trazar(q[0], q[1]) for k, q in {**casos, **no}.items() if q[0] == "python" or not falta()})
        for k, r in hay.items():
            with self.subTest(k):
                self.assertEqual(r["mal"], [])
                self.assertEqual((r["rango"]["filas"], r["rango"]["acaba"]) if "rango" in r else None, casos[k][2:] if k in casos else None)


class Pagina(unittest.TestCase):
    def test_html_seguro(self):
        """El código de alguien puede contener </script>: no debe salirse del suyo."""
        h = html_de_traza(trazar("python", 's = "</script><script>alert(1)</script><!--"\nprint(s)\n'), "<b>")
        self.assertEqual(h.count("</script>"), 1)
        self.assertIn("<title>&lt;b&gt;</title>", h)

    def test_varias_en_la_misma(self):
        """Las soluciones de una propuesta, para quien la revisa (contribuir.py --animaciones): se elige cuál, y sus títulos también son de cualquiera."""
        t = trazar("python", "print(1)\n")
        h = html_de_trazas([("Una", t), ("</select><script>", t)])
        self.assertEqual((h.count("</script>"), h.count("<option"), h.count("</select><script>")), (1, 2 + html_de_traza(t).count("<option"), 0))


if __name__ == "__main__":
    unittest.main()
