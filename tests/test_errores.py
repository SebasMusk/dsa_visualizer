"""Por qué no compila un programa de C++, o por qué falla uno de Python: que lo diga en castellano, en la línea en la que está el fallo y no donde
se da cuenta el compilador. Cada caso es (programa, línea, algo de lo que dice)."""
import unittest

from cpp import ErrorDeCompilacion, explica, falta
from traza import NoCompila, trazar

H = "#include <bits/stdc++.h>\nusing namespace std;\n"
BUCLE = """int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
        a[i]++;
    }
    int s = 0;
    for (int x : a) {
        s += x;
    }
    cout << s << "\\n";
}
"""

CASOS = {
    "comillas de Word": ("int main() {\n    int n = 5;\n    cout << “hola” << n;\n}\n", 5, "«“» no vale en un programa: aquí se escribe «\"»"),
    "un menor o igual de verdad": ("int main() {\n    int n = 5;\n    if (n ≤ 3) cout << \"≤\";\n}\n", 5, "aquí se escribe «<=»"),
    "un espacio que no se ve": ("int main() {\n    int n = 5;\u200b\n    cout << n;\n}\n", 4, "hay un espacio que no lo es"),
    # Paréntesis, llaves y comillas: lo que se ha quedado abierto
    "falta el } de un for": (BUCLE.replace("a[i]++;\n    }", "a[i]++;"), 7, "la «{» de esta línea no se cierra"),
    "falta el { de un for": (BUCLE.replace("i++) {", "i++)"), 7, "le falta la «{»"),
    "falta el { de main": (BUCLE.replace("main() {", "main()"), 3, "le falta la «{»"),
    "sobra un }": (BUCLE.replace("s += x;\n    }", "s += x;\n    }\n    }"), 15, "sobra una «}»"),
    "falta el } de una función": ("int f(int x) {\n    if (x > 2) {\n        x++;\n    return x;\n}\n" + BUCLE, 4, "no se cierra"),
    "falta un )": (BUCLE.replace("i++) {", "i++ {"), 7, "falta un «)»"),
    "falta un ) en una cuenta": (BUCLE.replace("s += x;", "s += (x + 1;"), 13, "falta un «)»"),
    "falta un (": (BUCLE.replace("a.size()", "").replace("main() {", "main) {"), 3, "sobra un «)», o falta el «(»"),
    "falta el ( de un if": (BUCLE.replace("s += x;", "if x > 2) s += x;"), 13, "falta «(»"),
    "falta un ]": (BUCLE.replace("a[i]++;", "a[i = 3;"), 9, "falta un «]»"),
    "faltan unas comillas": (BUCLE.replace('"\\n"', '"\\n'), 15, "faltan unas comillas"),
    "falta un ;": (BUCLE.replace("int s = 0;", "int s = 0"), 11, "falta un «;»"),
    "comas en un for": (BUCLE.replace("int i = 0; i < n; i++", "int i = 0, i < n, i++"), 7, "se separan con «;»"),
    # Cabeceras
    "una cabecera mal escrita": ("#include <iostream>\n#include <vecotr>\nint main() {}\n", 2, "¿era <vector>?"),
    "una cabecera de hace treinta años": ("#include <iostream.h>\nint main() {}\n", 1, "¿era <iostream>?"),
    "una cabecera de nadie": ("#include \"mis_cosas.h\"\nint main() {}\n", 1, "no encuentro la cabecera «mis_cosas.h»"),
    "getch": ("int main() {\n    cout << 1;\n    getch();\n}\n", 5, "solo existe en Windows"),
    "una instrucción sin su cabecera": ("int main() {\n    int x = _tzcnt_u32(8);\n}\n", 4, "falta #include <immintrin.h>"),
    # Nombres
    "falta using namespace std": ("#include <iostream>\nint main() {\n    int n;\n    cin >> n;\n}\n", 4, "using namespace std;"),
    "la i de un for, fuera": (BUCLE.replace("int s = 0;", "int s = i;"), 11, "es del for de la línea 7"),
    "de otro bloque": (BUCLE.replace("a[i]++;", "int k = 3;").replace("int s = 0;", "int s = k;"), 11, "se declara en la línea 9"),
    "un while sin llaves": ("int main() {\n    int m = 2;\n    while (m--)\n        int a;\n        cin >> a;\n}\n", 7, "le faltan las llaves"),
    "una función más abajo": ("int main() {\n    f(3);\n}\nvoid f(int x) {\n    cout << x;\n}\n", 4, "está más abajo, en la línea 6"),
    "mal escrita": (BUCLE.replace("cout << s ", "cout << suma ").replace("int s = 0", "int sumas = 0").replace("s += x", "sumas += x"), 15, "¿es «sumas»?"),
    "un campo que sobra": ("int main() {\n    pair<int, int> p;\n    cout << p.primero;\n}\n", 5, "es first"),
    # De Python
    "print": (BUCLE.replace("cout << s << \"\\n\";", "print(s);"), 15, "se escribe con cout"),
    "len": (BUCLE.replace("cout << s", "cout << len(a)"), 15, "v.size()"),
    "elif": (BUCLE.replace("s += x;", "if (x > 2) s++;\n        elif (x < 1) s--;"), 14, "else if"),
    "append": (BUCLE.replace("a[i]++;", "a.append(3);"), 9, "push_back"),
    "True": (BUCLE.replace("int s = 0;", "bool s = True;"), 11, "true, en minúsculas"),
    # Lo que tiene cada cosa
    "push en un vector": (BUCLE.replace("a[i]++;", "a.push(3);"), 9, "push_back(x)"),
    "top en una cola": ("int main() {\n    queue<int> q;\n    q.push(1);\n    cout << q.top();\n}\n", 6, "front()"),
    "push_back en un set": ("int main() {\n    set<int> q;\n    q.push_back(1);\n}\n", 5, "insert(x)"),
    "size sin paréntesis": (BUCLE.replace("cout << s", "cout << a.size"), 15, "size()"),
    "cin <<": (BUCLE.replace("cin >> a[i]", "cin << a[i]"), 8, "cin va con >>"),
    "cout >>": (BUCLE.replace("cout << s", "cout >> s"), 15, "cout va con <<"),
    "cout de un vector": (BUCLE.replace("cout << s", "cout << a"), 15, "uno a uno"),
    "cin de un vector": (BUCLE.replace("cin >> n;", "vector<int> b(3); cin >> b;"), 5, "uno a uno"),
    # Funciones y tipos
    "max de tres": (BUCLE.replace("s += x;", "s = max(s, x, 1);"), 13, "max({a, b, c})"),
    "max de uno": (BUCLE.replace("s += x;", "s = max(s);"), 13, "necesita dos valores"),
    "le falta un argumento": ("int f(int a, int b) { return a + b; }\nint main() {\n    cout << f(3);\n}\n", 5, "espera 2 y hay 1"),
    "otro tipo de argumento": ("int f(vector<int> a, int b) { return a[b]; }\nint main() {\n    cout << f(3, 4);\n}\n", 5, "el primer argumento de «f» tiene que ser «vector<int>», y es «int»"),
    "una referencia": ("void f(int& a) { a++; }\nint main() {\n    f(3);\n}\n", 5, "tiene que ser una variable"),
    "dos veces la misma": (BUCLE.replace("int s = 0;", "int n = 0; int s = 0;"), 11, "ya está en la línea 4"),
    "= con textos en un if": ("int main() {\n    string s = \"a\";\n    if (s = \"b\") cout << 1;\n}\n", 5, "¿era ==?"),
    "= con iteradores en un if": ("int main() {\n    set<int> s;\n    auto it = s.begin();\n    if (it = s.end()) cout << 1;\n}\n", 6, "¿era ==?"),
    "una constante sin valor": ("int main() {\n    const int n;\n    cin >> n;\n}\n", 4, "hay que darle su valor"),
    "el tipo de verdad": ("int main() {\n    vector<vector<int>> a(3);\n    for (int& x : a) x = 1;\n}\n", 5, "aquí hace falta un «int», y esto es un «vector<int>»"),
    "int s += 3": ("int main() {\n    int s += 3;\n    cout << s;\n}\n", 4, "su valor se da con «=»"),
    "2x": ("int main() {\n    int x = 3;\n    cout << 2x + 1;\n}\n", 5, "¿falta un «*»"),
    "v() es una función": ("int main() {\n    vector<int> v();\n    v.push_back(2);\n}\n", 5, "le sobran los () al declararla"),
    "recorrer v()": ("int main() {\n    vector<int> v();\n    for (int x : v) cout << x;\n}\n", 5, "le sobran los () al declararla"),
    "v(0) en lugar de v[0]": ("int main() {\n    vector<int> v = {2, 1};\n    cout << v(0);\n}\n", 5, "van corchetes"),
    "un array con un número": ("int main() {\n    int v[3] = 0;\n    cout << v[0];\n}\n", 4, "van entre llaves"),
    "vector.push_back": ("int main() {\n    vector<int> v;\n    vector.push_back(2);\n}\n", 5, "esto es un tipo"),
    "un struct sin nombre": ("struct Nodo { int v; };\nint main() {\n    Nodo p;\n    cin >> Nodo.v;\n}\n", 6, "«Nodo» es un tipo"),
    "for sin tipo": ("int main() {\n    vector<int> v = {2, 1};\n    for (x : v) cout << x;\n}\n", 5, "for (auto x : a)"),
    "una lambda sin nada": ("int main() {\n    vector<int> v = {2, 1};\n    sort(v.begin(), v.end(), [](int a, int b));\n}\n", 5, "le falta lo que hace"),
    "auto sin valor": ("int main() {\n    auto x;\n    cin >> x;\n}\n", 4, "con auto hay que darle un valor"),
    "una referencia a nada": ("int main() {\n    int& x;\n    cin >> x;\n}\n", 4, "hay que decir de qué"),
    "using namespac": ("#include <iostream>\nusing namespac std;\nint main() {\n    cout << 1;\n}\n", 2, "using namespace std;"),
    "un for con auto [a, b] y comas dentro": ("int main() {\n    vector<pair<int, int>> v(2);\n    int fin;\n    for (auto& [a, b] : v) cin >> a >> b, fin = ;\n    cout << fin;\n}\n", 6, "falta una expresión"),
    "falta el { de una lista": ("int main() {\n    vector<int> a = 1, 2};\n    for (int x : a) {\n        cout << x;\n    }\n}\n", 4, "le falta su «{» delante"),
    "cuelga un <<": ("int main() {\n    int n = 3;\n    cout << n << \" \" <<\n    for (int i = 0; i < n; i++) cout << i;\n}\n", 5, "le falta algo detrás de «<<»"),
    "un array sin tamaño": ("int main() {\n    int a[];\n    cin >> a[0];\n}\n", 4, "cuántos caben"),
    "devuelve otra cosa": ("vector<int> f() {\n    string s;\n    return s;\n}\nint main() {\n    f();\n}\n", 5, "la función devuelve «vector<int>», y esto es «string»"),
    "auto [a, b] de un número": ("int main() {\n    int x = 3;\n    auto [a, b] = x;\n    cout << a;\n}\n", 5, "reparte una pareja"),
    "cin >> n m": ("int main() {\n    int n, m;\n    cin >> n m;\n}\n", 5, "entre «n» y «m» falta algo: ¿un «>>»?"),
    "cout << texto n": ("int main() {\n    int n = 3;\n    cout << \"son \" n;\n}\n", 5, "¿un «<<»?"),
    "cout texto": ("int main() {\n    cout \"hola\";\n}\n", 4, "¿un «<<»?"),
    "falta un <, y parece otro tipo": ("int main() {\n    int n = 3;\n    for (int i = 0; i n; i++) cout << i;\n}\n", 5, "entre «i» y «n» falta algo"),
    "un if con la i dos veces": (BUCLE.replace("a[i]++;", "if (i i >= n) a[i]++;"), 9, "entre «i» y «i» falta algo"),
    "a[i] b": (BUCLE.replace("a[i]++;", "a[i] = a[i] n;"), 9, "entre «]» y «n» falta algo"),
    "dos variables en una línea": ("int main() {\n    int a = 3 b = 4;\n    cout << a + b;\n}\n", 4, "entre «3» y «b» falta algo"),
    "un for sin int": (BUCLE.replace("for (int i = 0;", "for (i = 0;"), 7, "a «i» le falta el tipo"),
    "recorrer un número": ("int main() {\n    int n = 3;\n    for (int x : n) cout << x;\n}\n", 5, "no se puede recorrer con un for"),
}


