"""El visor: dibuja todos los pasos de todo el corpus, sin navegador (hace falta node)."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import contribuir
from cpp import falta
from js_renderer import html_de_traza
from tracker import StateTracker
from traza import desde_snapshots, trazar
from vistas.aprender import con_reglas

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
        self.assertEqual({"lista", "texto", "cola", "pila", "prioridad", "mapa", "tabla", "rejilla", "grafo", "arbol", "bosque", "fenwick", "segmentos", "monticulo", "trie",
                          "nodos"} - usados, set())

    def test_python_y_javascript_eligen_lo_mismo(self):
        """Lo que se guarda en una ficha (Python) tiene que ser lo que se ha visto (JavaScript)."""
        for n, r in self.r.items():
            for v, d in self.trazas[n]["variables"].items():
                if d.get("senales") and v in r["vistas"]:
                    with self.subTest(n, variable=v):
                        self.assertEqual(r["vistas"][v], d.get("vista") or con_reglas(v, d["senales"]))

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


class Pagina(unittest.TestCase):
    def test_html_seguro(self):
        """El código de alguien puede contener </script>: no debe salirse del suyo."""
        h = html_de_traza(trazar("python", 's = "</script><script>alert(1)</script><!--"\nprint(s)\n'), "<b>")
        self.assertEqual(h.count("</script>"), 1)
        self.assertIn("<title>&lt;b></title>", h)


if __name__ == "__main__":
    unittest.main()
