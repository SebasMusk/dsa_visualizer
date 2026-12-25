"""El servidor local: que funcione, y que solo lo pueda usar su propia página."""
import http.client
import json
import threading
import unittest

import app
import recibidor
from cpp import falta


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

    def test_pagina(self):
        """La animación, en un archivo que se abre solo: sin pedir nada a nadie, con los dibujos elegidos y aunque el título lleve cualquier cosa."""
        d = {"lenguaje": "python", "codigo": "a = [3, 1]\na.sort()\nprint(a)\n", "entrada": "", "titulo": "Ordenar </title><script>", "vistas": {"a": "barras"}}
        html = json.loads(self.pide("POST", "/api/pagina", d)[1])["html"]
        self.assertIn("<title>Ordenar &lt;/title>&lt;script></title>", html)
        self.assertIn('"vista":"barras"', html)
        self.assertNotRegex(html, r'(src|href)="')
        self.assertIn("fallo", json.loads(self.pide("POST", "/api/pagina", {**d, "codigo": "x = = 1"})[1]))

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
