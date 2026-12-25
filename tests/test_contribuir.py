"""El formato de las contribuciones."""
import unittest

from contribuir import MARCAS, RUTA, TEMAS, Ficha, FichaMal, Vista, archivos, comprueba, ejecuta, enlace, escribe, lee, rellena, repasa, ruta


def una(**k):
    d = dict(lenguaje="python", codigo="n = int(input())\na = [0] * n\nfor i in range(n):\n    a[i] = i\nprint(sum(a))\n", titulo="Suma: fácil", problema="https://cses.fi/problemset/task/1083",
             tema="pasos", nivel=1, autor="SebasMusk", entrada="4\n\n")
    return Ficha(**{**d, **k})


class Formato(unittest.TestCase):
    def test_ida_y_vuelta(self):
        for len_ in MARCAS:
            f = una(lenguaje=len_, entrada="3\n  con sangría\n\núltima\n", salida="1\n", vistas={"uf.e": Vista("bosque", ("1d", "comprime"), "UF"), "g": Vista("lista")})
            g = lee(escribe(f), f.nombre)
            for c in ("lenguaje", "codigo", "titulo", "problema", "tema", "nivel", "autor", "entrada", "salida", "vistas"):
                self.assertEqual(getattr(f, c), getattr(g, c), c)

    def test_nombres(self):
        self.assertEqual(una().nombre, "cses-1083-sebasmusk.py")
        self.assertEqual(una(problema="https://codeforces.com/contest/1167/problem/C", lenguaje="cpp").nombre, "cf-1167c-sebasmusk.cpp")
        self.assertEqual(una(problema="").nombre, "suma-facil-sebasmusk.py")

    def test_fichas_malas(self):
        for texto in ("print(1)\n", '"""---\ntitulo: x\n', '"""---\ncolor: rojo\n---"""\n', '"""---\nvistas:\n  a = lista\n---"""\n'):
            with self.assertRaises(FichaMal):
                lee(texto, "x.py")
        self.assertTrue(repasa(una(problema="javascript:alert(1)")))
        self.assertTrue(repasa(una(autor="a b")))
        self.assertTrue(repasa(una(titulo="")))
        self.assertTrue(repasa(una(tema="magia")))
        self.assertTrue(repasa(una(nivel=7)))
        self.assertTrue(repasa(una(entrada='"""')))
        self.assertTrue(repasa(una(vistas={"a": Vista("dibujo_que_no_existe")})))

    def test_comprueba(self):
        f = una()
        rellena(f, ejecuta(f))
        self.assertEqual((f.salida, f.vistas["a"].dibujo), ("6\n", "lista"))
        self.assertEqual(comprueba(f), [])
        f.salida = "7\n"
        self.assertIn("la salida no coincide", comprueba(f)[0])
        f.codigo = "print(1 / 0)\n"
        self.assertIn("falla al ejecutarse, línea 1", comprueba(f)[0])

    def test_lo_que_se_ve_en_otro_sitio(self):
        """La izq y la der de un árbol no se dibujan sueltas porque ya se ve el árbol. Nadie ha decidido esconderlas: no se aprende de eso."""
        f = Ficha("python", "izq, der, valor = [1, -1, -1], [2, -1, -1], [5, 2, 8]\nr = []\ndef va(u):\n    if u != -1:\n        va(izq[u])\n        r.append(valor[u])\n        va(der[u])\nva(0)\n",
                  "Un árbol en dos listas", autor="ana", tema="arboles")
        rellena(f, ejecuta(f))
        self.assertEqual(list(f.vistas), ["r"])
        self.assertEqual(comprueba(f), [])

    def test_enlace(self):
        url, cabe = enlace(una())
        self.assertTrue(cabe and url.startswith("https://github.com/") and "filename=corpus%2Fcses-1083-sebasmusk.py&value=" in url)
        self.assertFalse(enlace(una(codigo="x = 1\n" * 3000))[1])

    def test_corpus_legible(self):
        for p in archivos():
            with self.subTest(p.name):
                f = lee(p.read_text(encoding="utf-8"), p.name)
                self.assertEqual(repasa(f), [])
                self.assertEqual(escribe(f), p.read_text(encoding="utf-8"))
                if f.autor == "ejemplo":
                    self.assertTrue(f.idea, "un ejemplo empieza con un comentario que diga cómo se resuelve: es la pista")

    def test_idea(self):
        for codigo, idea in (("// Se ordena\n//  y ya\n#include <map>\n// esto no\n", "Se ordena y ya"), ("/* Se ordena\n * y ya */\nint x;\n", "Se ordena y ya"), ("#pragma GCC optimize\n// no\n", ""), ("int x;\n", "")):
            self.assertEqual(Ficha("cpp", codigo).idea, idea)
        self.assertEqual(Ficha("python", "# Se ordena\n# y ya\n\n# esto no\nx = 1\n").idea, "Se ordena y ya")

    def test_ruta(self):
        """docs/ruta.md se escribe a mano: todos los temas, con ejercicios que existen, de ese tema y con su título."""
        fichas, r, vistos = {p.name: lee(p.read_text(encoding="utf-8"), p.name) for p in archivos()}, ruta(), set()
        self.assertEqual(list(r), list(TEMAS))
        for tema, t in r.items():
            self.assertTrue(t["texto"] and t["libro"] and t["ejercicios"], tema)
            for archivo, nota in t["ejercicios"]:
                with self.subTest(archivo):
                    self.assertEqual((fichas[archivo].tema, archivo in vistos), (tema, False))
                    self.assertIn(f"[{fichas[archivo].titulo}](../corpus/{archivo}). {nota}\n", RUTA.read_text(encoding="utf-8"))
                vistos.add(archivo)
        self.assertEqual(sum(len(t["ejercicios"]) for t in r.values()), RUTA.read_text(encoding="utf-8").count("](../corpus/"), "hay una línea mal escrita")


if __name__ == "__main__":
    unittest.main()
