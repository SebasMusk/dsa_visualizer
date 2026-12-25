"""El editor y la galería, en un navegador de verdad. Opcional: pip install playwright

Usa el Chromium de Playwright o, si no está, el Chrome del ordenador.
"""
import functools
import tempfile
import threading
import time
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import app
import galeria
import recibidor
from cpp import falta

try:
    from playwright.sync_api import Error, sync_playwright
except ImportError:
    sync_playwright = None


class Callado(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


@unittest.skipIf(sync_playwright is None, "hace falta playwright")
class Navegador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        try:
            try:
                cls.nav = cls.pw.chromium.launch()
            except Error:
                cls.nav = cls.pw.chromium.launch(channel="chrome")
        except Error:
            cls.pw.stop()
            raise unittest.SkipTest("no hay ningún navegador")

    @classmethod
    def tearDownClass(cls):
        cls.nav.close()
        cls.pw.stop()

    def sirve(self, servidor):
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        return f"http://127.0.0.1:{servidor.server_port}"

    def pagina(self, url, ancho=1280):
        p = self.nav.new_page(viewport={"width": ancho, "height": 800})
        self.errores = []
        p.on("pageerror", lambda e: self.errores.append(str(e)))
        p.on("console", lambda m: self.errores.append(m.text) if m.type == "error" else None)
        self.addCleanup(p.close)
        p.goto(url)
        return p

    def espera(self, p, donde, texto, segundos=60):
        fin = time.time() + segundos
        while time.time() < fin:
            if texto in (p.text_content(donde) or ""):
                return
            p.wait_for_timeout(50)
        self.fail(f"{donde} dice «{p.text_content(donde)}», y debería decir «{texto}». Errores: {self.errores}")

    def escribe(self, p, codigo):
        p.evaluate("c => document.querySelector('.CodeMirror').CodeMirror.setValue(c)", codigo)

    def cabe(self, p):
        self.assertLessEqual(p.evaluate("document.documentElement.scrollWidth - innerWidth"), 0, "la página se desplaza de lado")

    def test_editor(self):
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18800)))
        self.espera(p, "#estado", "Listo") if not falta() else None
        self.cabe(p)

        p.click("#l-python")
        self.escribe(p, "class DSU:\n    def __init__(self, n):\n        self.p = list(range(n))\n    def find(self, x):\n        while self.p[x] != x:\n            x = self.p[x]\n        return x\n"
                        "d = DSU(4)\nd.p[3] = 1\nprint(d.find(3))\n")
        self.espera(p, "#outtext", "1")
        self.assertEqual(p.input_value("[data-panel='d.p'] .vcomo"), "bosque")

        self.escribe(p, "a = [3, 1\n")                       # a medias, en vivo
        self.espera(p, "#estado", "ínea")
        self.escribe(p, "a = [3, 1, 2]\na.sort()\nprint(a)\n")
        self.espera(p, "#outtext", "[1, 2, 3]")

        p.click("#b-contribuye")                             # preparar una contribución cambiando un dibujo
        p.select_option("[data-v='a']", "barras")
        p.fill("#f-titulo", "Ordenar tres números")
        p.select_option("#f-tema", "ordenar")
        p.fill("#f-autor", "SebasMusk")
        for c in p.query_selector_all("#ficha input[type=checkbox]"):
            c.check()
        p.click("#f-prepara")
        self.espera(p, "#f-archivo", "ordenar-tres-numeros-sebasmusk.py")
        self.assertIn("a: barras", p.text_content("#f-texto"))
        self.assertIn("github.com", p.get_attribute("#f-enlace", "href"))
        self.assertEqual(self.errores, [])

    def test_casos(self):
        """Varios casos con su salida esperada, un problema que llega de la extensión y volver a lo de antes."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18820)))
        p.click("#l-python")
        self.escribe(p, "print(sorted(map(int, input().split()))[-1])\n")
        p.fill("#entrada", "3 9 2")
        p.fill("#esperada", "9")
        self.espera(p, "#veredicto", "Coincide")
        p.click("#caso-mas")
        p.fill("#entrada", "4 1")
        p.fill("#esperada", "5")
        self.espera(p, "#veredicto", "Sale «4» y se espera «5»")
        self.espera(p, "#pestanas", "1 ✓2 ✗")
        self.espera(p, "#estado", "1 de 2 casos bien")

        recibidor.BUZON.mete({"titulo": "Doble", "juez": "CSES", "url": "https://cses.fi/x", "casos": [{"entrada": "4\n", "esperada": "8\n"}]})
        p.wait_for_selector("#llega:not([hidden])")
        p.click("#llega-nuevo")
        self.escribe(p, "print(2 * int(input()))\n")
        self.espera(p, "#veredicto", "Coincide")
        self.assertEqual(p.input_value("#f-titulo"), "Doble")

        p.click("#b-ejemplos")                               # abrir un ejercicio no pierde lo que se estaba escribiendo
        p.click("#lista button")
        p.wait_for_selector("#b-mio:not([hidden])")
        p.click("#b-mio")
        self.espera(p, "#veredicto", "Coincide")
        self.assertIn("2 * int(input())", p.evaluate("document.querySelector('.CodeMirror').CodeMirror.getValue()"))
        self.assertEqual(self.errores, [])

    def test_recuerda_los_dibujos(self):
        """Un dibujo cambiado a mano vale también para la próxima vez que esa variable se use igual."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18840)))
        p.click("#l-python")
        codigo = "h = [3, 1, 2]\nfor i in range(3):\n    h[i] += 1\n"
        self.escribe(p, codigo)
        p.wait_for_selector("[data-panel='h'] .vcomo")
        p.select_option("[data-panel='h'] .vcomo", "barras")
        self.escribe(p, "x = 1\n")
        p.wait_for_selector("[data-panel='h']", state="detached")
        p.reload()
        self.escribe(p, "# otro programa\n" + codigo)
        p.wait_for_selector("[data-panel='h'] .vcomo")
        self.assertEqual(p.input_value("[data-panel='h'] .vcomo"), "barras")
        self.assertEqual(self.errores, [])

    def test_un_dibujo_que_falla(self):
        """Se escribe su valor, y el resto sigue: el programa se tiene que poder leer igual."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18860)))
        p.click("#l-python")
        self.escribe(p, "a = [3, 1, 2]\nb = {'x': 5}\n")
        p.wait_for_selector("[data-panel='a'] svg")
        p.evaluate("() => { const d = Visor.dibujos().find(d => d.id === 'lista'); window.antes = d.pinta; d.pinta = () => { throw new Error('de prueba'); }; }")
        p.click("#bprev")
        self.assertEqual(p.text_content("[data-panel='a'] .sindibujo"), "[3,1,2]")
        self.assertGreater(p.evaluate("document.querySelector(\"[data-panel='a'] .sindibujo\").offsetHeight"), 0)
        p.evaluate("() => { Visor.dibujos().find(d => d.id === 'lista').pinta = window.antes; }")
        p.click("#bnext")
        self.assertEqual(p.locator(".sindibujo").count(), 0)
        self.assertTrue(p.is_visible("[data-panel='a'] svg") and p.is_visible("[data-panel='b'] svg"))
        self.assertTrue(self.errores and all("de prueba" in e for e in self.errores), self.errores)

    def test_galeria(self):
        with tempfile.TemporaryDirectory() as d:
            n = galeria.construye(Path(d) / "sitio")
            url = self.sirve(ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Callado, directory=Path(d) / "sitio")))
            for ancho in (1280, 390):
                with self.subTest(ancho=ancho):
                    p = self.pagina(url, ancho)
                    p.wait_for_selector("#tarjetas svg")
                    self.assertEqual(p.locator("#tarjetas li").count(), n)
                    self.cabe(p)
                    p.click("#tarjetas li a")
                    p.wait_for_selector("#detalle:not([hidden]) #right .vwrap, #detalle:not([hidden]) #right .nodata")
                    p.press("body", "ArrowRight")
                    self.assertTrue(p.text_content("#counter").startswith("2 /"))
                    self.cabe(p)
                    p.click(".dbar a")
                    p.wait_for_selector("#indice:not([hidden])")
                    self.assertEqual(self.errores, [])


if __name__ == "__main__":
    unittest.main()
