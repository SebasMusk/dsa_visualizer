"""errores.py — por qué no compila un programa de C++, en castellano.

El compilador dice dónde se ha dado cuenta, que no siempre es donde está el fallo: si falta una llave, se queja veinte líneas más abajo. Por eso
se mira su mensaje y, cuando ayuda, también el código: qué paréntesis se ha quedado abierto, qué llave no se cierra según la sangría, en qué
otra línea se declaró lo que aquí ya no existe.
"""
from __future__ import annotations

import difflib
import platform
import re
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from lectura import letra_rara

from .arreglos import _TEXTO

# Se prueba en orden, con los tipos ya limpios (ver _tipos).
_AL_COMPILAR = [
    (r"(?:use of undeclared identifier|unknown type name|no template named|no member named) '(.+?)'.*; did you mean '(.+?)'", "no conozco «{0}»: ¿querías decir «{1}»?"),
    (r"use of undeclared identifier '(.+?)'", "no se ha declarado «{0}»"),
    (r"expected ';'.*", "falta un «;»"),
    (r"expected '\)'.*", "falta un «)»"),
    (r"expected '\}'.*", "falta una «}}»"),
    (r"expected ',' or '\]'.*|expected variable name or 'this' in lambda capture list", "falta «]»"),
    (r"unexpected type name '(.+?)': expected expression|'(.+?)' does not refer to a value", "«{0}» es un tipo, y aquí hace falta una variable o un valor"),
    (r"expected expression", "aquí falta una expresión"),
    (r"using declaration requires a qualified name", "se escribe: using namespace std;"),
    (r"expected body of lambda expression", "a la lambda le falta lo que hace: [&](int x) {{ … }}"),
    (r"cannot combine with previous '.+?' declaration specifier", "hay dos tipos seguidos: sobra uno, o falta algo entre los dos"),
    (r"range-based for loop requires type for loop variable", "le falta el tipo: for (auto x : a)"),
    (r"an attribute list cannot appear here", "ahí no pueden ir dos corchetes seguidos, «[[»"),
    (r"cannot take the address of an rvalue of type .*", "el & de delante saca la dirección de una variable, y esto no lo es: ¿falta algo antes?"),
    (r"definition of variable with array type needs an explicit size or an initializer", "a un array hay que decirle cuántos caben: int a[100]"),
    (r"^expected a type$", "aquí va un tipo"),
    (r"no viable conversion from returned value of type '(.+?)' to function return type '(.+?)'", "la función devuelve «{1}», y esto es «{0}»"),
    (r"subscript of pointer to function type '.+?'", "esto es una función: si es una variable, le sobran los () al declararla"),
    (r"cannot convert '(.+?)' to '(.+?)' without a conversion operator", "no se puede convertir «{0}» en «{1}»"),
    (r"cannot decompose .*type '(.+?)'.*", "auto [a, b] reparte una pareja, una tupla o un struct, y esto es «{0}»"),
    (r"decomposition declaration cannot be declared with type .*", "esos corchetes solo van con auto: auto [a, b] = …;"),
    (r"type name declared as a reference to a reference", "sobra un &"),
    (r"incompatible .*?conversion (?:assigning to|initializing|returning|passing) '(.+?)' (?:from|with an expression of type|from a function with result type) '(.+?)'.*", "no se puede convertir «{1}» en «{0}»"),
    (r"incompatible pointer types (?:assigning to|initializing) '(.+?)' (?:from|with an expression of type) '(.+?)'.*", "no se puede convertir «{1}» en «{0}»"),
    (r"reference to overloaded function could not be resolved.*", "es una función: le faltan los paréntesis, o sobra"),
    (r"invalid '(.+?)' at end of declaration.*", "al declarar algo, su valor se da con «=», y no con «{0}»"),
    (r"declaration of reference variable '(.+?)' requires an initializer", "«{0}» es una referencia, y hay que decir de qué al declararla: int& {0} = …;"),
    (r"declaration of variable '(.+?)' with deduced type '(.+?)' requires an initializer", "con {1} hay que darle un valor al declararla: {1} {0} = …;"),
    (r"cannot use dot operator on a type", "el punto va detrás de una variable, y esto es un tipo"),
    (r"address of overloaded function '(.+?)' does not match required type.*", "«{0}» es una función: le faltan los paréntesis, con lo que se le da"),
    (r"base of member reference is a function.*", "esto es una función: le faltan los paréntesis; y si es una variable, le sobran los () al declararla"),
    (r"type '(.+?)'.* does not provide a call operator", "«{0}» no es una función: para sacar un elemento van corchetes, a[i], y si era una cuenta falta el operador"),
    (r"'(.+?)' cannot be signed or unsigned", "unsigned solo va con enteros, no con {0}"),
    (r"'(?:long|short|signed|unsigned|long long) (?:type-name|.+?)' is invalid", "ese tipo no existe: long, short y unsigned solo van con int"),
    (r"invalid digit '(.+?)' in (?:decimal|octal|binary) constant|invalid suffix '(.+?)' on (?:integer|floating) constant", "detrás de un número no puede ir una letra: ¿falta un «*», un espacio o un «;»?"),
    (r"implicit conversion from '_Complex .*", "detrás de un número no puede ir una letra: ¿falta un «*», un espacio o un «;»?"),
    (r"template argument for template type parameter must be a type.*", "entre < > va un tipo, como int, y no un valor"),
    (r"decomposition declaration '(.+?)' requires an initializer", "hay que decir de dónde salen: auto {0} = …;"),
    (r"array initializer must be an initializer list.*", "los valores de un array van entre llaves: {{1, 2, 3}}"),
    (r"a space is required between a right angle bracket and an equals sign.*", "falta el nombre, o un espacio, entre > y ="),
    (r"invalid range expression of type '(.+?) \(\)'.*", "esto es una función, y no una lista: si es una variable, le sobran los () al declararla"),
    (r"no (?:member|type|template) named '(.+?)' in namespace '(.+?)'", "en {1} no hay nada que se llame «{0}»: ¿es de un C++ más nuevo que tu compilador?"),
    (r"no member named '(.+?)' in '(.+?)'", "«{1}» no tiene nada que se llame «{0}»"),
    (r"no matching function for call to '(max|min|__gcd|gcd|lcm)'", "«{0}» necesita dos valores del mismo tipo: ¿un int y un long long?"),
    (r"no matching function for call to '(.+?)'", "ninguna versión de «{0}» acepta esos argumentos"),
    (r"no matching member function for call to '(.+?)'", "ninguna versión de «{0}» acepta esos argumentos"),
    (r"no matching function for call to object of type '\(lambda.*", "esa lambda no acepta esos argumentos"),
    (r"no matching constructor for initialization of '(.+?)'", "un «{0}» no se puede crear con eso: ¿es ese el tipo de lo que lleva dentro?"),
    (r"unknown type name '(.+?)'", "no conozco el tipo «{0}»"),
    (r"redefinition of '(.+?)'.*", "«{0}» ya estaba definido"),
    (r"invalid operands to binary expression \('(?:basic_)?ostream\b.*", "detrás de cout <<, una cuenta con <, ==, &, ^ o ? va entre paréntesis: cout << (a < b)"),
    (r"invalid operands to binary expression \('(.+?)' and '(.+?)'\)", "no se puede operar «{0}» con «{1}»"),
    (r"incompatible operand types \('(.+?)' and '(.+?)'\)", "las dos partes del «? :» tienen que ser del mismo tipo, y son «{0}» y «{1}»"),
    (r"function definition is not allowed here", "una función no puede ir dentro de otra: ¿falta una llave de cierre más arriba?"),
    (r"expected \"FILENAME\" or <FILENAME>", "el nombre de la cabecera va entre < > o entre comillas"),
    (r"no template named '(.+?)'|'(.+?)' does not name a template but is followed by template arguments", "no conozco la plantilla «{0}»"),
    (r"no viable constructor or deduction guide for deduction of template arguments of '(.+?)'", "a «{0}» le falta decir de qué tipo es: {0}<int>"),
    (r"cannot form array of deduced class template specialization type", "le falta decir de qué tipo es: vector<int>"),
    (r"call to implicitly-deleted default constructor of '(unordered_\w+)<.*", "«{0}» no sabe hacer el hash de esa clave: usa map o set, o dale una función hash"),
    (r"void function '(.+?)' should not return a value", "«{0}» es void: no puede devolver nada"),
    (r"'(.+?)' is a private member of '(.+?)'", "«{0}» es privado en «{1}»: ponlo en public, o usa struct"),
    (r"use of class template '(.+?)' requires template arguments.*", "a «{0}» le falta decir de qué tipo es: {0}<int>"),
    (r"member reference type '.+?' is not a pointer.*", "«->» es para punteros: aquí va un punto"),
    (r"member reference type '.+?' is a pointer.*", "es un puntero: usa «->» en lugar del punto"),
    (r"member reference base type '(.+?)' is not a structure or union", "«{0}» no tiene nada dentro: ¿sobra el punto?"),
    (r"member initializer '(.+?)' does not name a non-static data member or base class", "aquí dentro no hay ningún campo que se llame «{0}»"),
    (r"reference to non-static member function must be called.*", "le faltan los paréntesis: es una función"),
    (r"too many arguments to function call, expected (?:at most )?(\d+), have (\d+).*", "a la función le sobran argumentos: espera {0} y hay {1}"),
    (r"too few arguments to function call, expected (?:at least )?(\d+), have (\d+).*", "a la función le faltan argumentos: espera {0} y hay {1}"),
    (r"cannot initialize .*of type '(.+?)' with an? .value of type '(.+?)'.*", "no se puede convertir «{1}» en «{0}»"),
    (r"assigning to '(.+?)' from incompatible type '(.+?)'.*", "no se puede convertir «{1}» en «{0}»"),
    (r"expression is not assignable", "a esto no se le puede dar un valor: ¿querías comparar con ==?"),
    (r"cannot assign to .*'(.+?)' with const-qualified type .*", "«{0}» es const: no se puede cambiar"),
    (r"cannot assign to return value because function '(.+?)' returns a const value", "esto no se puede cambiar: solo se puede mirar"),
    (r"default initialization of an object of const type .*", "a una constante hay que darle su valor al crearla: si lo va a leer, sobra el const"),
    (r"no viable overloaded '(.+?)'", "«{0}» no vale con esos tipos"),
    (r"no viable overloaded operator\[\] for type '(.+?)'", "«{0}» no se indexa con eso"),
    (r"indirection requires pointer operand.*", "el * de delante es para punteros e iteradores"),
    (r"call to '(.+?)' is ambiguous", "hay varias versiones de «{0}» que valdrían: convierte los valores al mismo tipo"),
    (r"array type '(.+?)' is not assignable", "un array no se copia con =: usa un vector"),
    (r"excess elements in .*", "hay más valores de los que caben"),
    (r"(?:variable|field) has incomplete type 'void'", "algo de tipo void no puede guardar nada: si es una función, le faltan los paréntesis"),
    (r"variable has incomplete type '(.+?)'", "«{0}» se usa antes de terminar de definirlo"),
    (r"'(break|continue)' statement not in .*", "«{0}» solo vale dentro de un bucle"),
    (r"cannot (in|de)crement value of type '(.+?)'", "«{1}» no admite ++ ni --"),
    (r"constexpr variable '(.+?)' must be initialized by a constant expression", "«{0}» es constexpr: su valor se tiene que saber al compilar"),
    (r"recursive template instantiation exceeded maximum depth.*", "una plantilla se usa a sí misma sin fin"),
    (r"unterminated /\* comment", "falta cerrar un comentario con */"),
    (r"missing terminating (.+?) character|invalid suffix on literal.*", "falta cerrar las comillas"),
    (r"expected namespace name", "falta el nombre del espacio: std"),
    (r"expected member name or ';' after declaration specifiers", "falta el nombre, o un «;»"),
    (r"(?:assigning to|cannot initialize).*'(?:char|const char)'.*'const char\[2\]'|comparison between pointer and integer.*", "una letra va entre comillas simples: 'a'"),
    (r"value of type '(.+?)' is not contextually convertible to 'bool'", "un «{0}» no se puede usar como condición"),
    (r"no viable conversion from '(.+?)' to '(.+?)'", "no se puede convertir «{0}» en «{1}»"),
    (r"non-const lvalue reference to type '(.+?)' cannot bind to a value of unrelated type '(.+?)'", "aquí hace falta un «{0}», y esto es un «{1}»"),
    (r"non-const lvalue reference to type '(.+?)' cannot bind to .*", "aquí hace falta una variable «{0}», porque es una referencia: con const, vale cualquier valor"),
    (r"binding reference of type '(.+?)' to value of type '(.+?)' drops 'const' qualifier", "esto es const, y aquí se podría cambiar: pon const {0}"),
    (r"invalid range expression of type '(.+?)'; no viable '(?:begin|end)' function available", "un «{0}» no se puede recorrer con un for: no es una lista"),
    (r"chosen constructor is explicit in copy-initialization", "así no se puede crear: el tamaño va entre paréntesis, v(n), y entre llaves, lo que lleva dentro"),
    (r"'(.+?)' file not found", "no encuentro la cabecera «{0}»"),
    (r"extraneous closing brace.*", "sobra una «}}»"),
    (r"extraneous '\)' before .*", "sobra un «)», o falta el «(»"),
    (r"'main' must return 'int'|main cannot be declared as global variable", "main se escribe así: int main() {{"),
    (r"expected function body after function declarator|non-member function cannot have '.*' qualifier", "falta la «{{» con la que empieza la función"),
    (r"a type specifier is required for all declarations|expected external declaration|unknown type name|expected unqualified-id|.* outside of a function|expected parameter declarator|non-local lambda expression cannot have a capture-default",
     "esto ha quedado fuera de una función: ¿sobra o falta una llave?"),
    (r"type-id cannot have a name", "ese tipo no existe: ¿está bien escrito?"),
    (r"expected statement", "aquí falta una instrucción: un for o un if no pueden quedarse sin nada debajo"),
    (r"variable '(.+?)' declared with deduced type 'auto' cannot appear in its own initializer", "una lambda guardada en auto no se puede llamar a sí misma: guárdala en un function<…> {0}"),
    (r"non-void function does not return a value.*", "la función puede acabar sin devolver nada"),
    (r"expected '(.+?)'.*", "falta «{0}»"),
    (r"called object type '(.+?)' is not a function.*", "«{0}» no es una función: para sacar un elemento van corchetes, a[i], y si era una cuenta falta el operador"),
    (r"subscripted value is not an array, pointer, or vector", "no se puede usar [ ] aquí: no es una lista"),
    (r"type '(.+?)' does not provide a subscript operator", "«{0}» no se puede indexar con [ ]"),
    (r"variable '(.+?)' cannot be implicitly captured.*", "la lambda no puede usar «{0}»: ponle [&]"),
    (r"reference to '(.+?)' is ambiguous", "«{0}» también existe en std: cámbiale el nombre"),
    (r"cannot jump from switch statement to this case label", "en un case de más arriba se declara una variable, y este se la salta: ponle llaves a aquel, case …: {{ … }}"),
    (r"cannot jump from this goto statement to its label", "ese goto se salta la declaración de una variable: decláralas todas antes"),
    (r"duplicate case value.*", "ese case ya está más arriba"),
    (r"always_inline function '(.+?)' requires target feature '(.+?)'.*", "para usar «{0}» hay que poner arriba del todo #pragma GCC target(\"{1}\")"),
    (r"inlining failed in call to .*?(\w+)\(.*target specific option mismatch", "para usar «{0}» hay que poner arriba del todo un #pragma GCC target con lo que necesita"),
    (r"arithmetic on a pointer to void|invalid argument type '(.+?)' to unary expression", "esa cuenta no se puede hacer con esto"),
]
# Los que saltan dentro de la librería: lo que está mal es con qué se la usa.
_EN_LA_LIBRERIA = [
    (r"_List_iterator|__list_iterator", "sort no vale con una list: usa l.sort()"),
    (r"[Hh]ash", "no se sabe hacer el hash de esa clave: usa map o set, o escribe una función hash"),
    (r"array type '.+?\]' is not assignable", "fill no rellena un array de dos dimensiones de una vez: fila a fila, for (auto& f : dp) fill(begin(f), end(f), 0)"),
    (r"value_type must be the same as the underlying container", "en priority_queue<A, vector<B>, …>, A y B tienen que ser el mismo tipo"),
    (r"invalid operands to binary expression \('(?:const )?(.+?)' and |no match for 'operator<' \(operand types are '(?:const )?(.+?)' and ", "para ordenar «{0}», o guardarlo en un set, un map o una cola de prioridad, hay que definir su operator<"),
    (r"unique_ptr|construct_at|deleted (?:copy )?constructor|use of deleted function", "aquí se copia algo que no se puede copiar, como un unique_ptr: pásalo por referencia o con std::move"),
    (r"does not provide a call operator|must be invocable|(?:cannot be used as|is not) a function", "el comparador tiene que ser un tipo que se pueda llamar, como greater<int>"),
]