# Los que no dejan ni empezar, casi todos por escribir C++ en Python
PYTHON = {
    "llaves": ("x = 3\nif x > 2 {\n    print(x)\n}\n", 2, "no hay llaves"),
    "&&": ("x = 3\nif x > 2 && x < 5:\n    print(x)\n", 2, "&& es and"),
    "||": ("x = 3\nif x > 2 || x < 5:\n    print(x)\n", 2, "|| es or"),
    "!": ("x = 3\nif !x:\n    print(x)\n", 2, "! es not"),
    "i++": ("i = 0\ni++\n", 2, "i += 1"),
    "else if": ("x = 3\nif x > 5:\n    print(1)\nelse if x > 2:\n    print(2)\n", 4, "elif"),
    "el tipo": ("int n = 5\nprint(n)\n", 1, "no se pone el tipo"),
    "for de C++": ("for (int i = 0; i < 3; i++)\n    print(i)\n", 1, "for i in range(n)"),
    "? :": ("x = 3\ny = x > 2 ? 1 : 0\nprint(y)\n", 2, "a if x > 0 else b"),
    "// comentario": ("// hola\nprint(1)\n", 1, "empiezan por #"),
    "=<": ("x = 3\nif x =< 2:\n    print(x)\n", 2, "al revés"),
    "whil": ("x = 3\nwhil x > 2:\n    x -= 1\n", 2, "¿es «while»?"),
    "retur": ("def f():\n    retur 3\nprint(f())\n", 2, "¿es «return»?"),
    "un texto con llaves y admiraciones": ("print('&& || ! {')\nprint(1))\n", 2, "sobra"),
    # Lo que Python llama «invalid syntax», y nada más
    "falta un ) y se queja de la siguiente": ("n = 3\na = list(map(int, input().split())\nfor x in a:\n    print(x)\n", 2, "falta cerrar «(»"),
    "falta un ] y se queja de la siguiente": ("n = 3\ng = [[] for _ in range(n)\ng[0].append(1)\n", 2, "falta cerrar «[»"),
    "falta un } y se queja de la siguiente": ("d = {1: 2, 3: 4\nprint(d)\n", 1, "falta cerrar «{»"),
    "dos sin cerrar": ("n = 3\na = [0] * (n + 1\nb = a[1\nprint(b)\n", 2, "falta cerrar «(»"),
    "falta el :": ("n = 3\nfor i in range(n)\n    print(i)\n", 2, "falta un «:»"),
    "falta el : y sigue": ("n = 3\nwhile n > 2 print(n)\n", 2, "falta un «:»"),
    "falta el in": ("for i range(3):\n    print(i)\n", 1, "al for le falta el in"),
    "falta el in dentro de una lista": ("a = [i for i range(3)]\n", 1, "al for le falta el in"),
    "from es una palabra de Python": ("g = [(1, 2)]\nfor from, to in g:\n    print(to)\n", 2, "«from» es una palabra de Python"),
    "lambda también": ("lambda = 3\n", 1, "«lambda» es una palabra de Python"),
    "in, como parámetro": ("def f(in, out):\n    return out\n", 1, "«in» es una palabra de Python"),
    "una clase con un campo from": ("class E:\n    def __init__(self, u):\n        self.from = u\n", 3, "«from» es una palabra de Python"),
    "else sin if": ("n = 3\nfor i in range(n):\n    if i > 2:\n        print(1)\n        else:\n            print(2)\n", 5, "no tiene su «if»"),
    "elif con algo en medio": ("n = 3\nif n > 2:\n    print(1)\nprint(3)\nelif n > 1:\n    print(2)\n", 5, "no tiene su «if»"),
    "try sin except": ("try:\n    x = 3\nx = 4\n", 3, "su except"),
    "or == 4": ("x = 3\nif x == 3 or == 4:\n    print(x)\n", 2, "otra comparación entera"),
    "un solo = en un if": ("x = 3\nif x = 3:\n    print(x)\n", 2, "Es con =="),
    "= =": ("x = 3\nif x = = 3:\n    print(x)\n", 2, "=="),
    "a medias": ("x = 3\ny = x +\n", 2, "detrás de «+» falta algo"),
    "dos valores seguidos": ("x = 3\nprint(x 5)\n", 2, "entre «x» y «5» falta algo"),
    "2x": ("x = 3\nprint(2x)\n", 2, "esto no es un número"),
    "if sin else, en una línea": ("x = 3\ny = 1 if x > 2\n", 2, "le falta el else"),
    "el else detrás del for": ("x = [i for i in range(3) if i else 0]\n", 1, "va delante del for"),
    "la lista empieza por el for": ("x = [for i in range(3)]\n", 1, "delante del for falta"),
    "parejas sin paréntesis": ("v = [(1, 2)]\nx = [b, a for a, b in v]\n", 2, "van entre paréntesis"),
    "una lambda con return": ("f = lambda x: return x\n", 1, "una lambda no lleva return"),
    "switch": ("x = 3\nswitch x:\n    print(x)\n", 2, "no hay switch"),
    "then": ("x = 3\nif x > 2 then:\n    print(x)\n", 2, "no se pone then"),
    "def sin paréntesis": ("def f:\n    return 1\n", 1, "le faltan los paréntesis"),
    "una clave sin valor": ("d = {1: 2, 3: }\n", 1, "le falta su valor"),
    "dos comas": ("a = [1,, 2]\n", 1, "dos comas"),
    "una f-string sin cerrar la llave": ("x = 3\nprint(f\"{x\")\n", 2, "le falta la que la cierra"),
    "una f-string vacía": ("x = 3\nprint(f\"{}\")\n", 2, "tiene que haber algo"),
    "comillas de Word": ("n = 5\nprint(“hola”, n)\n", 2, "«“» no vale en un programa: aquí se escribe «\"»"),
    "un guion largo": ("n = 5\nprint(n – 1)\n", 2, "aquí se escribe «-»"),
    "un espacio que no lo es": ("n = 5\nif n:\n\u00a0\u00a0print(n)\n", 3, "hay un espacio que no lo es"),
    "comparar al revés no es una flecha": ("a = [1, 2]\na.sort(key=lambda x => x)\n", 2, "al revés"),
}
# Los que fallan al ejecutarse: (programa, entrada, línea, algo de lo que dice)
PYTHON_AL_EJECUTAR = {
    "a(i) en lugar de a[i]": ("a = [1, 2]\nprint(a(0))\n", "", 2, "a[…] lleva corchetes"),
    "una variable que tapa a max": ("max = 3\nprint(max(1, 2))\n", "", 2, ""),
    "una lista que se llama list": ("list = [1]\nprint(list((1, 2)))\n", "", 2, "tapa a la función"),
    "map sin split": ("a = list(map(int, input()))\n", "1 2\n", 1, "map(int, input().split())"),
    "map al revés": ("a = list(map(input().split(), int))\n", "1 2\n", 1, "En map() va delante"),
    "input sin paréntesis": ("n = int(input)\n", "1\n", 1, "a input le faltan los paréntesis"),
    "input.split()": ("a = input.split()\n", "1\n", 1, "input().split"),
    "split sin paréntesis": ("a, b = map(int, input().split)\n", "1 2\n", 1, "a split le faltan los paréntesis"),
    "max de un número": ("a = 3\nprint(max(a))\n", "", 2, "necesita dos números, o una lista"),
    "deque sin crear": ("from collections import deque\nq = deque\nq.append((1, 2))\n", "", 3, "deque()"),
    "comparar con un map": ("n = map(int, input().split())\nif n > 2:\n    print(n)\n", "3\n", 2, "int(input())"),
    "lista por un texto": ("n = input()\na = [0] * n\n", "3\n", 2, "¿falta un int()?"),
    "lista por un decimal": ("n = 5 / 2\na = [0] * n\n", "", 2, "¿/ en lugar de //?"),
    "print(*n)": ("n = 5\nprint(*n)\n", "", 2, "reparte lo que hay en una lista"),
    "append de dos cosas": ("a = []\na.append(1, 2)\n", "", 2, "append() espera 1 y recibe 2"),
    "sort(reverse)": ("a = [2, 1]\na.sort(reverse)\n", "", 2, "reverse=True"),
    "% con un texto": ("n = input()\nprint(n % 2)\n", "3\n", 2, "¿falta un int()?"),
    "** con un texto": ("n = input()\nprint(n ** 2)\n", "3\n", 2, "no se puede hacer ** con un texto y un entero"),
    "keys()[0]": ("d = {1: 2}\nprint(d.keys()[0])\n", "", 2, "list(…)"),
    "un set con [ ]": ("s = {1, 2}\nprint(s[0])\n", "", 2, "no tiene orden"),
    "pop de un set vacío": ("s = set()\ns.pop()\n", "", 2, "está vacío"),
    "comparar dos objetos": ("class N:\n    pass\nprint(sorted([N(), N()]))\n", "", 3, "__lt__"),
    "ord de una palabra": ("print(ord('ab'))\n", "", 1, "una sola letra"),
    "heapq en una deque": ("import heapq\nfrom collections import deque\nheapq.heappush(deque(), 1)\n", "", 3, "trabaja sobre una lista"),
    "defaultdict(0)": ("from collections import defaultdict\nd = defaultdict(0)\n", "", 2, "defaultdict(int)"),
    "int de un decimal": ("print(int('3.5'))\n", "", 1, "float()"),
    "repartir un entero": ("for a, b in [1, 2]:\n    print(a)\n", "", 1, "repartir entre varias variables"),
    "print con un argumento que no tiene": ("print(1, spe='')\n", "", 1, "print() no tiene ningún «spe»"),
    "readlin": ("import sys\nn = sys.stdin.readlin()\n", "3\n", 2, "sys.stdin no tiene «readlin»: ¿querías decir «readline»?"),
    "sin inverso": ("print(pow(2, -1, 4))\n", "", 1, "no tiene inverso"),
    "un raise sin nada": ("raise ValueError\n", "", 1, "el programa lanza un ValueError"),
}


