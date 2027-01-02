"""El editor y la galería, en un navegador de verdad. Opcional: pip install playwright

Usa el Chromium de Playwright o, si no está, el Chrome del ordenador. Con NAVEGADOR=firefox o NAVEGADOR=webkit, el motor de Safari,
usa ese: hay que bajarlo antes con «python3 -m playwright install webkit».
"""
import functools
import os
import tempfile
import threading
import time
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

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
        cls.pw, cual = sync_playwright().start(), os.environ.get("NAVEGADOR", "")
        try:
            try:
                cls.nav = getattr(cls.pw, cual or "chromium").launch()
            except Error:
                if cual:                                  # si se pide uno, tiene que estar
                    raise
                cls.nav = cls.pw.chromium.launch(channel="chrome")
        except Error as e:
            cls.pw.stop()
            raise e if cual else unittest.SkipTest("no hay ningún navegador")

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

        self.escribe(p, "adj = [[] for _ in range(4)]\n")     # lo primero que se escribe de un grafo: aún no tiene nada
        self.espera(p, "#right", "4 listas, todas vacías")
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
        p.click("#f-prepara")                                # falta la idea
        self.assertTrue(p.is_hidden("#f-hecha"))
        p.fill("#f-idea", "Los ordena Python.")
        p.click("#f-prepara")
        self.espera(p, "#f-archivo", "ordenar-tres-numeros-sebasmusk.py")
        self.assertIn("# Los ordena Python.\na = [3, 1, 2]", p.text_content("#f-texto"))
        self.assertIn("Propose changes", p.text_content("#f-nota"))
        self.assertIn("a: barras", p.text_content("#f-texto"))
        self.assertIn("github.com", p.get_attribute("#f-enlace", "href"))
        self.assertEqual(self.errores, [])

    def test_con_nada_dibujado(self):
        """Nada más abrir la página, o si el programa no compila, los botones de la animación no hacen nada: no fallan."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18805)))
        p.evaluate("for (const b of ['bover', 'bout', 'bpregunta', 'bnext', 'bprev', 'bplay', 'bplay', 'bpregunta']) document.getElementById(b).click()")
        for tecla in ("Shift+ArrowRight", "ArrowRight", "ArrowLeft"):
            p.keyboard.press(tecla)
        self.assertEqual(self.errores, [])

    def test_moverse_mientras_se_escribe(self):
        """Lo dibujado es de hace un momento: las marcas siguen a sus líneas aunque se escriba encima o se borren."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18810)))
        p.click("#l-python")
        self.escribe(p, "a = [1, 2]\nb = a[0]\nc = b + 1\nd = c + b\n")
        self.espera(p, "#sccode, #estado", "Listo")
        p.wait_for_function("Visor.pasos().length > 3 && Visor.pasos().at(-1).vars.d === 3")
        p.uncheck("#vivo", force=True)
        marcada = """i => { Visor.ir(i); const e = document.querySelector('.linea-paso pre.CodeMirror-line'); return e && e.textContent }"""
        antes = p.evaluate(marcada, 1)
        self.assertTrue(antes.startswith("b = a[0]"), antes)
        p.evaluate("document.querySelector('.CodeMirror').CodeMirror.replaceRange('# nada\\n\\n', {line: 0, ch: 0})")
        self.assertEqual(p.evaluate(marcada, 1), antes)       # dos líneas más abajo, con su valor al lado
        p.evaluate("(cm => cm.replaceRange('', {line: 3, ch: 0}, {line: cm.lineCount(), ch: 0}))(document.querySelector('.CodeMirror').CodeMirror)")
        for i in range(p.evaluate("Visor.pasos().length")):   # y si ya no está, no se marca nada
            p.evaluate(marcada, i)
        self.assertEqual(self.errores, [])

    def test_un_despiste(self):
        """Lo que no da error pero no hace lo que parece: se dice arriba, se marca su línea y, si es la que aún se está escribiendo, se calla."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18815)))
        p.click("#l-python")
        p.fill("#entrada", "7")
        marcadas = "[...document.querySelectorAll('.linea-ojo .CodeMirror-linenumber')].map(x => x.textContent)"
        self.escribe(p, "n = input()\nprint(n * 2)\nm = 3\n")
        self.espera(p, "#estado", "Ojo, línea 2: n es un texto")
        self.assertEqual(p.evaluate(marcadas), ["2"])
        p.hover(".linea-ojo pre.CodeMirror-line")
        self.assertIn("N es un texto", p.get_attribute(".linea-ojo", "title"))
        p.evaluate("(cm => { cm.focus(); cm.replaceRange('k = 1\\n', {line: 0, ch: 0}); cm.setCursor(2, 5); cm.replaceRange(' ', {line: 2, ch: 12}); })(document.querySelector('.CodeMirror').CodeMirror)")
        self.espera(p, "#outtext", "77")
        for _ in range(100):
            if "Ojo" not in p.text_content("#estado"):
                break
            p.wait_for_timeout(50)
        self.assertEqual((p.evaluate(marcadas), "Ojo" in p.text_content("#estado")), ([], False))
        p.click("#b-ejecuta")                                # y al pedir que se ejecute, sí
        self.espera(p, "#estado", "Ojo, línea 3")
        self.escribe(p, "n = int(input())\nprint(n * 2)\n")
        self.espera(p, "#outtext", "14")
        self.assertEqual((p.evaluate(marcadas), self.errores), ([], []))

    def test_ir_al_fallo(self):
        """En el mensaje, «Línea 3» se puede pulsar: lleva a esa línea y, si es la que ha fallado, al paso en el que ha sido."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18817)))
        p.click("#l-python")
        self.escribe(p, "a = [3, 1]\nfor i in range(3):\n    print(a[i])\nprint(0)\n")
        p.click("#b-ejecuta")
        self.espera(p, "#counter", "1 / ")
        self.espera(p, "#estado", "i vale 2, y «a» tiene 2 (del 0 al 1)")
        p.click("#estado button")
        cuenta = p.text_content("#counter").split(" / ")
        self.assertEqual(cuenta[0], cuenta[1])
        self.assertEqual(p.evaluate("(c => [c.hasFocus(), c.getCursor().line, c.getCursor().ch])(document.querySelector('.CodeMirror').CodeMirror)"), [True, 2, 4])
        self.assertEqual(self.errores, [])

    def test_de_donde_sale(self):
        """Lo que sale no es lo que se espera: se dice qué variable es, y al pulsar «línea 4» o «paso 6» se va allí. También si solo se cambia lo que se espera."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18818)))
        p.click("#l-python")
        self.escribe(p, "n = int(input())\nveces = 0\nfor i in range(n):\n    veces += 1\nprint(veces)\n")
        p.fill("#entrada", "4")
        self.espera(p, "#outtext", "4")
        p.fill("#esperada", "2")
        self.espera(p, "#estado", "El «4» es veces, y la línea 4 le suma 1 en todas las vueltas")
        p.click("#estado button")
        self.espera(p, "#outtext", "sin salida")
        self.assertIn("veces += 1", p.text_content("#badge"))
        p.fill("#esperada", "4")
        self.espera(p, "#estado", "La salida coincide")
        self.escribe(p, "n = int(input())\nm = 0\nfor i in range(n):\n    m = max(m, i * i)\nprint(m)\n")
        self.espera(p, "#estado", "en el paso ")
        dice = [b.text_content() for b in p.query_selector_all("#estado button")]
        self.assertEqual(dice[0], "línea 4")
        p.click("#estado button:nth-of-type(2)")
        self.assertEqual("Paso " + p.text_content("#counter").split(" / ")[0], dice[1].replace("paso", "Paso"))
        self.assertEqual(self.errores, [])

    def test_no_escribe_nada(self):
        """El programa tiene con qué escribir y no llega: se dice por qué, y el caso está mal. Si aún no hay nada que escriba, no se dice nada."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18990)))
        p.click("#l-python")
        p.fill("#entrada", "3\n1 2 3")
        p.fill("#esperada", "6")
        self.escribe(p, "n = int(input())\na = list(map(int, input().split()))\n")
        self.espera(p, "#veredicto", "Aún no escribe nada")
        self.espera(p, "#estado", "Listo")
        self.assertFalse(p.is_visible("#caso-linea"))
        self.escribe(p, "n = int(input())\na = list(map(int, input().split()))\nif n > 3:\n    print(sum(a))\n")
        self.espera(p, "#estado", "No ha escrito nada: escribe la línea 4, pero la condición de la línea 3 no se cumple")
        self.assertEqual((p.text_content("#veredicto"), p.text_content("#pestanas"), p.is_visible("#caso-linea")), ("No escribe nada", "1 ✗", True))
        p.click("#caso-linea")
        self.espera(p, "#l-sirven", "línea 3")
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
        self.assertEqual((p.text_content("#e-titulo"), p.get_attribute("#e-enunciado", "href")), ("Doble", "https://cses.fi/x"))
        p.click("#b-contribuye")
        self.assertEqual((p.input_value("#f-titulo"), p.input_value("#f-problema")), ("Doble", "https://cses.fi/x"))
        self.assertEqual(self.errores, [])

    def test_escribir_en_otro_editor(self):
        """python3 app.py mia.py: se dibuja al guardar. Los casos se quedan, y lo que se cambie en la página no se pierde ni va a su archivo."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        self.addCleanup(app.ARCHIVO.sigue, None)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "mía.py"
            f.write_text("a = list(map(int, input().split()))\nprint(sum(a))\n", encoding="utf-8")
            app.ARCHIVO.sigue(f)
            p = self.pagina(self.sirve(app.servidor(18997)) + "/#archivo")
            self.espera(p, "#archivo", "mía.py")
            p.fill("#entrada", "1 2 3")
            self.espera(p, "#outtext", "6")
            f.write_text("a = list(map(int, input().split()))\nprint(max(a))\n", encoding="utf-8")
            self.espera(p, "#outtext", "3")
            self.assertEqual(p.input_value("#entrada"), "1 2 3")
            p.evaluate("document.querySelector('.CodeMirror').CodeMirror.replaceRange('# aquí\\n', {line: 0, ch: 0})")
            f.write_text("a = list(map(int, input().split()))\nprint(min(a))\n", encoding="utf-8")
            self.espera(p, "#archivo", "Lo que habías cambiado aquí está en Mis programas")
            self.espera(p, "#outtext", "1")
            p.click("#b-ejemplos")
            p.click("#temas [data-t='mios']")
            self.assertIn("mía.py", p.text_content("#lista .mio b"))
            p.keyboard.press("Escape")
            self.assertEqual(f.read_text(encoding="utf-8"), "a = list(map(int, input().split()))\nprint(min(a))\n")
            p.reload()
            self.espera(p, "#archivo", "mía.py")
            self.assertEqual(p.input_value("#entrada"), "1 2 3")
        self.assertEqual(self.errores, [])

    def test_pegar_un_programa(self):
        """Lo que se copia de una web trae espacios que no lo son: no se ven, y no compilaría. Al pegarlo pasan a ser normales; y si los escribe alguien, se quedan."""
        p = self.pagina(self.sirve(app.servidor(18995)))
        p.click("#l-python")
        pega = "([t, como]) => { const c = document.querySelector('.CodeMirror').CodeMirror; c.setValue(''); c.replaceSelection(t, null, como); return c.getValue(); }"
        copiado = "\ufeffn = 2\nif n:\n\u00a0\u00a0\u00a0\u00a0print('ñ',\u2009n)\u200b\n"
        self.assertEqual(p.evaluate(pega, [copiado, "paste"]), "n = 2\nif n:\n    print('ñ', n)\n")
        self.assertEqual(p.evaluate(pega, ["a\u00a0b", "+input"]), "a\u00a0b")
        self.assertEqual(self.errores, [])

    def test_pegar_el_ejemplo(self):
        """El ejemplo de un enunciado se pega entero, con sus títulos: cada cosa va a su caja, y si trae varios, un caso por cada uno. Lo escrito no se pisa."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18985)))
        p.click("#l-python")
        self.escribe(p, "n = int(input())\nprint(sum(map(int, input().split())))\n")

        def pega(caja, texto, html=""):                       # True si lo ha repartido; si no, lo pega el navegador como siempre
            return p.evaluate("""([caja, texto, html]) => { const c = document.querySelector(caja), e = new Event('paste', {bubbles: true, cancelable: true}); c.focus();      // Safari no deja hacer un ClipboardEvent con algo dentro
                                 Object.defineProperty(e, 'clipboardData', {value: {getData: que => que === 'text/html' ? html : texto}}); c.dispatchEvent(e); return e.defaultPrevented; }""", [caja, texto, html])

        def casos():
            return p.evaluate("Casos.todos().map(c => [c.entrada, c.esperada])")

        self.assertTrue(pega("#entrada", "Examples\nInput\nCopy\n3\n1 2 3\nOutput\nCopy\n6\nInput\nCopy\n1\n5\nOutput\nCopy\n5\nNote\nIn the first example…"))
        self.assertEqual((p.input_value("#entrada"), p.input_value("#esperada"), casos()), ("3\n1 2 3", "6", [["3\n1 2 3", "6"], ["1\n5", "5"]]))
        self.espera(p, "#pestanas", "1 ✓2 ✓")
        # La caja no está vacía ni se ha elegido entera: es un caso más. En una tabla como la de Kattis, las etiquetas dicen qué es de quién.
        tabla = "<table><tr><th>Sample Input 1</th><th>Sample Output 1</th></tr><tr><td><pre>2\n4 4\n</pre></td><td><pre>8\n</pre></td></tr></table><p>4 + 4 = 8.</p>"
        self.assertTrue(pega("#entrada", "Sample Input 1\tSample Output 1\n2\n4 4\n8\n\n4 + 4 = 8.", tabla))
        self.assertEqual(casos(), [["3\n1 2 3", "6"], ["1\n5", "5"], ["2\n4 4", "8"]])
        self.espera(p, "#pestanas", "1 ✓2 ✓3 ✓")
        # Elegida entera, se cambia. Los de Codeforces llevan cada línea en su <div>, y los antiguos, <br>.
        p.evaluate("document.querySelector('#entrada').select()")
        lineas = "<div class=title>Input<div>Copy</div></div><pre><div>2</div><div>5 5</div></pre><div class=title>Output<div>Copy</div></div><pre>10<br></pre>"
        self.assertTrue(pega("#entrada", "Input\nCopy\n2\n5 5\nOutput\nCopy\n10", lineas))
        self.assertEqual(casos(), [["3\n1 2 3", "6"], ["1\n5", "5"], ["2\n5 5", "10"]])
        self.assertFalse(pega("#entrada", "2\n5 6"))         # sin títulos no hay nada que repartir
        self.assertFalse(pega("#entrada", "Output\n7"))      # y la salida ya estaba escrita
        self.assertTrue(pega("#esperada", "Input\n2\n5 5\nOutput\n10"))      # ese ya está: va a él
        self.assertEqual(len(casos()), 3)
        p.click("#caso-menos")
        p.click("#caso-mas")
        self.assertTrue(pega("#esperada", "Output\nCopy\n9"))
        self.assertTrue(pega("#entrada", "InputCopy\n1\n9"))
        self.assertEqual(casos()[-1], ["1\n9", "9"])
        self.espera(p, "#pestanas", "1 ✓2 ✓3 ✓")
        self.assertEqual(self.errores, [])

    def codigo(self, p, espera):
        """Espera a que en el editor esté justo ese código."""
        fin = time.time() + 10
        while (c := p.evaluate("document.querySelector('.CodeMirror').CodeMirror.getValue()")) != espera and time.time() < fin:
            p.wait_for_timeout(50)
        self.assertEqual(c, espera)

    def test_que_ha_pasado_con_la_entrada(self):
        """Junto a la entrada pone si se ha leído entera. Si no, dónde se ha quedado, y si la salida sale mal puede ser por eso."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18975)))
        p.click("#l-cpp")
        self.escribe(p, "#include <bits/stdc++.h>\nusing namespace std;\nint main() {\n    int n, s = 0;\n    cin >> n;\n    while (n--) {\n        int x;\n        cin >> x;\n        s += x;\n    }\n    cout << s;\n}\n")
        p.fill("#entrada", "3\n1 2 3")
        self.espera(p, "#outtext", "6")
        self.espera(p, "#leida", "Leída entera")
        p.fill("#entrada", "3\n1 2 3\n4 5\n6")
        self.espera(p, "#leida", "Sin leer: «4 5» y más")
        p.fill("#esperada", "21")
        self.espera(p, "#estado", "La salida no es la esperada, y queda entrada sin leer")
        p.fill("#entrada", "3\n1 dos 3")
        self.espera(p, "#leida", "Se para en «dos»")
        self.espera(p, "#estado", "La salida no es la esperada: la línea 8 espera un número y en la entrada pone «dos»")
        p.fill("#esperada", "")
        p.fill("#entrada", "3\n1 99999999999")
        self.espera(p, "#estado", "La línea 8 lee «99999999999», que no cabe en esa variable: ¿long long?")
        p.fill("#entrada", "3\n[1, 2, 3]")
        self.espera(p, "#estado", "La línea 8 espera un número y en la entrada pone «[1,». Los datos van separados por espacios, sin corchetes ni comas")
        p.fill("#entrada", "n = 3\n1 2 3")
        self.espera(p, "#estado", "La línea 5 espera un número y en la entrada pone «n = 3». En la entrada van solo los datos, sin «n =»")
        p.fill("#entrada", "3\n1 2")
        self.espera(p, "#leida", "Falta para la línea 8")
        self.espera(p, "#estado", "La línea 8 quiere leer más y ya no queda nada en la entrada")
        p.click("#l-python")
        self.escribe(p, "n = int(input())\na = list(map(int, input().split()))\nprint(sum(a))\n")
        p.fill("#entrada", "3\n1\u00a02 3\n4")
        self.espera(p, "#outtext", "6")
        self.espera(p, "#leida", "Sin leer: «4»")

    def test_resolver_una_clase(self):
        """Los de LeetCode empiezan con la clase y su método por hacer, en el sitio de escribir. Y al buscar, el que se llama justo así sale el primero."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18880)))
        p.click("#l-python")
        p.click("#b-ejemplos")
        p.fill("#busca", "invert binary tree")
        p.click("#lista [data-a]")
        self.espera(p, "#estado", "La salida coincide")
        p.click("#e-cambia")
        self.codigo(p, "class Solution:\n    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:\n        ")
        self.assertEqual(p.text_content("#estado"), "Escribe el método")
        p.keyboard.type("if root:\nroot.left, root.right = self.invertTree(root.right), self.invertTree(root.left)\n")      # la sangría la pone el editor
        p.keyboard.press("Shift+Tab")
        p.keyboard.type("return root")
        self.espera(p, "#estado", "Pulsa «Comprobar»")
        p.click("#e-prueba")
        self.espera(p, "#estado", "casos, todos bien")

    def test_resolver_un_ejercicio(self):
        """Se abre uno hecho, se intenta sin verlo, sale, y nada de lo escrito se pierde."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18880)))
        p.click("#l-python")
        self.escribe(p, "# Lo mío\nprint(1)\n")
        p.click("#b-ejemplos")
        p.fill("#busca", "missing number")                      # también por su nombre original
        p.click("#lista [data-a]")
        self.espera(p, "#estado", "La salida coincide")
        hecho = p.evaluate("document.querySelector('.CodeMirror').CodeMirror.getValue()")
        p.click("#e-cambia")                                 # «Resolverlo yo»: en blanco, con el mismo caso
        self.codigo(p, "")
        p.click("#e-pista")
        self.assertGreater(len(p.text_content("#e-idea")), 20)
        self.escribe(p, "n = int(input())\nprint(0)\n")
        self.espera(p, "#veredicto", "Sale «0» y se espera")
        ejemplo = p.input_value("#esperada").strip()
        self.escribe(p, f"print({ejemplo})\n")               # el ejemplo sale por casualidad: «Comprobar» encuentra con qué no
        self.espera(p, "#estado", "Pulsa «Comprobar»")
        p.click("#e-prueba")
        self.espera(p, "#estado", "Con este caso no sale")
        self.assertEqual(p.text_content("#pestanas"), "1 ✓2 ✗")
        self.assertIn(f"Sale «{ejemplo}» y se espera", p.text_content("#veredicto"))
        self.assertNotEqual(p.input_value("#entrada"), "")
        mio = "n = int(input())\nprint(n * (n + 1) // 2 - sum(map(int, input().split())))\n"
        self.escribe(p, mio)
        self.espera(p, "#estado", "Los 2 casos, bien")
        p.click("#caso-menos")
        p.click("#e-prueba")
        self.espera(p, "#estado", "casos, todos bien")
        p.click("#b-ejecuta")                                # y no lo pisa lo que llegue después con el mismo programa
        p.wait_for_timeout(1500)
        self.assertIn("casos, todos bien", p.text_content("#estado"))

        p.click("#caso-mas")                                 # qué debería salir con otra entrada lo dice la solución
        p.fill("#entrada", "3\n3 1\n")
        p.click("#e-calcula")
        self.espera(p, "#veredicto", "Coincide")
        self.assertEqual(p.input_value("#esperada").strip(), "2")

        p.click("#e-cambia")                                 # «Solución», y volver a la suya
        self.codigo(p, hecho)
        self.assertEqual(p.text_content("#e-cambia"), "Seguir con la mía")
        p.click("#e-cambia")
        self.codigo(p, mio)

        p.reload()                                           # sigue ahí al volver otro día
        self.espera(p, "#e-titulo", "El número que falta")
        self.codigo(p, mio)
        p.click("#b-ejemplos")
        p.wait_for_selector("#lista .hecho")
        self.assertEqual(p.locator("#lista .hecho").count(), 1)
        p.click("#temas [data-t=mios]")
        self.assertEqual(p.locator("#lista .mio b").all_text_contents(), ["El número que falta", "Lo mío"])
        p.click("#lista .mio >> nth=1 >> .quita")
        self.espera(p, "#lista", "Borrado: Lo mío")
        p.click("#lista .ido button")
        p.click("#lista .mio >> nth=0 >> [data-m]")
        self.codigo(p, "# Lo mío\nprint(1)\n")
        self.assertEqual(self.errores, [])

    def test_en_que_linea_esta(self):
        """El botón sale cuando un caso no coincide; dice la línea, lleva a ella, y el cambio solo se ve si se pide."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18975)))
        p.click("#l-python")
        self.escribe(p, "n = int(input())\na = list(map(int, input().split()))\nmejor = 0\nfor x in a:\n    mejor = max(mejor, x)\nprint(mejor)\n")
        p.fill("#entrada", "3\n4 1 7\n")
        p.fill("#esperada", "7")
        self.espera(p, "#estado", "La salida coincide")
        self.assertFalse(p.is_visible("#caso-linea"))
        p.click("#caso-mas")
        p.fill("#entrada", "2\n-5 -3\n")
        p.fill("#esperada", "-3")
        self.espera(p, "#estado", "1 de 2 casos bien")
        p.click("#caso-linea")
        self.espera(p, "#l-sirven", "Cambiando algo pequeño en la línea 3, pasan los 2 casos.")
        self.assertFalse(p.is_visible("#l-sirven pre"))
        p.click("text=Ver el cambio")
        self.assertEqual(p.text_content("#l-sirven pre").split("\n")[:2], ["- mejor = 0", '+ mejor = -float("inf")'])
        self.cabe(p)
        p.click("#l-sirven button >> nth=0")
        self.assertFalse(p.is_visible("#d-linea"))
        self.assertEqual(p.evaluate("document.querySelector('.CodeMirror').CodeMirror.getCursor().line"), 2)
        self.escribe(p, "print('hola')\n")
        self.espera(p, "#estado", "0 de 2 casos bien")
        p.click("#caso-linea")
        self.espera(p, "#l-dice", "con ninguno pasan los 2 casos")
        p.click("#d-linea .dcab button")
        self.escribe(p, "n = int(input())\na = sorted(map(int, input().split()))\nprint(a[n])\n")      # y si se rompe, también
        self.espera(p, "#estado", "Línea 3: ")
        p.click("#caso-linea")
        self.espera(p, "#l-sirven", "Cambiando algo pequeño en la línea 3, pasan los 2 casos.")
        va = {"probados": 9, "hay": 9, "casos": 12, "sirven": [], "lineas": 0, "acaba": True}      # y con dos fallos a la vez, lo que cuente el servidor
        uno, otro = {"linea": 3, "antes": "print(a[n])", "luego": "print(a[n - 1])", "pasan": 8, "pasaban": 5}, {"linea": 2, "pon": "a.sort()", "donde": "detras"}
        for mas, dice in (({"dos": [uno, otro]}, "Cambiando algo pequeño en la línea 3, pasan 8 de los 12 casos. Ver el cambio- print(a[n])\n+ print(a[n - 1])\n"
                                                 "Y además con algo más justo detrás de la línea 2, pasan los 12 casos. Ver el cambio+ a.sort()\n"),
                          ({"mejora": uno}, "Cambiando algo pequeño en la línea 3, pasan 8 de los 12 casos, y ahora 5. Ver el cambio")):
            p.click("#d-linea .dcab button")
            p.route("**/api/linea", lambda r, _, mas=mas: r.fulfill(json={**va, **mas}))
            p.click("#caso-linea")
            self.espera(p, "#l-sirven", dice)
        def parecen(r, pide):                                               # y si por los casos puede ser de dos ejercicios, se prueba con los de cada uno
            d = pide.post_data_json
            r.fulfill(json={**va, "sirven": [otro] * (d["archivo"] == "b"), "lineas": 1} if d.get("archivo") else {"parecen": [{"archivo": "a", "titulo": "Uno"}, {"archivo": "b", "titulo": "El otro"}]})
        p.click("#d-linea .dcab button")
        p.route("**/api/linea", parecen)
        p.click("#caso-linea")
        self.espera(p, "#l-dice", "parece «El otro»")
        self.espera(p, "#l-sirven", "Con algo más justo detrás de la línea 2, pasan los 12 casos.")
        self.assertEqual(self.errores, [])

    def test_cuanto_tarda(self):
        """Las barras, una por tamaño; lo que se saca de ellas; y si se cierra a medias, se para."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18970)))
        def titulo():
            for _ in range(400):
                if (t := p.text_content("#m-titulo")) not in ("", "Midiendo…"):
                    return t
                p.wait_for_timeout(50)
            self.fail("no acaba de medir")
        lee = "n = int(input())\na = list(map(int, input().split()))\n"
        p.click("#l-python")
        self.escribe(p, lee + "print(sum(a.count(x) for x in a))\n")
        p.fill("#entrada", "5\n4 1 7 7 2\n")
        self.espera(p, "#outtext", "7")
        p.click("#caso-mide")
        self.assertRegex(titulo(), r"^En un segundo da tiempo hasta n = [\d\u202f]+, más o menos$")
        self.assertRegex(p.text_content("#m-porque"), r"^Al doblar n, tarda [345](,\d)? veces más: crece como n[²³]\.$")
        self.assertEqual(p.locator("#m-formas th").all_text_contents(), ["ya ordenados", "de mayor a menor", "todos iguales"])
        self.assertEqual(p.text_content("#m-peor"), "")
        filas = p.locator("#m-barras tr")
        self.assertGreater(filas.count(), 5)
        self.assertTrue(p.is_visible("#m-tam"))
        p.click("#m-como")                                   # de ahí, a cómo se hacen
        self.assertTrue(p.is_visible("#d-busca") and not p.is_visible("#d-mide"))
        self.espera(p, "#b-muestra", "\n")
        p.click("#d-busca .dcab button")

        self.escribe(p, lee + "b = [0] * 50\nfor i in range(n):\n    b[i] = a[i]\n")
        self.espera(p, "#estado", "Listo")
        p.click("#caso-mide")
        self.assertEqual(titulo(), "Con n = 64 se rompe")
        self.assertRegex(p.text_content("#m-porque"), "^Línea 5: ")
        p.click("#d-mide .dcab button")

        self.escribe(p, lee + "for i in range(1, n):\n    if a[i] < a[i - 1]:\n        break\nelse:\n    while a: pass\n")      # con los datos ordenados no acaba
        self.espera(p, "#estado", "Listo")
        p.click("#caso-mide")
        self.assertRegex(titulo(), "^Con n = 200\u202f000 tarda .*, pero no siempre$")
        self.assertEqual(p.text_content("#m-peor"), "Con los datos ya ordenados, tarda más de 2 segundos.")
        self.assertGreater(p.locator("#m-formas .tarde").first.bounding_box()["width"], 100)
        p.click("#d-mide .dcab button")

        self.escribe(p, "print(7)\n")
        p.fill("#entrada", "")
        self.espera(p, "#outtext", "7")
        p.click("#caso-mide")
        self.assertRegex(titulo(), "^Con la entrada que hay tarda ")
        self.assertFalse(p.is_visible("#m-tabla") or p.is_visible("#m-tam"))
        p.click("#d-mide .dcab button")

        pedidas = []
        p.on("request", lambda r: pedidas.append(r.url) if "/api/medir" in r.url else None)
        self.escribe(p, "n = int(input())\ni = 0\nwhile i < 200000: i += 1\nprint(i)\n")
        p.fill("#entrada", "5\n")
        p.click("#caso-mide")
        while not pedidas:
            p.wait_for_timeout(10)
        p.click("#d-mide .dcab button")
        p.wait_for_timeout(300)
        van = len(pedidas)
        p.wait_for_timeout(300)
        self.assertEqual(len(pedidas), van)                  # cerrado, ya no se mide más
        self.escribe(p, "print(\n")
        p.click("#caso-mide")                                 # no compila: se dice donde siempre
        self.espera(p, "#estado", "No compila")
        self.assertFalse(p.is_visible("#d-mide"))

        p.click("#b-ejemplos")                               # en un ejercicio, también cuánto tarda su solución con lo mismo
        p.fill("#busca", "distinct numbers")
        p.click("#lista [data-a]")
        self.espera(p, "#estado", "La salida coincide")
        p.click("#e-cambia")
        p.click("#l-python")
        self.escribe(p, "input()\nv = []\nfor x in input().split():\n    if x not in v:\n        v.append(x)\nprint(len(v))\n")
        self.espera(p, "#veredicto", "Coincide")
        p.click("#caso-mide")
        self.assertRegex(titulo(), "^En un segundo da tiempo hasta n = ")
        self.espera(p, "#m-otra", "La solución del ejercicio, con n = ")

    def test_buscar_un_fallo(self):
        """Del ejemplo saca cómo son las entradas; con otro programa encuentra la más pequeña que falla, y la deja como un caso más."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18960)))
        en = lambda donde, texto=None: p.evaluate("([d, t]) => { const c = document.querySelector(d + ' .CodeMirror').CodeMirror; if (t !== null) c.setValue(t); return c.getValue(); }", [donde, texto])      # noqa: E731
        p.click("#l-python")
        lee = "n = int(input())\na = list(map(int, input().split()))\n"
        self.escribe(p, "# El mayor\n" + lee + "m = 0\nfor x in a:\n    m = max(m, x)\nprint(m)\n")
        p.fill("#entrada", "5\n-1 3 -2 5 2\n")
        self.espera(p, "#outtext", "5")
        p.click("#caso-busca")
        self.espera(p, "#b-muestra", "\n")
        self.assertIn("[randint(-10, 10) for _ in range(n)]", en("#b-genera"))
        antes = p.text_content("#b-muestra")
        p.click("#b-otra")
        self.assertNotEqual(p.text_content("#b-muestra"), antes)
        p.click("#b-busca")                                  # sin nada con qué comparar
        self.espera(p, "#b-estado", "no se rompe con ninguna")
        self.assertIn("no hay con qué compararlo", p.text_content("#b-estado"))       # que no se rompa no es que esté bien
        self.assertEqual(p.get_attribute("#b-estado", "class"), "ojo")
        en("#b-genera", "print(1")
        self.espera(p, "#b-muestra", "falta cerrar")
        self.assertEqual(p.text_content("#b-estado"), "")
        p.click("#b-vuelve")
        self.espera(p, "#b-muestra", "\n")
        for trozo, tiene in (("una permutación", "sample(range(1, n + 1), n)"), ("un grafo conexo", "aristas |= ")):      # uno en lugar del otro
            p.click(f"#b-trozos >> text={trozo}")
            self.assertIn(tiene, en("#b-genera"))
            self.assertEqual(en("#b-genera").count("n = "), 1)
        en("#b-genera", "from random import *\nprint(7)\n")          # y detrás de lo suyo
        p.click("#b-trozos >> text=un árbol")
        self.assertRegex(en("#b-genera"), r"^from random import \*\nprint\(7\)\nn = randint")
        self.espera(p, "#b-muestra", "7\n")
        p.click("#b-vuelve")
        self.espera(p, "#b-muestra", "\n")
        suyo = en("#b-genera").replace("-10, 10", "-5, 5")
        en("#b-genera", suyo)
        en("#b-codigo", lee + "print(max(a))\n")
        p.click("#b-busca")
        self.espera(p, "#estado", "Con esta entrada falla")
        self.assertFalse(p.is_visible("#d-busca"))
        self.assertRegex(p.input_value("#entrada"), r"^1\n-[1-5]\n$")
        self.assertRegex(p.text_content("#veredicto"), "^Sale «0» y se espera «-[1-5]»$")
        self.assertEqual(p.locator("#pestanas button").count(), 2)
        self.escribe(p, "# El mayor\n" + lee + "print(max(a))\n")
        self.espera(p, "#veredicto", "Coincide")

        p.reload()                                           # lo que se escribió para buscar, también se guarda
        self.espera(p, "#pestanas", "2 ✓")
        p.click("#caso-busca")
        self.espera(p, "#b-muestra", "\n")
        self.assertEqual((en("#b-genera"), en("#b-codigo")), (suyo, lee + "print(max(a))\n"))
        p.click("#b-busca")
        self.espera(p, "#b-estado", "no ha fallado con ninguna")
        p.click("#d-busca .dcab button")

        p.click("#b-ejemplos")                               # y si es un ejercicio, se compara con su solución
        p.fill("#busca", "missing number")
        p.click("#lista [data-a]")
        self.espera(p, "#estado", "La salida coincide")
        p.click("#e-cambia")
        self.escribe(p, "n = int(input())\na = sorted(map(int, input().split()))\nprint(next(i + 1 for i in range(n) if a[i] != i + 1))\n")
        self.espera(p, "#estado", "Pulsa «Comprobar»")
        p.click("#caso-busca")
        self.espera(p, "#b-muestra", "\n")
        self.assertEqual((p.is_visible("#b-solucion"), p.is_visible("#b-codigo")), (True, False))
        p.click("#b-busca")
        self.espera(p, "#estado", "Línea 3: ")                # si falta el último, se sale de la lista
        self.assertEqual(p.input_value("#entrada"), "2\n1\n")
        self.assertEqual(p.input_value("#esperada"), "2\n")
        p.set_viewport_size({"width": 390, "height": 800})
        p.click("#caso-busca")
        self.cabe(p)
        self.assertEqual(self.errores, [])

    def test_de_que_ejercicio_es(self):
        """Un programa suelto con el ejemplo del enunciado: se reconoce el ejercicio, se compara con su solución y sale la entrada más pequeña que falla."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18970)))
        p.click("#l-python")
        # Cuenta también los huecos entre las paredes: le falta mirar si la casilla es suelo
        suyo = "n, m = map(int, input().split())\ng = [input() for _ in range(n)]\nvisto = [[False] * m for _ in range(n)]\nsalas = 0\nfor i in range(n):\n    for j in range(m):\n        if visto[i][j]:\n            continue\n" \
               "        salas += 1\n        pila = [(i, j)]\n        while pila:\n            f, c = pila.pop()\n            if not (0 <= f < n and 0 <= c < m) or visto[f][c] or g[f][c] != '.':\n                continue\n            visto[f][c] = True\n" \
               "            pila += [(f + 1, c), (f - 1, c), (f, c + 1), (f, c - 1)]\nprint(salas)\n"
        self.escribe(p, suyo)
        p.fill("#entrada", "3 5\n#####\n#.#.#\n#####\n")
        p.fill("#esperada", "2\n")
        self.espera(p, "#veredicto", "y se espera «2»")
        p.click("#caso-busca")
        self.espera(p, "#b-parece", "Contar habitaciones")
        self.assertTrue(p.is_hidden("#b-noes"))
        p.click("#b-parece >> text=Contar habitaciones")
        self.espera(p, "#estado", "Con esta entrada falla")
        self.assertEqual((p.input_value("#entrada"), p.input_value("#esperada")), ("1 1\n#\n", "0\n"))
        self.codigo(p, suyo)                                 # su programa, tal cual; y ya se sabe qué está resolviendo
        self.assertEqual(p.text_content("#e-titulo"), "Contar habitaciones")
        p.click("#caso-busca")
        self.espera(p, "#b-solucion", "la solución de «Contar habitaciones»")
        self.espera(p, "#b-muestra", "\n")
        self.assertIn("choice(", p.evaluate("document.querySelector('#b-genera .CodeMirror').CodeMirror.getValue()"))
        p.click("#b-noes")                                   # si no era ese, se dice cuál es, escribiendo
        self.assertTrue(p.is_visible("#b-cual"))
        self.assertTrue(p.is_hidden("#ejercicio"))
        self.espera(p, "#b-parece", "Contar habitaciones")
        opciones = p.locator("#b-nombres option").evaluate_all("os => os.map(o => o.value)")
        cual = next(o for o in opciones if "Counting Rooms, 1192" in o)
        self.assertGreater(len(opciones), 500)
        p.fill("#b-es", cual)
        self.espera(p, "#e-titulo", "Contar habitaciones")
        self.assertEqual(self.errores, [])

    def test_los_dos_lenguajes(self):
        """El botón del lenguaje no saca a nadie de su ejercicio: enseña la otra solución, o deja escribir la suya, con los mismos casos."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18975)))
        codigo = lambda: p.evaluate("document.querySelector('.CodeMirror').CodeMirror.getValue()")      # noqa: E731
        p.click("#l-python")
        p.click("#b-ejemplos")
        p.fill("#busca", "missing number")
        p.wait_for_selector("#lista [data-a]")
        self.assertEqual(p.locator("#lista [data-a]").count(), 1)                          # uno, no uno por lenguaje
        self.assertEqual(p.text_content("#lista .len"), "C++, Python")
        p.click("#lista [data-a]")
        self.espera(p, "#estado", "La salida coincide")
        self.assertNotIn("#include", codigo())
        p.click("#caso-mas")
        p.fill("#entrada", "3\n3 1\n")
        if not falta():
            p.click("#l-cpp")
            p.wait_for_function("document.querySelector('.CodeMirror').CodeMirror.getValue().includes('#include')")
            self.assertEqual(p.text_content("#e-titulo"), "El número que falta")
            self.assertEqual(p.locator("#pestanas button").count(), 2)                       # con los casos que tenía
            p.click("#l-python")
            self.espera(p, "#estado", "")
        self.assertNotIn("#include", codigo())
        p.click("#e-cambia")                                 # resolviéndolo: en blanco en los dos, y cada uno guarda lo suyo
        self.codigo(p, "")
        mio = "n = int(input())\nprint(0)\n"
        self.escribe(p, mio)
        self.espera(p, "#veredicto", "Sale «0»")
        if not falta():
            p.click("#l-cpp")
            p.wait_for_function("document.querySelector('.CodeMirror').CodeMirror.getValue().includes('int main()')")
            self.assertEqual((p.text_content("#e-titulo"), p.text_content("#e-cambia")), ("El número que falta", "Solución"))
            self.escribe(p, "#include <iostream>\nint main() { std::cout << 7; }\n")
            self.espera(p, "#veredicto", "Sale «7»")
            p.click("#l-python")
            self.codigo(p, mio)
            p.click("#l-cpp")
            p.wait_for_function("document.querySelector('.CodeMirror').CodeMirror.getValue().includes('std::cout << 7')")
        self.assertEqual(self.errores, [])

    def test_interactivo(self):
        """El programa pregunta y un juez le contesta: se escribe, se ve la conversación, y los hay entre los ejercicios."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18970)))
        juez = lambda texto=None: p.evaluate("t => { const c = document.querySelector('#juez .CodeMirror').CodeMirror; if (t !== null) c.setValue(t); return c.getValue(); }", texto)      # noqa: E731
        adivina = "lo, hi = 1, 1000\nwhile lo < hi:\n    m = (lo + hi) // 2\n    print('?', m)\n    if input() == 'YES':\n        lo = m + 1\n    else:\n        hi = m\nprint('!', lo)\n"
        p.click("#l-python")
        self.escribe(p, "# Adivina\n" + adivina)
        self.espera(p, "#estado", "se ha acabado la entrada")
        p.click("#juez-pon")
        self.assertEqual((p.is_visible("#esperada"), p.is_visible("#caso-mide"), p.text_content("#r-entrada")), (False, False, "Lo que solo sabe el juez"))
        p.fill("#entrada", "437")
        self.espera(p, "#v-juez", "Lo da por bueno")
        p.keyboard.press("Escape")
        p.evaluate("Visor.ir(Visor.pasos().length - 1)")
        self.assertTrue(p.text_content("#outtext").startswith("? 500\n← NO\n? 250\n← YES\n"))
        self.assertTrue(p.text_content("#outtext").endswith("! 437\n"))
        p.click("#caso-mas")                                 # otro número escondido
        p.fill("#entrada", "501")
        self.espera(p, "#pestanas", "1 ✓2 ✓")
        self.escribe(p, "# Adivina\n" + adivina.replace("m + 1", "m + 2"))
        self.espera(p, "#v-juez", "No era ese número")
        self.espera(p, "#estado", "casos")
        p.evaluate("Visor.ir(Visor.pasos().length - 1)")
        self.assertIn("✖ Al juez no le vale: no era ese número", p.text_content("#outtext"))
        suyo = juez()
        p.evaluate("() => { const c = document.querySelector('#juez .CodeMirror').CodeMirror; c.replaceRange('print(', {line: 1, ch: 0}); }")      # como si se escribiera
        self.espera(p, "#estado", "El juez no se puede ejecutar. Línea ")
        roto = juez()
        self.assertNotEqual(roto, suyo)
        p.reload()
        self.espera(p, "#estado", "El juez no se puede ejecutar")      # también se guarda
        self.assertEqual(juez(), roto)
        p.click("#juez-quita")
        self.assertTrue(p.is_visible("#esperada"))

        p.click("#b-ejemplos")
        p.fill("#busca", "colored chairs")
        p.click("#lista [data-a]")
        self.espera(p, "#v-juez", "Lo da por bueno")
        self.assertIn("más de 20 preguntas", juez())
        p.click("#e-cambia")                                 # «Resolverlo yo»: el juez sigue
        self.assertIn("más de 20 preguntas", juez())
        self.assertFalse(p.is_visible("#e-calcula"))
        p.click("#l-python")
        self.escribe(p, "n = int(input())\na = ''\nfor i in range(1, n + 1):\n    print('?', i)\n    c = input()\n    if c == a:\n        print('!', i - 1)\n        break\n    a = c\nelse:\n    print('!', n)\n")
        self.espera(p, "#v-juez", "Lo da por bueno")
        p.click("#e-prueba")                                 # con las del ejemplo le da, y con más no
        self.espera(p, "#estado", "Con este caso no sale")
        self.assertEqual(p.text_content("#v-juez"), "Más de 20 preguntas")
        p.click("#caso-busca")
        self.espera(p, "#b-muestra", "\n")
        self.assertIn("es el juez quien dice si está bien", p.text_content("#b-solucion"))
        p.click("#d-busca .dcab button")
        p.click("#b-ejemplos")
        p.fill("#busca", "missing number")
        p.click("#lista [data-a]")
        self.espera(p, "#veredicto", "Coincide")
        self.assertFalse(p.is_visible("#caja-juez"))

        recibidor.BUZON.mete({"titulo": "Adivina", "juez": "Codeforces", "url": "https://codeforces.com/problemset/problem/1/Z", "casos": [{"entrada": "5\n", "esperada": ""}], "interactivo": True})
        self.espera(p, "#llega-titulo", "Adivina")
        p.click("#llega-nuevo")
        self.assertTrue(p.is_visible("#caja-juez"))
        self.assertIn("escondido = ", juez())
        p.set_viewport_size({"width": 390, "height": 800})
        self.cabe(p)
        self.assertEqual(self.errores, [])

    def test_varias_respuestas(self):
        """Si valen varias, no hace falta que salga la del ejemplo; y si la suya no vale, se dice por qué."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18940)))
        p.click("#l-python")
        p.click("#b-ejemplos")
        p.fill("#busca", "BFS con diccionarios")
        p.click("#lista [data-a]")
        self.espera(p, "#veredicto", "Coincide")
        p.click("#e-cambia")
        self.codigo(p, "")
        self.escribe(p, "print(4)\nprint(1, 3, 5, 6)\n")
        self.espera(p, "#veredicto", "Vale: hay más de una respuesta")
        self.espera(p, "#pestanas", "1 ✓")
        self.escribe(p, "print(4)\nprint(1, 2, 5, 6)\n")
        self.espera(p, "#veredicto", "No se puede ir de 2 a 5")
        p.fill("#esperada", "4\n1 3 4 6\n")                  # con otra de las buenas, lo mismo
        self.espera(p, "#veredicto", "No se puede ir de 2 a 5")
        p.click("#e-prueba")
        self.espera(p, "#estado", "Con este caso no sale")
        self.assertEqual(self.errores, [])

    def test_ir_por_la_ruta(self):
        """En cada tema, primero lo que hay que saber y los ejercicios de docs/ruta.md, en orden. «Siguiente» pasa de uno a otro."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18900)))
        p.click("#b-ejemplos")
        p.click("#temas [data-t=numeros]")
        titulos = p.locator("#lista [data-a] b").all_text_contents()
        self.assertEqual(titulos[:2], ["Máximo común divisor: Euclides", "Descomponer en factores primos"])
        self.assertIn("El algoritmo de Euclides.", p.text_content("#lista [data-a]"))
        self.assertIn("Divisores, primos y restos", p.text_content("#lista .saber"))
        p.click("#lista [data-a]")
        self.espera(p, "#e-titulo", titulos[0])
        self.assertIn("mcd(a, b) = mcd(b, a % b)", p.text_content("#e-idea"))
        self.assertTrue(p.is_visible("#e-idea"))
        p.click("#e-sigue")
        self.espera(p, "#e-titulo", titulos[1])
        p.click("#e-cambia")                                 # si los va resolviendo, el siguiente también lo empieza en blanco y con la pista tapada
        p.click("#e-sigue")
        self.espera(p, "#e-titulo", titulos[2])
        self.assertEqual((p.text_content("#e-cambia"), p.is_visible("#e-idea"), p.input_value("#esperada") != ""), ("Solución", False, True))
        self.escribe(p, "int main() { int x = 3; x = x * 2; }")
        p.wait_for_selector("#scbadges .badge")
        with p.expect_download() as d:
            p.click("#b-baja")
        self.assertEqual(d.value.suggested_filename, "la-criba-de-eratostenes.html")
        q = self.nav.new_page()
        self.addCleanup(q.close)
        with tempfile.TemporaryDirectory() as dir_:
            d.value.save_as(Path(dir_) / "x.html")
            q.goto((Path(dir_) / "x.html").as_uri())
        self.espera(q, "#counter", "/")
        self.assertEqual(q.title(), titulos[2])
        self.assertEqual(self.errores, [])

    def test_preguntame(self):
        """La animación se para, se contesta, y al final dice cuántas se han acertado. Moverse a mano quita la pregunta."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18920)))
        p.click("#l-python")
        self.escribe(p, "a = [4, 9, 2, 7]\nmejor = 0\nfor x in a:\n    if x > mejor:\n        mejor = x + 1\nprint(mejor)\n")
        self.espera(p, "#outtext", "10")
        p.select_option("#speed", "4")
        p.click("#bpregunta")
        p.wait_for_selector("#badge.duda")
        self.assertIn("¿Cuánto va a valer mejor?mejor = x + 1", p.text_content("#badge"))
        self.assertFalse(p.is_visible("#bvalores"))          # arriba, solo la pregunta
        self.assertTrue(p.evaluate("document.querySelector('.linea-paso pre.CodeMirror-line').textContent").strip().startswith("mejor = x + 1"))
        p.keyboard.type("5")
        p.keyboard.press("Enter")
        self.assertIn("✓ 5", p.text_content("#badge.bien"))
        self.assertIn("mejor = 4 + 1", p.text_content("#badge .lupa"))
        p.keyboard.press("Enter")                            # «Seguir»
        p.wait_for_selector("#badge.duda >> text=¿Se cumple?")                                     # la primera vez que corrió el if solo se enseñó
        p.press("body", "ArrowLeft")                         # se va a otro paso: ya no hay pregunta
        self.assertEqual(p.locator("#badge.duda").count(), 0)
        p.press("body", "ArrowRight")
        p.press("body", "ArrowRight")
        p.press("body", "s")
        self.assertIn("✓ Sí se cumple", p.text_content("#badge.bien"))
        p.press("body", "ArrowRight")
        p.press("body", "ArrowRight")
        p.click("#badge.duda >> text=Sí")
        self.assertIn("✗ No se cumple", p.text_content("#badge.fallo"))
        p.press("body", "ArrowRight")
        p.click("#badge.duda >> text=No lo sé")
        self.assertIn("No se cumple", p.text_content("#badge.dicho"))
        p.keyboard.press("Enter")
        self.espera(p, "#badge", "Has acertado 2 de 4")
        p.click("#bpregunta")                                # se apaga, y todo vuelve a su sitio
        self.assertEqual((p.get_attribute("#bpregunta", "aria-pressed"), p.is_visible("#bvalores"), p.text_content("#badge")), ("false", True, "Fin del programa"))

        self.escribe(p, "print('hola')\n")
        self.espera(p, "#outtext", "hola")
        p.click("#bpregunta")
        self.assertIn("no hay cuentas ni decisiones", p.text_content("#badge"))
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

    def test_listas_largas(self):
        """Dos listas de cien casillas no caben: se quedan en unas filas, y la casilla por la que va el programa está siempre a la vista."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18870)))
        p.click("#l-python")
        self.escribe(p, "n = 100\na = [i * i % 7 for i in range(n)]\nb = [0] * n\nfor i in range(n):\n    b[i] = a[i] + 1\nprint(b[99])\n")
        p.wait_for_selector("[data-panel='b'] svg")
        self.assertLessEqual(p.evaluate("document.querySelector('#right').scrollHeight - document.querySelector('#right').clientHeight"), 4)
        se_ve = """() => [...document.querySelectorAll('#right .vrueda')].map(r => { const c = r.querySelector('rect[stroke="#ff8c00"]'), a = r.getBoundingClientRect(), b = c && c.getBoundingClientRect(); return b && b.top >= a.top && b.bottom <= a.bottom; })"""
        for i in (0, 50, 99, 3):
            p.evaluate("i => { const P = Visor.pasos(); Visor.ir(P.findIndex(q => q.vars.i === i && q.linea === 5)); }", i)
            self.assertEqual(p.evaluate(se_ve), [True, True], i)
        self.assertEqual(self.errores, [])

    @unittest.skipIf(falta(), falta() or "")
    def test_grafos_con_peso(self):
        """Se guarden como se guarden las aristas, se ve el mismo grafo: con el peso delante o detrás, en filas que son mapas, y aunque del último vértice no salga nada."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18880)))
        dibujado = "() => [...document.querySelectorAll(\"[data-panel='g'] svg text\")].map(t => t.textContent)"
        cpp = "#include <bits/stdc++.h>\nusing namespace std;\nTIPO g[100005];\nint d[100005];\nint main() {\n    memset(d, 63, sizeof d);\n    for (auto [a, b, c] : vector<array<int, 3>>{{1, 2, 70}, {1, 3, 20}, {3, 2, 30}, {2, 4, 90}}) METE;\n    queue<int> q;\n    q.push(1);\n    d[1] = 0;\n" \
              "    while (q.size()) {\n        int u = q.front(); q.pop();\n        for (auto [X, Y] : g[u])\n            if (d[u] + c < d[v]) { d[v] = d[u] + c; q.push(v); }\n    }\n    cout << d[4];\n}\n"
        py = "from collections import deque\ng = [[] for _ in range(5)]\nfor a, b, c in [(1, 2, 70), (1, 3, 20), (3, 2, 30), (2, 4, 90)]:\n    g[a].append([c, b])\nd = [10 ** 9] * 5\nd[1] = 0\nq = deque([1])\nwhile q:\n    u = q.popleft()\n    for e in g[u]:\n        if d[u] + e[0] < d[e[1]]:\n" \
             "            d[e[1]] = d[u] + e[0]\n            q.append(e[1])\nprint(d[4])\n"
        for i, (len_, codigo, vecino) in enumerate((("cpp", cpp.replace("TIPO", "vector<pair<int, int>>").replace("METE", "g[a].push_back({c, b})").replace("X, Y", "c, v"), "v"), ("cpp", cpp.replace("TIPO", "map<int, int>").replace("METE", "g[a][b] = c").replace("X, Y", "v, c"), "v"), ("python", py, ""))):
            with self.subTest(codigo=codigo):
                p.click("#l-" + len_)
                self.escribe(p, codigo.replace("90", str(90 + i)))          # el último peso dice de qué programa es lo que se ve
                p.wait_for_function("d => { const P = Visor.pasos(), v = P.length ? P[P.length - 1].vars : {}; return v.d && v.d[4] === d; }", arg=140 + i)
                p.evaluate("d => Visor.ir(Visor.pasos().findIndex(q => q.vars.d && q.vars.d[4] === d))", 140 + i)      # la última arista
                self.assertEqual(p.input_value("[data-panel='g'] .vcomo"), "grafo")
                self.assertEqual(sorted(p.evaluate(dibujado)), sorted(["1", "2", "3", "4", "70", "20", "30", str(90 + i), "u", *vecino]))
        self.assertEqual(self.errores, [])

    def test_uno_al_lado_del_otro(self):
        """El laberinto y lo visitado, o el grafo y su recursión, van en la misma fila si caben: así se ven a la vez. Y nadie cambia de sitio a mitad."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18890)))
        p.click("#l-python")
        sitios = "ns => Visor.pasos().map((_, i) => { Visor.ir(i); return ns.map(n => { const e = document.querySelector(`[data-panel='${n}']`), r = e && e.getBoundingClientRect(); return r && [r.left, r.width, r.top].map(Math.round); }); })"
        laberinto = ("from collections import deque\ng = [MAPA]\nn, m = len(g), len(g[0])\nvisto = [[False] * m for _ in range(n)]\nvisto[0][0] = True\nq = deque([(0, 0)])\nwhile q:\n    i, j = q.popleft()\n"
                     "    for a, b in (i + 1, j), (i, j + 1):\n        if a < n and b < m and g[a][b] == '.' and not visto[a][b]:\n            visto[a][b] = True\n            q.append((a, b))\nprint(sum(map(sum, visto)))\n")
        dfs = "g = [[1, 2], [0, 3], [0], [1]]\nvis = [False] * 4\ndef dfs(u):\n    vis[u] = True\n    for v in g[u]:\n        if not vis[v]:\n            dfs(v)\ndfs(0)\nprint(sum(vis))\n"
        for codigo, dos, sale, juntos in ((laberinto.replace("MAPA", "'....', '.##.', '....'"), ["g", "visto"], "10", True), (dfs, ["g", "__llamadas"], "4", True),
                                          (laberinto.replace("MAPA", "'" + "." * 30 + "', '" + "#" * 30 + "'"), ["g", "visto"], "30", False)):
            with self.subTest(codigo=codigo):
                self.escribe(p, codigo)
                self.espera(p, "#outtext", sale)
                p.wait_for_selector(f"[data-panel='{dos[1]}']")
                ve = [[x for x in r] for r in p.evaluate(sitios, dos)]
                for k in (0, 1):
                    self.assertEqual(len({tuple(r[k]) for r in ve if r[k]}), 1, "ha cambiado de sitio")
                (x, w, y), (x2, _, y2) = ve[-1]
                self.assertEqual((y == y2, x2 >= x + w), (juntos, juntos))
                if juntos:
                    self.assertLessEqual(p.evaluate("document.querySelector('#right').scrollHeight - document.querySelector('#right').clientHeight"), 4)
        p.set_viewport_size({"width": 390, "height": 800})      # en un móvil no caben los títulos de los dos
        self.escribe(p, "g = [[0, 1], [1, 0]]\nd = [[5, 5], [5, 5]]\nfor i in range(2):\n    for j in range(2):\n        d[i][j] = g[i][j] + 1\nprint(d)\n")
        self.espera(p, "#outtext", "[[1, 2], [2, 1]]")
        p.wait_for_selector("[data-panel='d']")
        g, d = p.evaluate(sitios, ["g", "d"])[-1]
        self.assertNotEqual(g[2], d[2])
        self.assertLessEqual(p.evaluate("document.documentElement.scrollWidth - innerWidth"), 0)
        self.assertEqual(self.errores, [])

    def test_se_ha_vuelto_a_abrir(self):
        """Si se cierra el visualizador y se abre otra vez, la página que se había quedado abierta se vuelve a cargar sola, con lo que había escrito."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18897)))
        p.click("#l-python")
        self.escribe(p, "print(40 + 1)\n")
        self.espera(p, "#outtext", "41")
        self.assertFalse(p.is_visible("#nueva"))
        with mock.patch.object(app.Manejador, "llave", "la de ahora"), mock.patch.object(app, "SELLO", "de antes de git pull"):
            self.escribe(p, "print(40 + 2)\n")
            self.espera(p, "#outtext", "42")
            self.assertEqual(p.get_attribute("meta[name=llave]", "content"), "la de ahora")
            self.assertTrue(p.is_visible("#nueva"))                # y si lo que está en marcha es la versión de antes, lo dice
        self.assertEqual([e for e in self.errores if "403" not in e], [])

    def test_plegar_los_casos(self):
        """Sin la entrada y la salida esperada cabe más código. Se recuerda, y vuelven a salir cuando hacen falta."""
        self.addCleanup(lambda: [o.para() for o in app.OBREROS.values()])
        p = self.pagina(self.sirve(app.servidor(18895)))
        alto = "document.querySelector('.CodeMirror').offsetHeight"
        antes = p.evaluate(alto)
        p.click("#caso-pliega")
        self.assertFalse(p.is_visible("#entrada"))
        self.assertGreater(p.evaluate(alto), antes + 60)
        p.reload()
        p.wait_for_selector(".CodeMirror")
        self.assertFalse(p.is_visible("#entrada"))
        self.assertEqual(p.get_attribute("#caso-pliega", "aria-expanded"), "false")
        p.click("#caso-mas")                                   # hay que escribirlo
        self.assertTrue(p.is_visible("#entrada"))
        self.assertEqual(p.evaluate("document.activeElement.id"), "entrada")
        p.click("#caso-pliega")
        p.click("#caso-pliega")
        self.assertTrue(p.is_visible("#esperada"))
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
        todas = galeria.contribuir.todas()
        unos = {t: list(dict.fromkeys(f.grupo for f in todas if f.tema == t))[:3] for t in galeria.contribuir.TEMAS}      # de cada tema, tres: con todos tarda tres minutos
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(galeria.contribuir, "todas", lambda: [f for f in todas if f.grupo in unos[f.tema]]):
                n = galeria.construye(Path(d) / "sitio")
            self.assertEqual(n, 3 * len(unos))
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
                    lee = lambda: p.text_content("#left")      # noqa: B023,E731
                    antes, suyo = lee(), p.locator("#d-lenguajes [aria-current]").text_content()      # y la otra solución, a un botón
                    p.click("#d-lenguajes a:not([aria-current])")
                    p.wait_for_function("s => document.querySelector('#d-lenguajes [aria-current]').textContent !== s", arg=suyo)
                    p.wait_for_selector("#right .vwrap, #right .nodata")
                    self.assertNotEqual(lee(), antes)
                    p.click(".dbar a")
                    p.wait_for_selector("#indice:not([hidden])")
                    self.assertEqual(self.errores, [])


if __name__ == "__main__":
    unittest.main()
