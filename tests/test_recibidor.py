"""Los problemas que llegan de la extensión Competitive Companion."""
import http.client
import json
import threading
import time
import unittest

import recibidor

BUENO = {"name": "A.  Watermelon", "group": "Codeforces - Round 4", "url": "https://codeforces.com/problemset/problem/4/A", "timeLimit": 1000,
         "tests": [{"input": "8\n", "output": "YES\n"}, {"input": "5\n", "output": "NO\n"}]}


class Recibidor(unittest.TestCase):
    def setUp(self):
        recibidor.BUZON.__init__()
        self.s = recibidor.abre([0])
        self.addCleanup(self.s.server_close)
        self.addCleanup(self.s.shutdown)

    def manda(self, cuerpo, **cabeceras):
        c = http.client.HTTPConnection("127.0.0.1", self.s.server_port, timeout=5)
        datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode()
        c.request("POST", "/", datos, {"Host": f"localhost:{self.s.server_port}", "Content-Type": "application/json", **cabeceras})
        r = c.getresponse()
        c.close()
        return r.status

    def test_llega(self):
        self.assertEqual(self.manda(BUENO, Origin="chrome-extension://abcdef"), 200)
        self.assertEqual(recibidor.BUZON.espera(0)["problema"], {"titulo": "A. Watermelon", "juez": "Codeforces - Round 4", "url": BUENO["url"],
                                                                 "casos": [{"entrada": "8\n", "esperada": "YES\n"}, {"entrada": "5\n", "esperada": "NO\n"}], "interactivo": False})
        self.assertIsNone(recibidor.BUZON.espera(0)["problema"], "cada problema se entrega una vez")

    def test_espera_a_que_llegue(self):
        """Se le da al último que se ha puesto a esperar: el anterior puede ser una pestaña ya cerrada."""
        res = {}
        hilos = []
        for k in "ab":
            hilos.append(threading.Thread(target=lambda k=k: res.update({k: recibidor.BUZON.espera(5)})))
            hilos[-1].start()
            time.sleep(.1)
        self.assertEqual(self.manda(BUENO), 200)
        for h in hilos:
            h.join(5)
        self.assertTrue(res["a"]["otra"])
        self.assertEqual(res["b"]["problema"]["titulo"], "A. Watermelon")

    def test_solo_de_una_extension(self):
        """Una web que tengas abierta no puede escribir aquí."""
        self.assertEqual(self.manda(BUENO, Origin="https://malo.example"), 403)
        self.assertEqual(self.manda(BUENO, Origin="null"), 403)
        self.assertEqual(self.manda(BUENO, Host="malo.example"), 403)
        self.assertEqual(recibidor.BUZON.n, 0)

    def test_lo_que_no_es_un_problema(self):
        for malo in (b"{", b"[]", b"3", {"name": "x"}, {"name": 3, "tests": []}, {"tests": []}):
            self.assertEqual(self.manda(malo), 400, malo)
        self.assertEqual(self.manda({**BUENO, "url": "javascript:alert(1)", "tests": [3, {"input": 5}] + BUENO["tests"] * 9}), 200)
        p = recibidor.BUZON.espera(0)["problema"]
        self.assertEqual((p["url"], len(p["casos"]), p["casos"][0]), ("", recibidor.MAX_CASOS - 1, {"entrada": "", "esperada": ""}))


if __name__ == "__main__":
    unittest.main()