class ErroresDePython(unittest.TestCase):
    def test_al_escribir(self):
        for n, (codigo, linea, dice) in PYTHON.items():
            with self.subTest(n):
                with self.assertRaises(NoCompila) as c:
                    trazar("python", codigo)
                self.assertEqual(c.exception.linea, linea)
                self.assertIn(dice, c.exception.mensaje)

    def test_al_ejecutar(self):
        for n, (codigo, entrada, linea, dice) in PYTHON_AL_EJECUTAR.items():
            with self.subTest(n):
                e = trazar("python", codigo, entrada)["error"]
                self.assertEqual(e["linea"], linea)
                self.assertIn(dice, e["mensaje"])


@unittest.skipIf(falta(), "hacen falta libclang y un compilador de C++")
class Errores(unittest.TestCase):
    def test_en_su_linea_y_en_castellano(self):
        from cpp.motor import Motor
        inst = Motor().inst
        for n, (codigo, linea, dice) in CASOS.items():
            codigo = codigo if codigo.startswith("#include") else H + codigo
            with self.subTest(n):
                with self.assertRaises(ErrorDeCompilacion) as c:
                    inst.analizar(codigo)
                donde, mensaje = explica(c.exception, codigo)
                self.assertIn(dice, mensaje)
                self.assertEqual(donde, linea, mensaje)

    def test_las_llaves_bien_puestas_no_estorban(self):
        """Con llaves en su propia línea, lambdas dentro de sort y listas entre llaves, el fallo sigue siendo el que es."""
        from cpp.motor import Motor
        codigo = H + ("int main()\n{\n    vector<int> a = {3, 1};\n    sort(a.begin(), a.end(), [&](int x, int y)\n    {\n        return x > y;\n    });\n    for (int x : {1, 2})\n        a.push_back({x});\n"
                      "    if (a[0] == 3) { cout << 1; } else { cout << 2; }\n    cout << b;\n}\n")
        with self.assertRaises(ErrorDeCompilacion) as c:
            Motor().inst.analizar(codigo)
        self.assertEqual(explica(c.exception, codigo), (13, "no se ha declarado «b»"))


if __name__ == "__main__":
    unittest.main()