# De otros lenguajes, casi siempre de Python.
_DE_OTRO = {"print": "en C++ se escribe con cout << x << \"\\n\";", "println": "en C++ se escribe con cout << x << \"\\n\";", "input": "en C++ se lee con cin >> x;", "len": "en C++, el tamaño de v es v.size()",
            "elif": "en C++ es else if", "elseif": "en C++ es else if, separado", "True": "en C++ es true, en minúsculas", "False": "en C++ es false, en minúsculas", "None": "en C++ es nullptr", "null": "en C++ es nullptr",
            "range": "en C++, for (int i = 0; i < n; i++)", "def": "en C++, delante de la función va lo que devuelve: int f(int x) {", "str": "en C++, to_string(x)", "sorted": "en C++, sort(v.begin(), v.end())",
            "String": "en C++ es string, en minúsculas", "boolean": "en C++ es bool", "pass": "en C++, unas llaves vacías: { }", "append": "en C++, v.push_back(x)", "gets": "gets ya no existe: getline(cin, s)", "itoa": "itoa no es de C++: to_string(x)", "strrev": "strrev no es de C++: reverse(s.begin(), s.end())"}
_MIEMBROS: Dict[str, Dict[str, str]] = {
    "vector": {"push": "push_back(x)", "append": "push_back(x)", "add": "push_back(x)", "pop": "pop_back()", "length": "size()", "len": "size()", "sort": "sort(v.begin(), v.end())", "find": "find(v.begin(), v.end(), x)",
               "count": "count(v.begin(), v.end(), x)", "reverse": "reverse(v.begin(), v.end())", "pop_front": "una deque, que sí tiene pop_front()", "push_front": "una deque, que sí tiene push_front(x)", "top": "back()", "remove": "erase",
               "contains": "count(v.begin(), v.end(), x)", "first": "front()", "last": "back()"},
    "queue": {"push_back": "push(x)", "append": "push(x)", "pop_front": "pop()", "top": "front()", "pop_back": "una deque", "begin": "una deque, que sí se puede recorrer", "clear": "q = {}"},
    "stack": {"push_back": "push(x)", "append": "push(x)", "back": "top()", "front": "top()", "pop_back": "pop()", "clear": "st = {}", "begin": "un vector, que sí se puede recorrer"},
    "priority_queue": {"push_back": "push(x)", "append": "push(x)", "front": "top()", "back": "top()", "begin": "un set, que sí se puede recorrer", "clear": "pq = {}"},
    "set": {"push_back": "insert(x)", "push": "insert(x)", "append": "insert(x)", "add": "insert(x)", "front": "*s.begin()", "back": "*s.rbegin()", "top": "*s.begin()", "pop": "erase(s.begin())", "remove": "erase(x)", "length": "size()"},
    "map": {"push_back": "m[clave] = valor", "push": "m[clave] = valor", "add": "m[clave] = valor", "get": "m[clave]", "put": "m[clave] = valor", "keys": "for (auto& [clave, valor] : m)", "length": "size()", "has": "count(clave)", "remove": "erase(clave)"},
    "string": {"push": "push_back(c)", "add": "s += c", "sort": "sort(s.begin(), s.end())", "charAt": "s[i]", "len": "size()", "split": "un stringstream y >>", "contains": "s.find(x) != string::npos", "reverse": "reverse(s.begin(), s.end())",
               "toUpper": "toupper, letra a letra", "indexOf": "find(x)"},
    "deque": {"push": "push_back(x)", "pop": "pop_front(), o pop_back()", "append": "push_back(x)", "top": "back()"},
    "pair": {"x": "first", "y": "second", "primero": "first", "segundo": "second"},
}
_DE_STD = set("cin cout cerr endl string vector map set unordered_map unordered_set multiset multimap pair queue stack deque priority_queue array tuple bitset list sort max min swap abs make_pair to_string stoi stoll reverse "
              "lower_bound upper_bound accumulate unique fill iota gcd lcm getline setprecision fixed function greater less tie move next_permutation max_element min_element".split())


