"""Por qué no compila un programa de C++: que lo diga en castellano, en la línea en la que está el fallo y no donde se da cuenta el compilador.
Cada caso es (programa, línea, algo de lo que dice)."""
import unittest

from cpp import ErrorDeCompilacion, explica, falta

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
    "una constante sin valor": ("int main() {\n    const int n;\n    cin >> n;\n}\n", 4, "hay que darle su valor"),
    "el tipo de verdad": ("int main() {\n    vector<vector<int>> a(3);\n    for (int& x : a) x = 1;\n}\n", 5, "aquí hace falta un «int», y esto es un «vector<int>»"),
    "recorrer un número": ("int main() {\n    int n = 3;\n    for (int x : n) cout << x;\n}\n", 5, "no se puede recorrer con un for"),
}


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
