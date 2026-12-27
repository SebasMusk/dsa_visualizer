"""El ejemplo de un enunciado, copiado con sus títulos: qué es la entrada y qué la salida. web/pegado.js. (Con las etiquetas de la página, en test_navegador.py.)"""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
JS = """
const vm = require('vm'), mundo = vm.createContext({});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8') + ';this.Pegado = Pegado', mundo);
console.log(JSON.stringify(JSON.parse(process.argv[2]).map(t => mundo.Pegado.ejemplos(t))));
"""
SI = {                                                       # los datos son nuestros; los títulos y lo que hay alrededor, como los pone cada página
    "Codeforces": ("inputCopy\n3\n1 2 3\noutputCopy\n6", [("3\n1 2 3", "6")]),
    "Codeforces, dos ejemplos y una nota": ("Examples\nInput\nCopy\n3\n1 2 3\nOutput\nCopy\n6\nInput\nCopy\n1\n5\nOutput\nCopy\n5\n\nNote\nIn the first example, 1 + 2 + 3 = 6.", [("3\n1 2 3", "6"), ("1\n5", "5")]),
    "Codeforces, la página entera": ("A. Suma\ntime limit per test\n1 second\n\nInput\nThe first line contains n.\n\nOutput\nPrint the sum.\n\nExample\nInputCopy\n3\n1 2 3\nOutputCopy\n6\n", [("3\n1 2 3", "6")]),
    "CSES": ("Example\n\nInput:\n\n5\n2 3 1 5\nOutput:\n\n4\n", [("5\n2 3 1 5", "4")]),
    "CSES, la página entera": ("Time limit: 1.00 s\nInput\nThe first line has an integer n.\nOutput\nPrint one integer.\nConstraints\n\n1 ≤ n ≤ 10\n\nExample\nInput:\n5\n2 3 1 5\n\nOutput:\n4\nExplanation: falta el 4.", [("5\n2 3 1 5", "4")]),
    "AtCoder": ("Sample Input 1 Copy\n3 5\n2 4\nSample Output 1 Copy\n8\nThe sum of the numbers is 8.\n\nSample Input 2 Copy\n1 1\nSample Output 2 Copy\n2", [("3 5\n2 4", "8"), ("1 1", "2")]),
    "AtCoder, la página entera": ("Input\nThe input is given in the following format:\n\nA B\nOutput\nPrint the answer.\n\nSample Input 1\nCopy\n3 5\nSample Output 1\nCopy\n8\n", [("3 5", "8")]),
    "LeetCode": ("Example 1:\n\nInput: nums = [2,7,1], target = 9\nOutput: [0,1]\nExplanation: Because 2 + 7 = 9.\nExample 2:\n\nInput: nums = [3,2,4], target = 6\nOutput: [1,2]\n \n\nConstraints:\n\n2 <= nums.length\n",
                 [("nums = [2,7,1], target = 9", "[0,1]"), ("nums = [3,2,4], target = 6", "[1,2]")]),
    "LeetCode, una clase": ("Input\n[\"Pila\", \"push\", \"pop\"]\n[[], [1], []]\nOutput\n[null, null, 1]\n\nExplanation\nPila p = new Pila();", [('["Pila", "push", "pop"]\n[[], [1], []]', "[null, null, 1]")]),
    "USACO": ("SAMPLE INPUT:\n4\n1 2 3 4\nSAMPLE OUTPUT: \n10\nSCORING:\nInputs 2-4: N<=100", [("4\n1 2 3 4", "10")]),
    "Acepta el reto": ("Entrada de ejemplo\n\n3\n1 2 3\n\nSalida de ejemplo\n\n6\n", [("3\n1 2 3", "6")]),
    "numerados": ("Entrada 1\n5\nSalida 1\n6\nEntrada 2\n7\nSalida 2\n8", [("5", "6"), ("7", "8")]),
    "solo la entrada": ("InputCopy\r\n3\r\n1 2 3\r\n", [("3\n1 2 3", "")]),
    "solo la salida": ("Output\nCopy\n6\n7\n", [("", "6\n7")]),
    "líneas en blanco y frases": ("Input\n2\n\n1 2\n\n3 4\nOutput\nCase 1: 3\n\nCase 2: 7\n", [("2\n\n1 2\n\n3 4", "Case 1: 3\n\nCase 2: 7")]),
    "la salida son frases": ("Input\n2\nOutput\nThere are 2 ways to do it.\nThere are 3 ways to do it.\n", [("2", "There are 2 ways to do it.\nThere are 3 ways to do it.")]),
    "la palabra es un dato": ("Input\nCopy\nCopy\nOutput\nCopy\n4\n", [("Copy", "4")]),
}
NO = ["", "3\n1 2 3\n", "hola\ninput\nadiós\noutput", "Input", "input x\noutput y", "Sample Input 1\tSample Output 1\n3\n1 2 3\n6\n", "Input\nOutput\n3\n1 2 3\n6", "nums = [2,7], target = 9", "salida 5\nentrada 3\n"]


@unittest.skipUnless(shutil.which("node"), "hace falta node")
class Pegado(unittest.TestCase):
    def ejemplos(self, textos):
        return json.loads(subprocess.run(["node", "-e", JS, str(WEB / "pegado.js"), json.dumps(textos)], capture_output=True, encoding="utf-8", check=True).stdout)

    def test_cada_cosa_a_su_sitio(self):
        for (juez, (_, espera)), sale in zip(SI.items(), self.ejemplos([t for t, _ in SI.values()])):
            with self.subTest(juez):
                self.assertEqual([(c["entrada"], c["esperada"]) for c in sale or []], espera)

    def test_lo_demas_se_pega_como_esta(self):
        """Sin títulos, o en una tabla donde no se sabe qué es de quién."""
        for texto, sale in zip(NO, self.ejemplos(NO)):
            with self.subTest(texto):
                self.assertIsNone(sale)