_PALABRAS = set("alignas alignof and and_eq asm auto bitand bitor bool break case catch char char8_t char16_t char32_t class compl concept const consteval constexpr constinit const_cast continue co_await "
                "co_return co_yield decltype default delete do double dynamic_cast else enum explicit export extern false float for friend goto if inline int long mutable namespace new noexcept not not_eq "
                "nullptr operator or or_eq private protected public register reinterpret_cast requires return short signed sizeof static static_assert static_cast struct switch template this thread_local "
                "throw true try typedef typeid typename union unsigned using virtual void volatile wchar_t while xor xor_eq".split())
_CABECERAS = ("algorithm array bitset cassert cctype chrono climits cmath complex cstdint cstdio cstdlib cstring ctime deque fstream functional iomanip iostream iterator limits list map memory numeric "
              "optional queue random regex set sstream stack string string_view tuple unordered_map unordered_set utility vector bits/stdc++.h").split()
_DE_CONIO = {"getch", "_getch", "getche", "_getche", "kbhit", "_kbhit", "clrscr", "gotoxy", "textcolor", "Sleep"}


def _cabecera(n: str) -> str:
    """#include <n>, y no hay ninguna que se llame así."""
    if n.startswith("atcoder/"):
        return f"«{n}» es de la librería de AtCoder, que no viene con el compilador"
    es = difflib.get_close_matches(n[:-2] if n.endswith(".h") and n[:-2] in _CABECERAS else n, _CABECERAS, 1, .7)
    return f"no encuentro la cabecera «{n}»" + (f": ¿era <{es[0]}>?" if es else "")


