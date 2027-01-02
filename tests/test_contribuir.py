"""El formato de las contribuciones."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from contribuir import CASOS, CORPUS, MARCAS, RUTA, TEMAS, Ficha, FichaMal, Vista, archivos, casos, comprueba, con_idea, ejecuta, enlace, escribe, lee, main, rellena, repasa, ruta, todas
from traza import coincide


def una(**k):
    d = dict(lenguaje="python", codigo="n = int(input())\na = [0] * n\nfor i in range(n):\n    a[i] = i\nprint(sum(a))\n", titulo="Suma: fácil", problema="https://cses.fi/problemset/task/1083",
             tema="pasos", nivel=1, autor="SebasMusk", entrada="4\n\n")
    return Ficha(**{**d, **k})


class Formato(unittest.TestCase):
    def test_ida_y_vuelta(self):
        for len_ in MARCAS:
            f = una(lenguaje=len_, entrada="3\n  con sangría\n\núltima\n", salida="1\n", original="News Distribution", vistas={"uf.e": Vista("bosque", ("1d", "comprime"), "UF"), "g": Vista("lista")})
            g = lee(escribe(f), f.nombre)
            for c in ("lenguaje", "codigo", "titulo", "problema", "original", "tema", "nivel", "autor", "entrada", "salida", "vistas"):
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

    def test_en_los_dos_lenguajes(self):
        """Cada ejercicio de los que vienen con la aplicación está en C++ y en Python: el mismo título, la misma entrada y los mismos casos."""
        grupos = {}
        for f in todas():
            if f.autor == "ejemplo":
                grupos.setdefault(f.grupo, []).append(f)
        cs = casos()
        for grupo, fs in grupos.items():
            with self.subTest(grupo):
                self.assertEqual(sorted(f.lenguaje for f in fs), ["cpp", "python"])
                a, b = fs
                for c in ("titulo", "original", "problema", "tema", "nivel", "entrada"):
                    self.assertEqual(getattr(a, c), getattr(b, c), c)
                self.assertEqual(cs.get(a.archivo), cs.get(b.archivo))

    def test_idea(self):
        for codigo, idea in (("// Se ordena\n//  y ya\n#include <map>\n// esto no\n", "Se ordena y ya"), ("/* Se ordena\n * y ya */\nint x;\n", "Se ordena y ya"), ("#pragma GCC optimize\n// no\n", ""), ("int x;\n", "")):
            self.assertEqual(Ficha("cpp", codigo).idea, idea)
        self.assertEqual(Ficha("python", "# Se ordena\n# y ya\n\n# esto no\nx = 1\n").idea, "Se ordena y ya")

    def test_poner_la_idea(self):
        """La que se escribe al contribuir va delante, en un comentario. Si es la que ya había, nada."""
        larga = "Se ordena y se junta la más ligera con la más pesada, " * 4 + "y ya \\"
        for lenguaje, codigo, idea, queda in (("cpp", "int x;\n", " Se ordena\n y ya ", "// Se ordena y ya\nint x;\n"), ("python", "x = 1\n", "Se ordena", "# Se ordena\nx = 1\n"),
                                              ("cpp", "// Se ordena\n// y ya\nint x;\n", "Se ordena y ya", "// Se ordena\n// y ya\nint x;\n"), ("cpp", "int x;\n", " ", "int x;\n"),
                                              ("cpp", "// plantilla de otro\nint x;\n", "Se ordena", "// Se ordena\n\n// plantilla de otro\nint x;\n")):
            f = Ficha(lenguaje, codigo)
            con_idea(f, idea)
            self.assertEqual(f.codigo, queda)
        f = Ficha("cpp", "int x;\n")
        con_idea(f, larga)
        self.assertTrue(f.codigo.endswith("\nint x;\n") and all(x.startswith("// ") and not x.endswith("\\") for x in f.codigo.split("\n")[:-2]), f.codigo)
        self.assertEqual(f.idea, larga.rstrip("\\").strip())

    def test_animaciones(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main([f"--animaciones={d}/ver.html", str(CORPUS / "cses-1192-ejemplo.py")]), 0)
            h = (Path(d) / "ver.html").read_text(encoding="utf-8")
        self.assertIn("<title>Contar habitaciones (cses-1192-ejemplo.py)</title>", h)

    def test_casos(self):
        """casos/<tema>.json: cada ejercicio con los suyos, de menor a mayor. Valen para otra solución del mismo problema."""
        tema = {f.archivo: f.tema for f in todas()}
        for p in CASOS.glob("*.json"):
            for archivo, cs in json.loads(p.read_text(encoding="utf-8")).items():
                with self.subTest(archivo):
                    self.assertEqual(tema.get(archivo), p.stem)
                    self.assertTrue(len(cs) >= 3 and all(len(c) == 2 and all(isinstance(x, str) for x in c) for c in cs))
                    self.assertEqual(cs, sorted(cs, key=lambda c: (len(c[0]), c[0])))
        suyos = casos()["https://cses.fi/problemset/task/1083"]
        self.assertEqual(suyos, casos()["cses-1083-ejemplo.py"])
        f = una(codigo="n = int(input())\ns = sum(map(int, input().split()))\nprint(n * (n + 1) // 2 - s)\n", entrada="3\n1 3\n", salida="2\n")
        self.assertEqual(comprueba(f, casos=suyos), [])
        f.codigo = f.codigo.replace("(n + 1)", "4")
        self.assertEqual(comprueba(f, casos=suyos), ["con la entrada «2 1» da «3», y se espera «2»"])

    def test_coincide(self):
        for a, b, si in (("1 2\n3", "1\n2 3\n", True), ("1 2", "1 2 3", False), ("0.3333333", "0.33333333333", True), ("0.333", "0.33333333333", False), ("1e9", "1000000000", False),
                         ("2", "2.0000001", True), ("2.0", "2", False), ("", "", True), ("YES", "yes", False), ("1000000.5", "1000000.0", True)):
            self.assertEqual(coincide(a, b), si, (a, b))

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
