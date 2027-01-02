"""El programa acaba y no ha escrito nada: por qué no ha llegado a la línea que escribe."""
import unittest

from avisos.nada import por_que_no_escribe
from cpp import falta
from traza import trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
# (Python, C++, entrada, lo que se dice de cada uno). None: no hay nada que decir. "": ya hay un aviso que lo cuenta.
CASOS = {
    "un if que no se cumple": ("n = int(input())\nif n > 5:\n    print(n)\n", "int main() {\n  int n;\n  cin >> n;\n  if (n > 5)\n    cout << n;\n}", "3",
                               "escribe la línea 3, pero la condición de la línea 2 no se cumple: n > 5, con n = 3", "escribe la línea 7, pero la condición de la línea 6 no se cumple: n > 5, con n = 3"),
    "ni una vez en todo el bucle": ("n = int(input())\nfor i in range(n):\n    if i > 5:\n        for j in range(3):\n            print(i, j)\n",
                                    "int main() {\n  int n;\n  cin >> n;\n  for (int i = 0; i < n; i++) {\n    if (i == 7) {\n      cout << i;\n      return 0;\n    }\n  }\n}", "3",
                                    "escribe la línea 5, pero la condición de la línea 3 no se ha cumplido nunca", "escribe la línea 8, pero la condición de la línea 7 no se ha cumplido nunca"),
    "va en el else": ("n = int(input())\nfor i in range(n):\n    if i < 50:\n        n += 1\n    else:\n        print(i)\n", "int main() {\n  int n;\n  cin >> n;\n  if (n < 5) n++;\n  else cout << n;\n}", "3",
                      "escribe la línea 6, pero va en el else, y la condición de la línea 3 se ha cumplido siempre", "escribe la línea 7, pero va en el else, y la condición de la línea 6 se ha cumplido"),
    "una lista que no se ha llenado": ("n = int(input())\nres = []\nfor i in range(n):\n    if i > 5:\n        res.append(i)\nfor x in res:\n    print(x)\n",
                                       "int main() {\n  int n;\n  cin >> n;\n  vector<int> res;\n  for (int i = 0; i < n; i++)\n    if (i > 5) res.push_back(i);\n  for (int x : res) cout << x;\n}", "3",
                                       "escribe la línea 7, pero el bucle de la línea 6 no da ninguna vuelta, porque res no tiene nada. La que mete algo es la línea 5, y la condición de la línea 4 no se ha cumplido nunca",
                                       "el bucle de la línea 9 no da ninguna vuelta, porque res no tiene nada. La que mete algo es la línea 8, y su condición no se ha cumplido nunca"),
    "un while que no empieza": ("n = int(input())\nwhile n > 5:\n    print(n)\n    n -= 1\n", "int main() {\n  int n;\n  cin >> n;\n  while (n > 5) { cout << n; n--; }\n}", "3",
                                "escribe la línea 3, pero la condición del while de la línea 2 no se cumple ni la primera vez: n > 5, con n = 3", "la condición del while de la línea 6 no se cumple ni la primera vez: n > 5, con n = 3"),
    "cero casos": ("def resuelve():\n    print(int(input()))\nfor _ in range(int(input())):\n    resuelve()\n", "void resuelve();\nint main() {\n  int t;\n  cin >> t;\n  while (t--) resuelve();\n}\nvoid resuelve() {\n  cout << 3;\n}", "0",
                   "escribe la línea 2, pero a resuelve() la llama la línea 4, y el bucle de la línea 3 no da ninguna vuelta", "escribe la línea 10, pero a resuelve() la llama la línea 7, y su bucle no da ninguna vuelta, porque t vale 0"),
    "no la llama nadie": ("def resuelve():\n    print(3)\nx = 3\n", "void resuelve() {\n  cout << 3;\n}\nint main() {\n  int x = 3;\n}", "", "", "escribe la línea 4, pero a resuelve() no la llama nadie"),
    "acaba antes": ("import sys\nn = int(input())\nif n == 3:\n    sys.exit()\nprint(n)\n", "int main() {\n  int n;\n  cin >> n;\n  if (n == 3) return 0;\n  cout << n;\n}", "3",
                    "escribe la línea 5, pero el programa acaba antes, en la línea 4", "escribe la línea 7, pero el programa acaba antes, en la línea 6"),
    "la función acaba antes": ("def f(n):\n    if n == 3:\n        return\n    print(n)\nf(int(input()))\n", "void f(int n) {\n  if (n == 3)\n    return;\n  cout << n;\n}\nint main() {\n  int n;\n  cin >> n;\n  f(n);\n}", "3",
                               "escribe la línea 4, pero f() acaba antes, en la línea 3", "escribe la línea 6, pero f() acaba antes, en la línea 5"),
    "aún no hay nada que escriba": ("n = int(input())\nx = n * 2\n", "int main() {\n  int n;\n  cin >> n;\n}", "3", None, None),
    "sí ha escrito": ("print(3)\nif 1 > 2:\n    print(4)\n", "int main() {\n  cout << 3;\n  if (1 > 2) cout << 4;\n}", "", None, None),
}


class Nada(unittest.TestCase):
    def test_los_dos_lenguajes(self):
        for n, (py, cpp, entrada, *dice) in CASOS.items():
            for lenguaje, codigo, espera in list(zip(("python", "cpp"), (py, H + cpp), dice))[:1 if falta() else 2]:
                with self.subTest(n, lenguaje=lenguaje):
                    t = trazar(lenguaje, codigo, entrada)
                    self.assertIsNone(t["error"])
                    r = por_que_no_escribe(t, "5")
                    self.assertEqual(r and r["mensaje"], None if espera is None else "No ha escrito nada" + (": " if espera else "") + espera)
                    if r:
                        self.assertIn(f"línea {r['linea']}", r["mensaje"] + f"línea {r['linea']}" * (not espera or "nadie" in espera))
                        self.assertLess(r["paso"], len(t["pasos"]))

    def test_si_ya_hay_un_aviso(self):
        """De range(n, 0) ya se dice qué le pasa: aquí basta con decir que no ha salido nada."""
        t = trazar("python", "n = int(input())\nfor i in range(n, 0):\n    print(i)\n", "3")
        self.assertEqual((por_que_no_escribe(t, "3 2 1")["mensaje"], t["avisos"][0]["linea"]), ("No ha escrito nada", 2))

    def test_sin_ningun_print(self):
        t = trazar("python", "n = int(input())\nx = 2 * n\n", "3")
        self.assertIsNone(por_que_no_escribe(t, "6"))          # puede que aún no lo haya escrito
        self.assertEqual(por_que_no_escribe(t, "6", a_medias=False), {"mensaje": "El programa no escribe nada: no hay ningún print"})

    def test_una_lista_vacia(self):
        self.assertEqual(por_que_no_escribe(trazar("python", "res = []\nprint(*res)\n"), "5")["mensaje"], "No ha escrito nada: en la línea 2, res no tiene nada")
        self.assertIsNone(por_que_no_escribe(trazar("python", "res = []\nprint(*res)\n"), ""))      # no se sabe si tenía que salir algo


if __name__ == "__main__":
    unittest.main()