def _tipos(mensaje: str) -> str:
    """'value_type' (aka 'std::vector<int>') es, para quien lo escribe, un vector<int>."""
    interno = r"(?:std::)?(?:[\w:<>, ]*::)?(?:value_type|size_type|difference_type|reference|const_reference|mapped_type|key_type|iterator|const_iterator|__\w+)"
    m = re.sub(rf"'(?:const )?{interno}' \(aka '([^']*)'\)", r"'\1'", mensaje)
    m = re.sub(r" \(aka '[^']*'\)", "", m)
    return re.sub(r"\bbasic_string<char>", "string", re.sub(r"\bstd::(?:__1::|__cxx11::)?", "", m))


def en_castellano(mensaje: str, libreria: bool = False, linea: str = "") -> str:
    """`linea`: el código de la línea que no compila."""
    corto = _tipos(mensaje)
    for patron, frase in _EN_LA_LIBRERIA if libreria else _AL_COMPILAR:
        m = re.search(patron, corto if "_iterator" not in patron and "deleted" not in patron else mensaje)
        if m:
            if "operator<" in frase and re.search(r"\b(find|count|unique|remove|equal|search)\s*\(", linea):
                frase = "para buscar un «{0}» hay que definir su operator=="
            return frase.format(*[x for x in m.groups() if x is not None])
    return "la librería no admite lo que se le da aquí: " + mensaje if libreria else mensaje


