"""«¿Cuánto tarda?»: con qué tamaños se mide y qué se dice de lo que sale. web/mide.js."""
import json
import math
import shutil
import subprocess
import unittest
from pathlib import Path

from generador import FORMAS

WEB = Path(__file__).resolve().parent.parent / "web"
# Mide como lo haría la página, pero con lo que tardaría un programa que hace f(n) cuentas: mil millones por segundo, y 1,5 ms solo en arrancar.
JS = """
const fs = require('fs'), vm = require('vm'), mundo = vm.createContext({document: {getElementById: () => null}});
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8') + ';this.Mide = Mide', mundo);
const {Mide} = mundo, res = {};
for (const [nombre, f] of Object.entries(JSON.parse(process.argv[2]))) {
  const p = [], ruido = i => 1 + .07 * Math.sin(i * 7.3), cuentas = new Function('n', 'return ' + f);
  for (let n = Mide.siguiente(p); n; n = Mide.siguiente(p)) {
    const c = cuentas(n), ms = 1.5 + c / 1e6 * ruido(p.length), letras = nombre === 'mapa' ? n * (n + 1) : 7 * n;
    p.push(c === -1 ? {n, ms: null, roto: true, por: 'Línea 7'} : {n, letras, ms: ms > 2000 ? null : ms, ...(ms > 2000 ? {por: 'tarda más de 2 s'} : {})});
    if (c === -1) break;
  }
  p.sort((a, b) => a.n - b.n);
  res[nombre] = {n: p.map(x => x.n), crece: (Mide.crece(p) || {}).que, dice: Mide.dice(p)};
}
console.log(JSON.stringify(res));
"""


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Mide(unittest.TestCase):
    def mide(self, **programas):
        return json.loads(subprocess.run(["node", "-e", JS, str(WEB / "mide.js"), json.dumps(programas)], capture_output=True, encoding="utf-8", check=True).stdout)

    def test_como_crece(self):
        r = self.mide(lineal="200 * n", ordena="20 * n * Math.log2(n)", cuadrado="n * n", raiz="n * Math.sqrt(n) * 3", cubo="n ** 3", cuarta="n ** 4", constante="1000",
                      subconjuntos="n * 2 ** n", permutaciones="Array.from({length: n}, (_, i) => i + 1).reduce((a, b) => a * b, 1)", fibonacci="3 * 1.618 ** n")
        self.assertEqual({k: v["crece"] for k, v in r.items() if v.get("crece")},
                         {"lineal": "n, o como n log n", "ordena": "n, o como n log n", "cuadrado": "n²", "raiz": "n√n", "cubo": "n³", "cuarta": "n⁴", "subconjuntos": "2ⁿ", "fibonacci": "1,6ⁿ"})
        self.assertEqual(r["cuadrado"]["dice"], ["En un segundo da tiempo hasta n = 30\u202f000, más o menos", "Al doblar n, tarda 4 veces más: crece como n²."])
        self.assertEqual(r["ordena"]["dice"][0], "Con n = 200\u202f000 tarda 74 ms: da tiempo de sobra")
        self.assertEqual(r["constante"]["dice"][1], "Lo que tarda apenas depende de n.")
        self.assertEqual(r["subconjuntos"]["dice"][0], "En un segundo da tiempo hasta n = 25, más o menos")
        self.assertRegex(r["fibonacci"]["dice"][1], r"^Por cada uno que se suma a n, tarda 1,6 veces más")
        self.assertEqual(r["permutaciones"]["dice"][0], "Con n = 13 ya tarda más de 2 segundos")

    def test_con_otros_datos(self):
        """Ordenados, iguales, en fila…: solo se dice si va mucho peor que al azar, y la peor de todas."""
        js = JS.split("const {Mide} = mundo")[0] + "console.log(JSON.stringify(JSON.parse(process.argv[2]).map(([f, ms]) => mundo.Mide.peor(f, ms))))"
        casos = [[[{"forma": "ordenados", "ms": 90}, {"forma": "iguales", "ms": 40}], 45], [[], 45],
                 [[{"forma": "ordenados", "ms": 90}, {"forma": "al revés", "ms": 640}, {"forma": "iguales", "ms": 200}], 45],
                 [[{"forma": "en estrella", "ms": 900}, {"forma": "en fila", "ms": None, "por": "Tarda más de 2 segundos."}], 80],
                 [[{"forma": "en fila", "ms": None, "roto": True, "por": "Línea 7: recursión demasiado profunda"}], 3],
                 [[{"forma": "iguales", "ms": 20}], 2]]
        r = json.loads(subprocess.run(["node", "-e", js, str(WEB / "mide.js"), json.dumps(casos)], capture_output=True, encoding="utf-8", check=True).stdout)
        self.assertEqual(r, ["", "", "Con los datos de mayor a menor, tarda 640 ms, 14 veces más.", "Con los datos unidos en fila, tarda más de 2 segundos.",
                             "Con los datos unidos en fila, se rompe. Línea 7: recursión demasiado profunda", ""])
        self.assertEqual([f for f in FORMAS if f"'{f}': " not in (WEB / "mide.js").read_text(encoding="utf-8")], [])      # las mismas que sabe hacer generador.py

    def test_con_que_tamanos(self):
        """Hasta 28 de cuatro en cuatro, que es donde se notan los que prueban todo; luego deprisa, y doblando cuando ya se puede medir. No más de TOPE."""
        r = self.mide(lineal="200 * n", cuadrado="n * n", subconjuntos="n * 2 ** n", malo="1e12", pequeno="n > 100 ? -1 : n", mapa="2 * n * n")
        self.assertEqual(r["lineal"]["n"], [8, 12, 16, 20, 24, 28, 64, 256, 1024, 4096, 8192, 16384, 32768, 65536, 131072, 200000])
        self.assertEqual(r["cuadrado"]["n"][-4:], [4096, 8192, 16384, 32768])
        self.assertLess(max(r["subconjuntos"]["n"]), 30)
        self.assertEqual(r["malo"]["dice"], ["No acaba ni con n = 8", "tarda más de 2 s"])
        self.assertEqual(r["pequeno"]["dice"], ["Con n = 256 se rompe", "Línea 7"])
        self.assertEqual(r["mapa"]["n"][-3:], [256, 1024, 2048])                # con 4096 × 4096 la entrada ya sería demasiado grande
        self.assertEqual(r["mapa"]["dice"][0], "Con n = 2048 tarda 10 ms")
        self.assertTrue(all(len(v["n"]) <= 26 and max(v["n"]) <= 200000 for v in r.values()))


if __name__ == "__main__":
    unittest.main()
