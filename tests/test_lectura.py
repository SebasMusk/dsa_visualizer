"""Lo que se dice de la entrada: si el programa la ha leído entera, si le falta algo o si se para en un dato que no esperaba."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lectura import limpia  # noqa: E402
from traza import trazar  # noqa: E402
from vistas import hechos  # noqa: E402

hechos.ESTRICTO = True
H = "#include <bits/stdc++.h>\nusing namespace std;\n"
LISTA = "int main() {\n int n;\n cin >> n;\n vector<int> a(n);\n for (int i = 0; i < n; i++) {\n  cin >> a[i];\n }\n cout << a[0];\n}"
CPP = {                                                      # nombre: (programa, entrada, lo que se dice). La primera línea del programa es la 3
    "entera": (LISTA, "3\n1 2 3\n", {}),
    "sobra": (LISTA, "3\n1 2 3\n4 5\n6", {"sobra": "4 5\n6", "lineas": 2}),
    "falta": (LISTA, "3\n1 2\n", {"falta": 8}),
    "falta en una vuelta que no se enseña": (LISTA, "5000\n" + "1 " * 4000, {"falta": 8}),
    "nada": (LISTA, "", {"falta": 5}),
    "una letra": (LISTA, "3\n1 x 2\n", {"falta": 8, "pone": "x"}),
    "con el nombre delante": (LISTA, "n = 3\n1 2 3\n", {"falta": 5, "pone": "n = 3"}),
    "con iteradores": ("int main() {\n vector<int> v((istream_iterator<int>(cin)), istream_iterator<int>());\n cout << v.size();\n}", "3 4\n5\n", {}),
    "un decimal": (LISTA, "3\n1 2.5 2\n", {"falta": 8, "pone": "2.5"}),
    "no cabe": (LISTA, "2\n1 99999999999\n", {"falta": 8, "grande": "99999999999"}),
    "no cabe y además se rompe": ("int main() {\n int a, b;\n cin >> a >> b;\n cout << a + b;\n}", "1 99999999999", {"falta": 5, "grande": "99999999999"}),
    "hasta el final": ("int main() {\n int x, s = 0;\n while (cin >> x) s += x;\n cout << s;\n}", "3 4\n5\n", {}),
    "hasta donde puede": ("int main() {\n int x, s = 0;\n while (cin >> x) s += x;\n cout << s;\n}", "3 y 5\n", {"sobra": "y 5", "lineas": 1}),
    "pregunta si ha leído": ("int main() {\n int x;\n cin >> x;\n if (!cin) return 0;\n cout << x;\n}", "", {}),
    "una función que dice si ha leído": ("bool lee(int& x) {\n return bool(cin >> x);\n}\nint main() {\n int x, s = 0;\n while (lee(x)) s += x;\n cout << s;\n}", "3 4\n", {}),
    "scanf": ('int main() {\n int a, b;\n scanf("%d", &a);\n scanf("%d", &b);\n printf("%d", a + b);\n}', "3\n", {"falta": 6}),
    "scanf con una letra": ('int main() {\n int a, b;\n scanf("%d%d", &a, &b);\n printf("%d", a);\n}', "3 abc\n", {"falta": 5, "pone": "abc"}),
    "scanf hasta el final": ('int main() {\n int a, s = 0;\n while (scanf("%d", &a) != EOF) s += a;\n printf("%d", s);\n}', "3 4\n", {}),
    "getline": ("int main() {\n int n;\n cin >> n;\n string s;\n getline(cin, s);\n getline(cin, s);\n cout << s;\n}", "3\n", {"falta": 8}),
    "sin sincronizar": ("int main() {\n ios::sync_with_stdio(false);\n cin.tie(nullptr);\n string s;\n cin >> s;\n cout << s;\n}", "ab\ncd\n", {"sobra": "cd", "lineas": 1}),
    "de un archivo": ('int main() {\n ifstream fin("vacas.in");\n int a, b;\n fin >> a;\n fin >> b;\n cout << a;\n}', "3\n", {"falta": 7}),
    "de un archivo, y lo cierra": ('int main() {\n freopen("vacas.in", "r", stdin);\n int a;\n cin >> a;\n cout << a;\n fclose(stdin);\n}', "3 4\n", {"sobra": "4", "lineas": 1}),
    "de otro sitio": ('int main() {\n istringstream ss("7 x");\n int a, b;\n ss >> a;\n ss >> b;\n cout << a;\n}', "", {}),
    "cin lee de otro sitio": ('void f() {\n istringstream ss("7 8");\n cin.rdbuf(ss.rdbuf());\n int a;\n cin >> a;\n cout << a;\n}\nint main() {\n f();\n}', "1\n", None),
    "letra a letra, sin fin": ("int lee() {\n int x = 0;\n char c = getchar();\n while (c < '0') c = getchar();\n while (c >= '0') { x = x * 10 + c - '0'; c = getchar(); }\n return x;\n}\nint main() {\n int a = lee(), b = lee();\n cout << a + b;\n}", "3\n", {"falta": 6}),
}
PYTHON = {
    "entera": ("n = int(input())\na = list(map(int, input().split()))\nprint(a[0])\n", "3\n1 2 3\n", {}),
    "sobra": ("n = int(input())\nprint(n)\n", "3\n1 2 3\n4", {"sobra": "1 2 3\n4", "lineas": 2}),
    "falta": ("n = int(input())\na = list(map(int, input().split()))\nprint(a[0])\n", "3\n", {"falta": 2}),
    "readline no avisa": ("import sys\ninput = sys.stdin.readline\nn = int(input())\na = list(map(int, input().split()))\nprint(sum(a))\n", "3\n", {"falta": 4}),
    "readline, y luego falla": ("import sys\ninput = sys.stdin.buffer.readline\nn = int(input())\na = [int(input()) for _ in range(n)]\nprint(sum(a))\n", "3\n1\n", {"falta": 4}),
    "de golpe": ("import sys\nit = iter(sys.stdin.read().split())\nn = int(next(it))\na = []\nfor _ in range(n):\n    a.append(int(next(it)))\nprint(a)\n", "3\n1 2\n", {"falta": 6}),
    "hasta el final": ("import sys\ns = 0\nwhile True:\n    x = sys.stdin.readline()\n    if not x:\n        break\n    s += int(x)\nprint(s)\n", "3\n4\n", {}),
    "línea a línea": ("import sys\ns = 0\nfor x in sys.stdin:\n    s += int(x)\nprint(s)\n", "3\n4\n", {}),
    "una línea en blanco delante": ("n = int(input())\nprint(n)\n", "\n3\n", {"mal": 1, "pone": ""}),
    "todo en la misma línea": ("import sys\ninput = sys.stdin.buffer.readline\nn = int(input())\nprint(n)\n", "3 1 2 3\n", {"mal": 1, "pone": "3 1 2 3"}),
    "con comas": ("n = int(input())\na = list(map(int, input().split()))\nprint(a)\n", "3\n1, 2, 3\n", {"mal": 2, "pone": "1, 2, 3"}),
    "faltan en su línea": ("n, m = map(int, input().split())\nprint(n + m)\n", "3\n4\n", {"mal": 1, "pone": "3"}),
    "falla por otra cosa": ("n = int(input())\nprint(int('a') + n)\n", "3\n", None),
    "con try": ("s = 0\nwhile True:\n    try:\n        s += int(input())\n    except EOFError:\n        break\nprint(s)\n", "3\n4\n", {}),
}


class Lectura(unittest.TestCase):
    def mira(self, lenguaje, casos, antes=""):
        for nombre, (codigo, entrada, dice) in casos.items():
            with self.subTest(nombre):
                limite = {"limite": 0.5} if "sin fin" in nombre else {}
                self.assertEqual(trazar(lenguaje, antes + codigo, entrada, **limite).get("lectura"), dice)

    def test_cpp(self):
        self.mira("cpp", CPP, H)

    def test_python(self):
        self.mira("python", PYTHON)

    def test_el_error_dice_que_falta_entrada(self):
        for nombre in ("falta", "readline, y luego falla", "de golpe"):
            codigo, entrada, _ = PYTHON[nombre]
            self.assertIn("se ha acabado la entrada", trazar("python", codigo, entrada)["error"]["mensaje"], nombre)

    def test_el_error_de_lo_que_no_es_un_numero(self):
        lee = "import sys\ninput = sys.stdin.%s.readline\nn = int(input())\n"
        for codigo, entrada, dice in (("n = int(input())\n", "\n3\n", "ahí no hay ningún número: es un texto vacío"), (lee.replace("%s.", ""), "\n3\n", "ahí no hay ningún número: es un texto vacío"),
                                      (lee % "buffer", "\n3\n", "ahí no hay ningún número: es un texto vacío"), ("n = float(input())\n", "\n3\n", "ahí no hay ningún número: es un texto vacío"),
                                      (lee % "buffer", "3 4\n", "int() no puede con '3 4': son varios datos, ¿split()?"), ("n = int(input())\n", "x\n", "int() no puede convertir 'x' en un entero"),
                                      ("n = int(input())\n", "n = 3\n", "int() no puede con 'n = 3': tiene que ir solo el número"), ("a = list(map(int, input().split()))\n", "1, 2\n", "int() no puede con '1,': lleva una coma"),
                                      ("n = float(input())\n", "2,5\n", "float() no puede con '2,5': los decimales van con punto"), ("n = int(input())\n", "2.5\n", "int() no puede con '2.5': tiene decimales, y para eso está float()"),
                                      ("a = [float(x) for x in input()]\n", "1,5\n", "float() no puede convertir ',' en un número"),
                                      ("a = [int(x) for x in input().split(' ')]\n", "1  2\n", "hay dos espacios seguidos, y split(' ') saca un texto vacío de entre los dos: usa split(), sin nada dentro")):
            with self.subTest(codigo, entrada=entrada):
                self.assertEqual(trazar("python", codigo, entrada)["error"]["mensaje"], dice)

    def test_lo_que_se_copia_de_una_web(self):
        self.assertEqual(limpia("3\u00a04\r\n\u22125 a\u2013b\u200b"), "3 4\n-5 a\u2013b\n")
        self.assertEqual((limpia(""), limpia("7\n"), limpia("7")), ("", "7\n", "7\n"))
        self.assertEqual(limpia("3 4 \nab\t \n  c d\n   \n"), "3 4\nab\n  c d\n   \n")          # al final de una línea; lo demás puede ser un dibujo
        self.assertEqual(limpia("    2 3\n    #.#\n      .\n"), "2 3\n#.#\n  .\n")
        self.assertEqual(limpia("  \n"), "  \n")
        self.assertEqual(trazar("python", "print(input() + '.')", "hola   \n")["salida"], "hola.\n")
        suma = {"cpp": H + "int main() {\n int a, b;\n cin >> a >> b;\n cout << a + b;\n}", "python": "a, b = map(int, input().split())\nprint(a + b)\n"}
        for lenguaje, codigo in suma.items():
            t = trazar(lenguaje, codigo, "3\u00a0\u22124\ufeff")
            self.assertEqual((t["salida"].strip(), t["lectura"]), ("-1", {}))

    def test_una_suma_que_desborda(self):
        t = trazar("cpp", H + "int main() {\n int s = 0;\n for (int x : {2000000000, 2000000000}) s += x;\n cout << s;\n}")
        self.assertEqual((t["error"]["mensaje"][:15], t["error"]["linea"]), ("Desbordamiento.", 5))      # el tipo, con g++, es «trampa»


if __name__ == "__main__":
    unittest.main()