# ── Mirando el código ─────────────────────────────────────────────────────────
_Pista = Optional[Tuple[int, str]]


class _Codigo:
    def __init__(self, codigo: str) -> None:
        blanco: Callable[["re.Match[str]"], str] = lambda m: re.sub(r"[^\n]", " ", m[0])      # noqa: E731
        self.lineas = codigo.split("\n")
        # Sin comentarios, ni textos, ni #define: las comillas que quedan son las que no tienen pareja.
        self.limpio = re.sub(r"^[ \t]*#(?:[^\n]*\\\n)*[^\n]*", blanco, re.sub(_TEXTO, blanco, codigo, flags=re.S), flags=re.M)
        self.limpias = self.limpio.split("\n")

    def linea(self, n: int) -> str:
        return self.limpias[n - 1] if 0 < n <= len(self.limpias) else ""

    def parentesis(self) -> _Pista:
        """Un ( o un [ que no se cierra, o al revés."""
        cierra, abre = {"(": ")", "[": "]", "{": "}"}, {")": "(", "]": "[", "}": "{"}
        pila: List[Tuple[str, int, bool]] = []                            # (cuál, en qué línea, si es el de un for)
        puntos, n = [0], 1                                                # los ; que lleva cada uno
        for i, c in enumerate(self.limpio):
            if c == "\n":
                n += 1
            elif c in cierra:
                pila.append((c, n, c == "(" and re.search(r"\bfor\s*$", self.limpio[max(0, i - 9):i]) is not None))
                puntos.append(0)
            elif c in abre and (not pila or pila[-1][0] != abre[c]):
                if c == "}" and (not pila or pila[-1][0] == "{"):
                    return None                                           # de las llaves se ocupa la siguiente
                if not pila or pila[-1][0] == "{":
                    return n, f"sobra un «{c}», o falta el «{abre[c]}»"
                return pila[-1][1], f"falta un «{cierra[pila[-1][0]]}»"
            elif c in abre:
                pila.pop()
                puntos.pop()
            elif c == ";" and pila and pila[-1][0] != "{":
                puntos[-1] += 1
                if not pila[-1][2] or puntos[-1] > 2:
                    return pila[-1][1], f"falta un «{cierra[pila[-1][0]]}»"
        return next(((n, f"falta un «{cierra[c]}»") for c, n, _ in pila if c != "{"), None)

    def llaves(self) -> _Pista:
        """Si no hay tantas { como }, la sangría suele decir cuál falta."""
        if self.limpio.count("{") == self.limpio.count("}"):
            return None
        pila: List[Tuple[int, int]] = []                                  # (en qué línea, con qué sangría)
        sobran = self.limpio.count("{") < self.limpio.count("}")
        for n, linea in enumerate(self.limpias, 1):
            l = linea.expandtabs(4)
            sangria = len(l) - len(l.lstrip())
            for j, c in enumerate(l):
                if c == "{":
                    pila.append((n, sangria))
                elif c == "}":
                    if pila and (l[:j].strip(" }") or pila[-1][0] == n or pila[-1][1] == sangria):
                        delante = l[:j].rstrip()
                        if sobran and delante and delante[-1] not in ";{}" and pila[-1][0] < n and re.search(r"(?:\)|\belse|\bdo|^\s*(?:struct|class)\b.*)\s*(?:const\s*)?\{\s*$", self.limpias[pila[-1][0] - 1]):
                            return n, "sobra una «}», o le falta su «{» delante"      # dp[0] = 1, 1};
                        pila.pop()
                        continue
                    if pila and sangria < pila[-1][1]:
                        return pila[-1][0], "la «{» de esta línea no se cierra: falta su «}»"
                    for k in range(n - 1, 0, -1):                         # la cabecera de ese bloque: con su misma sangría, y sin llave
                        a = self.limpias[k - 1].expandtabs(4)
                        if a.strip() and len(a) - len(a.lstrip()) <= sangria:
                            if len(a) - len(a.lstrip()) == sangria and "{" not in a and re.search(r"\)\s*(?:const\s*)?$|^\s*\}?\s*(?:else|do)\s*$|^\s*(?:struct|class)\s+\w+\s*$|\belse\s+if\b.*\)\s*$", a):
                                return k, "a esta línea le falta la «{»"
                            break
                    return n, "sobra una «}»"
        return (pila[-1][0], "la «{» de esta línea no se cierra: falta su «}»") if pila else None

    def donde(self, x: str, linea: int) -> Optional[Tuple[int, bool]]:
        """(en qué otra línea se declara x, si es más abajo)."""
        tipo = r"(?:const\s+)?(?:unsigned\s+)?(?:(?:std::)?(?:vector|map|set|unordered_\w+|multi\w+|pair|queue|stack|deque|priority_queue|array|tuple|function)\s*<[^;=]*>|int|long\s+long|long|ll|double|float|char|bool|string|auto|void|[A-Z]\w*)"
        antes = r"(?:\w+\s*(?:=[^,;()]*|\[[^\]]*\]|\([^()]*\))?\s*,\s*)*"
        p = re.compile(rf"(?<![\w.]){tipo}(?:\s+|\s*[&*]\s*){antes}[&*]?\s*{re.escape(x)}\s*(?:[=;,({{\[:)]|$)|\bauto\s*&?&?\s*\[[^\]]*\b{re.escape(x)}\b[^\]]*\]")
        otras = [n for n, l in enumerate(self.limpias, 1) if n != linea and p.search(l)]
        arriba, abajo = [n for n in otras if n < linea], [n for n in otras if n > linea]
        return (arriba[-1], False) if arriba else (abajo[0], True) if abajo else None

    def seguidos(self, n: int) -> Optional[Tuple[str, str]]:
        """Dos valores uno detrás de otro, sin nada en medio: cin >> n m;"""
        l = self.lineas[n - 1] if self.linea(n).strip() and not self.lineas[n - 1].lstrip().startswith("#") else ""
        p = re.findall(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|[A-Za-z_]\w*|\d(?:[\w.]|'(?=\d))*|\S", re.sub(r"(?<![:\"])//.*", "", l))
        for a, b in zip(p, p[1:]):
            if not re.match(r"[\w\"']", b) or b in _PALABRAS or a[0] in "\"'" and b[0] in "\"'":
                continue
            suyo = a[0].isalpha() and a not in _PALABRAS and (a in ("cin", "cout") or self.donde(a, 0)) and not re.search(rf"\btypedef\b[^;]*\b{a}\s*;|\busing\s+{a}\b", self.limpio)
            if a[0].isdigit() or a[0] in "\"'" or a == "]" or suyo:
                return a, b
        return None


def _sin_declarar(e, c: _Codigo, x: str) -> _Pista:
    """Un nombre que no se conoce: de otro lenguaje, de std, de otro bloque, de más abajo o mal escrito."""
    l = c.linea(e.linea)
    if x in _DE_OTRO:
        return e.linea, f"no existe «{x}»: {_DE_OTRO[x]}"
    if x in _DE_STD and not re.search(r"\busing\s+namespace\s+std\b", c.limpio):
        return e.linea, f"no se ha declarado «{x}»: falta «using namespace std;» arriba, o escribe std::{x}"
    if x in _DE_CONIO and not c.donde(x, 0):
        return e.linea, f"«{x}» solo existe en Windows, y en los jueces no está: quítalo"
    if re.match(r"__m\d+[id]?$|_(?:mm\d*|tzcnt|lzcnt|popcnt\d*|pdep|pext|bzhi|bextr|bls\w+|rdtsc)_?", x):
        if not any(re.match(r"\s*#\s*include\s*<\w*intrin\.h>", t) for t in c.lineas):
            return e.linea, f"para usar «{x}» falta #include <immintrin.h>"
        return e.linea, f"«{x}» solo se puede dibujar si tienes clang 18 o uno más nuevo" if platform.machine().lower() in ("x86_64", "amd64") else f"«{x}» es de los procesadores de Intel y de AMD, y el de este ordenador es otro: aquí no se puede probar"
    if "unknown type name" in e.mensaje and re.search(rf"^\s*{re.escape(x)}\s*(?:<<|>>|=|\[|\.|\(|\+\+|--|[-+*/]=)", l):
        return e.linea, "esto ha quedado fuera de una función: ¿sobra una «}» más arriba?"
    if re.search(rf"\bfor\s*\(\s*{re.escape(x)}\s*=", l) and "unknown type name" not in e.mensaje and not re.search(rf"^\s*\w+(?:\s+\w+)*[\s,*&]{re.escape(x)}\s*[;,=]", "\n".join(c.limpias[:e.linea - 1]), re.M):
        return e.linea, f"a «{x}» le falta el tipo en este for: for (int {x} = …"
    hay = c.donde(x, e.linea)
    if hay:
        n, abajo = hay
        funcion = re.search(rf"\b{re.escape(x)}\s*\(", c.linea(n)) and re.search(rf"\b{re.escape(x)}\s*\(", l)
        if abajo:
            return e.linea, f"«{x}» está más abajo, en la línea {n}: " + ("ponla antes de donde se usa" if funcion else "tiene que ir antes")
        for_ = re.search(rf"\bfor\s*\([^;:]*\b{re.escape(x)}\s*(?:=|:|,|\])", c.linea(n))
        previa = next((k for k in range(n - 1, 0, -1) if c.linea(k).strip()), 0)
        cabecera = re.match(r"\s*\}?\s*(for|while|if|else)\b(?!.*[{;]\s*$)", c.linea(previa)) if previa else None
        if for_:
            return e.linea, f"«{x}» es del for de la línea {n}, y fuera de él no existe: decláralo antes"
        if cabecera and not re.search(r"\{", c.linea(previa)):
            return e.linea, f"«{x}» solo existe en la línea {n}: al {cabecera[1]} de la línea {previa} le faltan las llaves"
        return e.linea, f"«{x}» es de otro bloque: se declara en la línea {n}, y aquí no existe"
    if "did you mean" not in e.mensaje:
        nombres = set(re.findall(r"\b[A-Za-z_]\w{2,}\b", c.limpio)) - {x}
        parecido = [n for n in difflib.get_close_matches(x, sorted(nombres), 3, .75) if c.donde(n, 0)]
        if parecido:
            return e.linea, f"no se ha declarado «{x}»: ¿es «{parecido[0]}»?"
    return None


def _argumentos(l: str, f: str) -> int:
    """Cuántos argumentos se le dan a f en esa línea. -1 si no se la llama."""
    m = re.search(rf"\b{re.escape(f)}\s*(?:<[^()]*>)?\s*\(", l)
    hondo, comas = 0, 0
    for i in range(m.end() if m else 0, len(l) if m else 0):
        if l[i] in ")]}":
            if hondo == 0:
                return comas + 1 if l[m.end():i].strip() else 0           # type: ignore[union-attr]
            hondo -= 1
        hondo += l[i] in "([{"
        comas += l[i] == "," and hondo == 0
    return -1


_ORDEN = ["", "el primer argumento", "el segundo argumento", "el tercer argumento", "el cuarto argumento", "el quinto argumento"]


def _de_una_funcion(e, c: _Codigo, f: str) -> _Pista:
    """Se la llama con lo que no es: cuántos espera, o cuál está mal."""
    n = _argumentos(c.linea(e.linea), f)
    if f in ("max", "min"):
        return (e.linea, f"«{f}» necesita dos valores") if n == 1 else (e.linea, f"«{f}» solo compara dos: para {'tres' if n == 3 else 'varios'}, {f}({{a, b, c}})") if n > 2 else None
    suyas = [t for l, t in e.notas if l]
    if len(suyas) != 1:
        return None
    m = re.search(r"requires (at least |at most )?(\d+|single) arguments?.*, but (\d+|no) (?:was|were|arguments)", suyas[0])
    if m:
        pide, hay = int(m[2]) if m[2] != "single" else 1, int(m[3]) if m[3] != "no" else 0
        return e.linea, f"a «{f}» le {'faltan' if hay < pide else 'sobran'} argumentos: espera {pide} y hay {hay}"
    m = re.search(r"no known conversion from '(.+?)' to '(.+?)' for (\d+)", _tipos(suyas[0]))
    if m and int(m[3]) < len(_ORDEN):
        return e.linea, f"{_ORDEN[int(m[3])]} de «{f}» tiene que ser «{m[2]}», y es «{m[1]}»"
    m = re.search(r"expects an? (?:lvalue|l-value) for (\d+)", suyas[0])
    if m and int(m[1]) < len(_ORDEN):
        return e.linea, f"{_ORDEN[int(m[1])]} de «{f}» tiene que ser una variable, porque lo recibe con &"
    return None


def _por_el_codigo(e, codigo: str) -> _Pista:
    m = re.match(r"'(.+?)' file not found", e.mensaje)
    if m:
        return e.linea, _cabecera(m[1])
    c, m_ = _Codigo(codigo), _tipos(e.mensaje)
    l = c.linea(e.linea)
    if re.search(r"unexpected character|\bstray\b|extended character|not (?:valid|allowed) in an identifier", e.mensaje):
        rara = letra_rara(re.sub(_TEXTO, "", codigo.split("\n")[e.linea - 1]))
        if rara:
            return e.linea, rara
    for n in (e.linea, e.linea - 1):
        if re.search(r"[\"']", re.sub(r"(?<=\d)'(?=\d)", "", c.linea(n))) and "missing terminating" not in e.mensaje:
            return n, "faltan unas comillas"
    if not re.match(r"expected '\(' after", e.mensaje):
        pista = c.parentesis()
        if pista:
            return pista
    pista = c.llaves()
    if pista:
        return pista
    dos = c.seguidos(e.linea) if re.match(r"expected (?:';'|'\)'|'\]'|',')|unknown type name|use of undeclared", e.mensaje) else None
    if dos:
        a, b = (x if len(x) < 25 else x[:20] + "…" + x[:1] for x in dos)
        return e.linea, f"entre «{a}» y «{b}» falta algo: ¿" + ("un operador, o una coma?" if "';'" not in e.mensaje and re.match(r"\s*(?:std::)?c(?:out|err|in)\b", l) else "un «<<»?" if re.match(r"\s*(?:std::)?c(?:out|err)\b", l) else "un «>>»?" if re.match(r"\s*(?:std::)?cin\b", l) else "un operador, una coma o un «;»?")
    f = re.search(r"\bfor\s*\(([^;]*),([^;,]*(?:<=?|>=?|!=)[^;,]*)[;,][^;]*\)", l)
    if f and l.count(";", f.start(), f.end()) < 2 and not re.search(r"(?<!:):(?!:)", l[f.start():f.end()]):      # for (auto& [a, b] : v) no lleva ninguno
        return e.linea, f"en un for, las partes se separan con «;», no con comas: for (…;{f[2]}; …)"
    previa = next((k for k in range(e.linea - 1, 0, -1) if c.linea(k).strip()), 0)
    if e.mensaje == "expected expression" and previa and re.match(r"\s*(?:for|while|if|return|int|long|auto|vector|string|cin|cout|\})", l):
        cuelga = re.search(r"(<<|>>|&&|\|\||[-+*/%=<>&|^,])\s*$", c.linea(previa))
        if cuelga:
            return previa, f"a esta línea le falta algo detrás de «{cuelga[1]}», o le sobra"
    if m_.endswith("to 'bool'") and re.search(r"\b(?:if|while)\s*\([^=!<>]*[^=!<>+*/%&|^-]=(?!=)", l):
        return e.linea, "un solo = guarda en lugar de comparar: ¿era ==?"
    m = re.match(r"(?:use of undeclared identifier|unknown type name|no template named) '(\w+)'", m_)
    if m:
        return _sin_declarar(e, c, m[1])
    m = re.match(r"no member named '(\w+)' in '(?:const )?(\w+)", m_)
    if m:
        t = m[2].replace("unordered_", "").replace("multi", "")
        es = _MIEMBROS.get(t, {}).get(m[1])
        return (e.linea, f"un {m[2]} no tiene {m[1]}: {'usa ' if es.startswith('un') else 'es '}{es}") if es else None
    m = re.match(r"invalid operands to binary expression \('(\w+)(?:<.*>)?' and '(?:const )?(\w+)(.*)'\)", m_)
    if m and m[1] == "istream" and re.search(r"\bcin\s*<<", l):
        return e.linea, "cin va con >>: cin >> x"
    if m and m[1] == "ostream" and re.search(r"\bcout\s*>>", l):
        return e.linea, "cout va con <<: cout << x"
    if m and m[1] in ("istream", "ostream") and m[2] in ("vector", "map", "set", "pair", "array", "queue", "deque", "stack", "tuple", "multiset", "unordered_map", "unordered_set"):
        return e.linea, f"cin no sabe leer un {m[2]} entero: uno a uno, for (auto& x : v) cin >> x;" if m[1] == "istream" else f"cout no sabe escribir un {m[2]} entero" + (": first y second, por separado" if m[2] == "pair" else ": uno a uno, for (auto& x : v) cout << x;")
    m = re.match(r"(?:no matching (?:member )?function for call to|no matching function for call to object of type) '(\w+)", m_)
    if m:
        return _de_una_funcion(e, c, m[1])
    m = re.match(r"redefinition of '(\w+)'", m_)
    if m:
        n = next((n for n, t in e.notas if n and "previous" in t), 0)
        return (e.linea, f"«{m[1]}» ya está en la línea {n}: ¿sobra el tipo, o es otra variable?") if n and n != e.linea else None
    if e.mensaje.startswith("reference to non-static member function must be called"):
        g = re.search(r"\.\s*(\w+)\b(?!\s*\()", l)
        return (e.linea, f"a {g[1]} le faltan los paréntesis: {g[1]}()") if g else None
    return None


def explica(e, codigo: str) -> Tuple[int, str]:
    """(en qué línea, por qué no compila)."""
    n = min(e.linea, codigo.count("\n") + 1)
    linea = codigo.split("\n")[n - 1] if n else ""
    try:
        if e.libreria:
            f = re.search(r"\b(max|min)\s*\(", linea)
            pista = _de_una_funcion(e, _Codigo(codigo), f[1]) if f and re.search(r"is not a function|call operator|invocable", e.mensaje) else None
        else:
            pista = _por_el_codigo(e, codigo)
    except (IndexError, ValueError, re.error):                            # es una ayuda: sin ella queda lo que dice el compilador
        pista = None
    return pista or (n, en_castellano(e.mensaje, e.libreria, linea))
