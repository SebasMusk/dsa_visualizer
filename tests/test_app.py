"""El servidor local: que funcione, y que solo lo pueda usar su propia página."""
import contextlib
import http.client
import io
import json
import os
import signal
import socket
import subprocess
import re
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import quote

import app
import archivo
import arranque
import recibidor
from cpp import falta


class Terminal(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "en Windows, Ctrl+C no se puede mandar a un solo programa")
    def test_ctrl_c(self):
        """Ctrl+C llega a la vez a app.py y a los obreros: se para, y en la terminal no sale ningún error."""
        p = subprocess.Popen([sys.executable, app.__file__, "--sin-navegador", "--puerto", "18732"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", start_new_session=True,
                             preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))      # si las pruebas se lanzan con &, viene ignorada
        try:
            primera = p.stdout.readline()
            time.sleep(1)                                    # que los obreros ya estén en marcha
            os.killpg(p.pid, signal.SIGINT)
            resto = p.communicate(timeout=20)[0]
        finally:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(p.pid, signal.SIGKILL)
            p.communicate()
        self.assertIn("Visualizador en http://127.0.0.1:", primera)
        self.assertEqual((resto.strip(), p.returncode), ("", 0))

    def abre(self, puerto, antes="", **mas):
        """app.py en una terminal. `antes`: lo que se cambia para que parezca otra versión. `archivo`: el que se le dice."""
        p = subprocess.Popen([sys.executable, "-X", "utf8", "-c", f"import sys, app\n{antes}\nsys.argv = {['app.py', '--sin-navegador', '--puerto', str(puerto), *mas.values()]}\napp.main()"], cwd=Path(app.__file__).parent,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        self.addCleanup(p.communicate)
        self.addCleanup(p.kill)
        return p

    def test_abrirlo_dos_veces(self):
        """Si ya está abierto en otra terminal, se va a ese: en otro puerto, el navegador no enseñaría los programas guardados. Si ha llegado una versión nueva, se queda la nueva."""
        uno = self.abre(18733)
        self.assertIn("Visualizador en http://127.0.0.1:18733 ", uno.stdout.readline())
        otra_vez = self.abre(18733)
        self.assertIn("ya estaba abierto, en otra terminal: http://127.0.0.1:18733", otra_vez.communicate(timeout=30)[0])
        self.assertEqual((otra_vez.returncode, uno.poll()), (0, None))
        nueva = self.abre(18733, "app.SELLO = 'otra versión'")
        self.assertIn("aquel se cierra", nueva.stdout.readline())
        self.assertIn("Visualizador en http://127.0.0.1:18733 ", nueva.stdout.readline())
        self.assertIn("este se cierra", uno.communicate(timeout=30)[0])
        self.assertEqual((uno.returncode, nueva.poll()), (0, None))

    def test_con_un_archivo(self):
        """python3 app.py mia.cpp. Si ya estaba abierto, se le dice a ese cuál es."""
        with tempfile.TemporaryDirectory() as d:
            uno, otro = Path(d) / "la mía ñ.py", Path(d) / "otra.cpp"
            uno.write_text("print(1)\n", encoding="utf-8")
            otro.write_text("int main() {}\n", encoding="utf-8")
            p = self.abre(18737, archivo=str(uno))
            self.assertIn("la mía ñ.py se vuelve a dibujar cada vez que lo guardas", p.stdout.readline())
            self.assertIn("Visualizador en http://127.0.0.1:18737/#archivo ", p.stdout.readline())
            self.assertIn("ya estaba abierto, en otra terminal: http://127.0.0.1:18737/#archivo", self.abre(18737, archivo=str(otro)).communicate(timeout=30)[0])
            llave = re.search(r'name="llave" content="([^"]+)"', arranque._pide(18737, "GET", "/"))[1]
            self.assertEqual(json.loads(arranque._pide(18737, "GET", "/api/archivo?desde=", **{"X-Llave": llave}))["codigo"], "int main() {}\n")
            self.assertIn("No encuentro no_esta.cpp", self.abre(18737, archivo="no_esta.cpp").communicate(timeout=30)[0])

    def test_el_puerto_es_de_otro(self):
        """Si en ese puerto hay otra cosa, aunque no conteste, se va al siguiente y se dice."""
        with socket.create_server(("127.0.0.1", 18735)):
            p = self.abre(18735)
            self.assertIn("El puerto 18735 lo está usando otro programa", p.stdout.readline())
            self.assertIn("Visualizador en http://127.0.0.1:18736 ", p.stdout.readline())


class Servidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = app.servidor(18765)
        threading.Thread(target=cls.s.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.s.shutdown()
        cls.s.server_close()
        for o in app.OBREROS.values():
            o.para()

    def pide(self, metodo, ruta, datos=None, llave=True, **cab):
        c = http.client.HTTPConnection("127.0.0.1", self.s.server_port, timeout=60)
        h = {"X-Llave": app.Manejador.llave} if llave else {}
        c.request(metodo, ruta, json.dumps(datos) if datos is not None else None, {**h, **cab})
        r = c.getresponse()
        cuerpo = r.read()
        c.close()
        return r.status, cuerpo

    def traza(self, codigo, **k):
        return json.loads(self.pide("POST", "/api/trazar", {"lenguaje": "python", "codigo": codigo, **k})[1])

    def test_solo_su_pagina(self):
        """Otra web abierta en el navegador no puede mandar código a este servidor."""
        d = {"lenguaje": "python", "codigo": "x = 1"}
        self.assertEqual(self.pide("POST", "/api/trazar", d, llave=False)[0], 403)
        self.assertEqual(self.pide("POST", "/api/trazar", d, Origin="https://otra.web")[0], 403)
        self.assertEqual(self.pide("POST", "/api/trazar", d, Host="otra.web")[0], 403)
        self.assertEqual(self.pide("GET", "/", Host="otra.web")[0], 403)             # DNS rebinding: no se le da la llave
        self.assertEqual(self.pide("GET", "/api/corpus", llave=False)[0], 403)
        self.assertEqual(self.pide("POST", "/api/cierra", {}, llave=False)[0], 403)
        self.assertEqual(self.pide("POST", "/api/trazar", d)[0], 200)

    def test_archivos(self):
        self.assertEqual(self.pide("GET", "/web/visor.js")[0], 200)
        for ruta in ("/web/../app.py", "/web/%2e%2e/app.py", "/web//etc/passwd", "/web/", "/app.py"):
            self.assertEqual(self.pide("GET", ruta)[0], 404, ruta)

    def test_traza(self):
        self.assertEqual(self.traza("print(2 + 2)")["traza"]["salida"], "4\n")
        self.assertEqual(self.traza("x = = 1")["no_compila"]["linea"], 1)
        self.assertIn("fallo", json.loads(self.pide("POST", "/api/trazar", {"lenguaje": "cobol"})[1]))
        self.assertEqual(self.pide("POST", "/api/trazar", [1])[0], 400)

    def test_casos(self):
        """Además de dibujar una entrada, dice qué escribe con las otras y si falla."""
        d = {"lenguaje": "python", "codigo": "n = int(input())\nprint(12 // n)\n", "entrada": "3\n", "casos": ["4\n", "0\n"]}
        r = json.loads(self.pide("POST", "/api/trazar", d)[1])
        self.assertEqual((r["traza"]["salida"], [c["salida"] for c in r["casos"]]), ("4\n", ["3\n", ""]))
        self.assertEqual((r["casos"][0]["error"], r["casos"][1]["error"]["linea"]), (None, 2))

    def test_probar(self):
        """«Comprobar»: la solución, con todos los casos de ese ejercicio. Si alguno va mal, dice el primero, que es de los más pequeños."""
        def prueba(codigo, lenguaje="python", archivo="cses-1083-ejemplo.py"):
            return json.loads(self.pide("POST", "/api/probar", {"lenguaje": lenguaje, "codigo": codigo, "archivo": archivo})[1])
        bien = "n = int(input())\nprint(n * (n + 1) // 2 - sum(map(int, input().split())))\n"
        r = prueba(bien)
        self.assertEqual((r["falla"], r["probados"] >= 20), (None, True))
        r = prueba(bien.replace("n * (n + 1) // 2", "n * n"))["falla"]
        self.assertEqual((r["entrada"].split()[0], r["error"], r["salida"] != r["esperada"]), ("2", None, True))
        self.assertEqual(prueba("n = int(input())\nprint([][n])\n")["falla"]["error"]["linea"], 2)
        self.assertEqual(prueba("x = = 1")["no_compila"]["linea"], 1)
        self.assertIn("fallo", prueba(bien, archivo="no-existe.py"))
        self.assertEqual(prueba("while True:\n    pass\n")["falla"]["error"]["tipo"], "TimeoutError")
        self.assertEqual(prueba(bien)["falla"], None)         # y sigue en marcha
        if not falta():
            c = "#include <iostream>\nint main() { long long n, x, s = 0; std::cin >> n; for (int i = 1; i < n; i++) std::cin >> x, s += x; std::cout << n * (n + 1) / 2 - s; }\n"
            self.assertEqual(prueba(c, "cpp")["falla"], None)
            self.assertEqual(prueba(c.replace("i < n", "i <= n"), "cpp")["falla"]["entrada"].split()[0], "2")
            self.assertEqual(prueba(c.replace("x, s", "x s"), "cpp")["no_compila"]["linea"], 2)

    def test_buscar(self):
        """«Buscar un fallo»: el programa con entradas al azar. Se queda con la más corta que sale mal, y si no hay con qué comparar, con la que se rompe."""
        def busca(codigo, otro=None, genera=None, **k):
            return json.loads(self.pide("POST", "/api/buscar", {"lenguaje": "python", "codigo": codigo, "genera": genera or hace, "otro": otro, "semilla": "1", **k})[1])
        lee = "n = int(input())\na = list(map(int, input().split()))\n"
        hace = json.loads(self.pide("POST", "/api/deducir", {"entrada": "5\n-1 3 -2 5 2\n", "codigo": lee})[1])["genera"]
        self.assertIn("randint(-10, 10)", hace)
        self.assertEqual(len(json.loads(self.pide("POST", "/api/generar", {"genera": hace, "semilla": "a"})[1])["entradas"]), 5)
        bueno, malo = {"lenguaje": "python", "codigo": lee + "print(max(a))\n"}, lee + "m = 0\nfor x in a:\n    m = max(m, x)\nprint(m)\n"
        r = busca(malo, bueno)["falla"]
        self.assertEqual((r["entrada"].split()[0], r["salida"], r["error"]), ("1", "0\n", None))      # una lista con un solo número, negativo
        self.assertEqual(r["esperada"], r["entrada"].split()[1] + "\n")
        r = busca(bueno["codigo"], bueno)
        self.assertEqual((r["falla"], r["probadas"] > 100), (None, True))
        self.assertEqual(busca(malo)["falla"], None)                     # sin nada con qué comparar, no se ha roto
        r = busca(lee + "print(a[3])\n")["falla"]
        self.assertEqual((r["entrada"].split()[0], r["esperada"], r["error"]["linea"]), ("1", None, 3))
        # La solución de un ejercicio, sin decir cuál es.
        suma = "a = input().split()\nprint(sum(int(x) for x in a[1:]))\n"
        r = busca(suma, {"archivo": "cses-1083-ejemplo.py"}, "n = 3\nprint(n)\nprint(1, 3)\n", ejercicio={"titulo": "", "problema": "https://cses.fi/problemset/task/1083"})
        self.assertEqual((r["falla"]["esperada"], r["falla"]["entrada"]), ("2\n", "3\n1 3\n"))
        # Si lo que está mal es lo demás, se dice qué.
        for genera, dice in (("print(1", "falta cerrar"), ("n = 1\nprnt(n)", "Línea 2: "), ("n = 1", "No escribe nada"), ("while True: pass", "Línea 1: Tiempo")):
            r = busca(malo, bueno, genera)
            self.assertEqual(r["de"], "genera")
            self.assertIn(dice, r["mal"])
            self.assertIn(dice, json.loads(self.pide("POST", "/api/generar", {"genera": genera})[1])["mal"])
        r = busca(malo, {"lenguaje": "python", "codigo": "print(int(input('')) // 0)"})
        self.assertEqual((r["de"], r["mal"]), ("otro", "Línea 1: división entre cero"))
        medio = {"lenguaje": "python", "codigo": lee + "print(max(a) // (n > 1))\n"}
        self.assertEqual(busca(malo, medio)["falla"]["entrada"].split()[0], "2")      # las entradas con las que se rompe el que está bien no cuentan
        self.assertEqual(busca("x = = 1", bueno)["no_compila"]["linea"], 1)
        self.assertIn("fallo", busca(malo, {"lenguaje": "cobol", "codigo": ""}))
        if not falta():
            c = "#include <bits/stdc++.h>\nusing namespace std;\nint main() { int n, m = %s; cin >> n; for (int x; n--;) cin >> x, m = max(m, x); cout << m; }\n"
            self.assertEqual(busca(c % "0", {"lenguaje": "cpp", "codigo": c % "-99"}, lenguaje="cpp")["falla"]["entrada"].split()[0], "1")

    def test_cual(self):
        """De qué ejercicio es un programa suelto: por el enlace o por sus casos."""
        cual = lambda **d: json.loads(self.pide("POST", "/api/cual", d)[1])      # noqa: E731
        r = cual(codigo="int main() {}", casos=[["5\n2 3 1 5\n", "4\n"]])
        self.assertEqual((r["fichas"][0], r["por"]), ("cses-1083-ejemplo.py", "salida"))
        r = cual(codigo="// https://cses.fi/problemset/task/1192\n", casos=[["5\n2 3 1 5\n", "4\n"]])
        self.assertEqual((sorted(r["fichas"]), r["por"]), (["cses-1192-ejemplo.cpp", "cses-1192-ejemplo.py"], "enlace"))
        for casos in ([], None, "x", [["1"]], [["", ""]]):
            self.assertEqual(cual(codigo="", casos=casos)["fichas"], [])

    def test_un_fallo_de_aqui(self):
        """Si se rompe algo del visualizador, se dice: la página no se queda esperando. Y si el navegador corta, la terminal no se llena de avisos."""
        def rota(_):
            raise RuntimeError("¡ay!")
        with mock.patch.dict(app.POST, {"/api/ficha": rota}), contextlib.redirect_stderr(io.StringIO()) as sale:
            r = json.loads(self.pide("POST", "/api/ficha", {})[1])
        self.assertIn("RuntimeError", r["fallo"])
        self.assertIn("¡ay!", sale.getvalue())
        with contextlib.redirect_stderr(io.StringIO()) as sale:
            for error in (ConnectionResetError, BrokenPipeError):
                try:
                    raise error
                except error:
                    self.s.handle_error(None, ("127.0.0.1", 1))
        self.assertEqual(sale.getvalue(), "")

    def test_en_que_linea(self):
        """«¿En qué línea está?»: con los casos de uno, y si es un ejercicio, con los suyos también."""
        def linea(codigo, casos, **k):
            r = {"probados": 0, "hay": 1, "acaba": False}
            while r.get("hay") and not r["acaba"]:               # por tandas, como la página
                r = json.loads(self.pide("POST", "/api/linea", {"lenguaje": "python", "codigo": codigo, "casos": casos, "desde": r["probados"], **k})[1])
            return r
        lee = "n = int(input())\na = list(map(int, input().split()))\n"
        r = linea(lee + "print(n * (n - 1) // 2 - sum(a))\n", [["5\n2 3 1 5\n", "4"]], archivo="cses-1083-ejemplo.py")
        self.assertEqual((r["sirven"][0]["linea"], r["sirven"][0]["luego"], r["acaba"]), (3, "print(n * (n + 1) // 2 - sum(a))", True))
        self.assertGreater(r["casos"], 9)
        self.assertEqual(linea(lee + "print(n * (n + 1) // 2 - sum(a))\n", [["5\n2 3 1 5\n", "4"]], solo=True), {"bien": True})
        self.assertIn("fallo", linea("print(1)\n", [["5\n", ""]]))
        self.assertIn("no_compila", linea("print(1\n", [["5\n", "3"]]))
        # Uno pegado, con el ejemplo del enunciado: se sabe de qué ejercicio es, y tienen que pasar también sus casos
        salas = "n, m = map(int, input().split())\ng = [input() for _ in range(n)]\nvis = [[False] * m for _ in range(n)]\nc = 0\nfor i in range(n):\n    for j in range(m):\n        if vis[i][j]:\n            continue\n        c += 1\n" \
                "        pila = [(i, j)]\n        while pila:\n            x, y = pila.pop()\n            if 0 <= x < n and 0 <= y < m and not vis[x][y] and g[x][y] == '.':\n                vis[x][y] = True\n                pila += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]\nprint(c)\n"
        caso = [["5 8\n########\n#..#...#\n####.#.#\n#..#...#\n########\n", "3\n"]]
        parecen = linea(salas, caso)["parecen"]
        self.assertIn("Contar habitaciones", [x["titulo"] for x in parecen])
        r = linea(salas, caso, archivo=next(x["archivo"] for x in parecen if x["titulo"] == "Contar habitaciones"))
        self.assertIn((6, "vuelta"), [(x["linea"], x.get("donde")) for x in r["sirven"]])
        self.assertGreater(r["casos"], 9)
        r = linea(salas, caso, solo=True)
        self.assertEqual(r["casos"], 1)
        self.assertIn("fallo", linea("print(1)\n", "nada"))

    def test_medir(self):
        """«¿Cuánto tarda?»: el programa con una entrada de tamaño n, hecha como la del ejemplo."""
        def mide(codigo, n, lenguaje="python", entrada="5\n4 1 7 7 2\n", **k):
            return json.loads(self.pide("POST", "/api/medir", {"lenguaje": lenguaje, "codigo": codigo, "entrada": entrada, "n": n, **k})[1])
        lee = "n = int(input())\na = list(map(int, input().split()))\n"
        poco, mucho = (mide(lee + "print(sum(a.count(x) for x in a))\n", n) for n in (1000, 6000))      # 36 veces más
        self.assertEqual((poco["error"], mucho["error"], poco["fija"]), (None, None, False))
        self.assertGreater(mucho["ms"], 8 * poco["ms"])
        self.assertEqual(mide(lee + "while a: pass\n", 100)["error"], {"tipo": "TimeoutError", "mensaje": "Tarda más de 2 segundos.", "linea": 0})
        r = mide(lee + "b = [0] * 50\nfor i in range(n): b[i] = a[i]\n", 64)
        self.assertEqual((r["ms"], r["error"]["linea"]), (None, 4))
        self.assertIsNone(mide(lee + "b = [0] * 50\nfor i in range(n): b[i] = a[i]\n", 50)["error"])
        r = mide(lee + "print(len(a), max(a))\n", 999, genera="from random import *\nn = randint(1, 8)\nprint(n)\nprint(*[7] * n)\n")      # con el programa de cada uno
        self.assertEqual((r["error"], r["fija"]), (None, False))
        self.assertTrue(mide("print(7)\n", 100, entrada="")["fija"])          # nada que agrandar: se mide con lo que hay
        self.assertTrue(mide("print(input())\n", 100, genera="print(7)\n")["fija"])
        self.assertIn("Línea 2: ", mide(lee, 100, genera="n = randint(1, 8)\nprnt(n)\n".replace("randint(1, 8)", "8 + 0 * len('randint(1, 8)')"))["mal"])
        pasa = lee + "for i in range(1, n):\n    if a[i] < a[i - 1]: break\nelse: 1 / 0\n"                    # solo se rompe si vienen ordenados
        self.assertIsNone(mide(pasa, 300)["error"])
        self.assertEqual(mide(pasa, 300, forma="ordenados")["error"]["linea"], 5)
        self.assertIsNone(mide(pasa, 300, forma="al revés")["error"])
        self.assertEqual(mide(pasa, 300, forma="en fila"), {"igual": True})
        self.assertEqual(mide("x = = 1", 8)["no_compila"]["linea"], 1)
        self.assertIn("fallo", mide("", 8, "cobol"))
        if not falta():
            c = "#include <bits/stdc++.h>\nusing namespace std;\nint a[1000];\nint main() {\n  int n;\n  cin >> n;\n  for (int i = 0; i < n; i++)\n    cin >> a[i];\n  cout << *max_element(a, a + n);\n}\n"
            self.assertLess(mide(c, 900, "cpp")["ms"], 200)
            r = mide(c, 200000, "cpp")["error"]                            # con las sondas se sabe dónde
            self.assertEqual((r["linea"], r["mensaje"]), (8, "Índice fuera de rango"))
            self.assertEqual(mide("#include <iostream>\nint main() { int n; std::cin >> n; for (volatile int i = 1; i;) i = 1; }\n", 8, "cpp")["error"]["tipo"], "timeout")
            self.assertEqual(mide("int main() { retrn 0; }\n", 8, "cpp")["no_compila"]["linea"], 1)
            clase = "class Solution {\npublic:\n    int mayor(vector<int>& nums) {\n        int m = nums[0];\n        for (int x : nums) m = max(m, x);\n        return m;\n    }\n};\n"
            r = mide(clase, 100000, "cpp", "nums = [3,1,4,1,5,9]\n")
            self.assertEqual((r["error"], r["fija"]), (None, False))

    def test_pagina(self):
        """La animación, en un archivo que se abre solo: sin pedir nada a nadie, con los dibujos elegidos y aunque el título lleve cualquier cosa."""
        d = {"lenguaje": "python", "codigo": "a = [3, 1]\na.sort()\nprint(a)\n", "entrada": "", "titulo": "Ordenar </title><script>", "vistas": {"a": "barras"}}
        html = json.loads(self.pide("POST", "/api/pagina", d)[1])["html"]
        self.assertIn("<title>Ordenar &lt;/title&gt;&lt;script&gt;</title>", html)
        self.assertIn('"vista":"barras"', html)
        self.assertNotRegex(html, r'(src|href)="')
        self.assertIn("fallo", json.loads(self.pide("POST", "/api/pagina", {**d, "codigo": "x = = 1"})[1]))

    def test_archivo(self):
        """El que se escribe en otro editor: llega en cuanto se guarda, entero y con los saltos de línea de siempre."""
        pide = lambda desde="": json.loads(self.pide("GET", "/api/archivo?desde=" + quote(desde, safe=""))[1])      # noqa: E731
        with tempfile.TemporaryDirectory() as d, mock.patch.object(archivo.ARCHIVO, "ruta", None):
            f = Path(d) / "mía.py"
            self.assertEqual(pide(), {"nada": True})             # se ha abierto sin decirle ninguno
            self.assertIn("fallo", json.loads(self.pide("POST", "/api/sigue", {"ruta": str(f)})[1]))
            f.write_bytes("\ufeffprint('ñ')\r\n".encode())
            self.assertEqual(json.loads(self.pide("POST", "/api/sigue", {"ruta": str(f)})[1]), {"bien": True})
            r = pide()
            self.assertEqual((r["codigo"], r["nombre"], r["lenguaje"], r["ruta"]), ("print('ñ')\n", "mía.py", "python", str(f)))
            threading.Timer(.3, lambda: f.write_text("print(2)\n", encoding="utf-8")).start()
            t0 = time.monotonic()
            otra = pide(r["marca"])
            self.assertEqual(otra["codigo"], "print(2)\n")
            self.assertLess(time.monotonic() - t0, 5)
            f.unlink()
            r = pide(otra["marca"])
            self.assertEqual((r["no_esta"], r["nombre"]), (True, "mía.py"))
            f.write_text("x" * (archivo.MAXIMO + 1), encoding="utf-8")
            self.assertIn("demasiado grande", pide(r["marca"])["fallo"])
            self.assertEqual(archivo.ARCHIVO.espera(archivo.ARCHIVO.marca(), .2), {"marca": archivo.ARCHIVO.marca()})
        self.assertEqual(self.pide("GET", "/api/archivo?desde=", llave=False)[0], 403)

    def test_problema(self):
        recibidor.BUZON.espera(0)                            # si otra prueba ha dejado una página esperando, que no se lo lleve ella
        recibidor.BUZON.mete({"titulo": "Suma", "casos": []})
        self.assertEqual(json.loads(self.pide("GET", "/api/problema")[1])["problema"]["titulo"], "Suma")

    def test_se_recupera(self):
        """Un programa que cuelga o tumba al obrero no deja el editor sin servicio."""
        r = self.traza("while True:\n    pass", vivo=True)
        self.assertEqual(r["traza"]["error"]["tipo"], "TimeoutError")
        self.traza("x = 10 ** 10 ** 8", vivo=True)
        self.traza("x = [0] * 10 ** 11", vivo=True)
        self.assertEqual(self.traza("print(1)")["traza"]["salida"], "1\n")

    def test_sin_memoria_para_empezar(self):
        """Si al proceso no le queda ni para poner en marcha el programa, puede que sea por lo de antes: lo hace otro."""
        obrero = app.Obrero("python")
        dice, para = [{"lleno": True}, {"salidas": [{"salida": "bien"}]}], []
        with mock.patch.multiple(obrero, arranca=lambda: None, lee=lambda _: dice.pop(0), para=lambda: para.append(1), p=mock.Mock()):
            self.assertEqual((obrero.pide({}, 1.0), para), ({"salidas": [{"salida": "bien"}]}, [1]))
            dice[:] = [{"lleno": True}] * 2
            self.assertIn("memoria", obrero.pide({}, 1.0)["fallo"])

    def test_ficha(self):
        d = {"lenguaje": "python", "codigo": "a = [3, 1]\na.sort()\nprint(a)\n", "entrada": "", "titulo": "Ordenar", "autor": "yo", "problema": "", "tema": "ordenar", "nivel": "1", "vistas": {"a": "barras"}}
        r = json.loads(self.pide("POST", "/api/ficha", d)[1])
        self.assertIn("a: barras", r["texto"])
        self.assertEqual(r["salida"], "[1, 3]\n")
        self.assertIn("tema: ordenar\nnivel: 1\n", r["texto"])
        for que in ("autor", "tema", "titulo"):
            self.assertIn("mal", json.loads(self.pide("POST", "/api/ficha", {**d, que: ""})[1]), que)
        # Si ya hay casos de ese problema, tienen que salir.
        d = {**d, "problema": "https://cses.fi/problemset/task/1083", "codigo": "n = int(input())\na = input()\nprint(4)\n", "entrada": "5\n2 3 1 5\n", "vistas": {}}
        r = json.loads(self.pide("POST", "/api/ficha", d)[1])
        self.assertRegex(r["mal"][0], "^con la entrada «.*» da «4», y se espera «")
        # Y si ya se sabe cómo se llama en su página, se pone solo.
        r = json.loads(self.pide("POST", "/api/ficha", {**d, "codigo": "n = int(input())\na = list(map(int, input().split()))\nprint(n * (n + 1) // 2 - sum(a))\n"})[1])
        self.assertIn("task/1083\noriginal: Missing Number\n", r["texto"])

    def test_corpus(self):
        """Los ejercicios llegan en el orden del temario."""
        r = json.loads(self.pide("GET", "/api/corpus")[1])
        temas = [t for t, _ in r["temas"]]
        orden = [(temas.index(f["tema"]), f["nivel"]) for f in r["fichas"]]
        self.assertEqual(orden, sorted(orden))


if __name__ == "__main__":
    unittest.main()
