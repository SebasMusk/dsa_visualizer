"""sintaxis_python.py — por qué no se entiende un programa de Python, en castellano y en la línea en la que está el fallo.

    por_que("invalid syntax", "a = (1 + 2\\nb = 3\\n", 2)  →  (1, "falta cerrar «(»")

Python dice dónde se ha perdido, pero no por qué: casi siempre, «invalid syntax». Y los de antes del 3.10, como el que traen los Mac, ni eso: si falta
un paréntesis, se quejan de la línea siguiente. Por eso se mira el código, pieza a pieza, alrededor de donde se pierde.
"""
from __future__ import annotations

import ast
import difflib
import keyword
import re
import sys
from typing import List, NamedTuple, Optional, Tuple

from lectura import letra_rara

# Lo que Python explica bien, traducido. Se prueba en orden.
_DICE: List[Tuple[str, str]] = [
    (r"expected ':'", "falta un «:»"),
    (r"cannot assign to .*", "a esto no se le puede dar un valor: ¿querías comparar con ==?"),
    (r"Maybe you meant '==' (?:or ':=' )?instead of '='\?|expression cannot contain assignment.*", "¿querías comparar? Es con =="),
    (r"Maybe you meant '!=' instead of '<>'\?", "«<>» no es de Python: se escribe !="),
    (r"Did you mean '(\w+)'\?$", "¿querías decir «{0}»?"),
    (r"'(.)' was never closed", "falta cerrar «{0}»"),
    (r"unmatched '\)'", "sobra «)», o falta «(»"),
    (r"unmatched '\]'", "sobra «]», o falta «[»"),
    (r"unmatched '\}'", "sobra «}}», o falta «{{»"),
    (r"closing parenthesis '(.)' does not match opening parenthesis '(.)'.*", "«{1}» se cierra con «{0}»"),
    (r"unexpected indent", "sobra sangría"),
    (r"expected an indented block after (.+) on line (\d+)", "falta lo que va dentro de la línea {1}, con sangría"),
    (r"unindent does not match any outer indentation level", "la sangría no coincide con ninguna de las de arriba"),
    (r"inconsistent use of tabs and spaces in indentation", "hay tabuladores mezclados con espacios"),
    (r"Missing parentheses in call to '(\w+)'.*", "{0} lleva paréntesis: {0}(…)"),
    (r"unterminated triple-quoted (?:f-)?string literal.*|EOF while scanning triple-quoted string literal", "falta cerrar las comillas triples"),
    (r"unterminated (?:f-)?string literal.*|EOL while scanning string literal|f-string: unterminated string", "falta cerrar las comillas"),
    (r"'return' outside function", "return solo vale dentro de una función"),
    (r"'yield' outside function", "yield solo vale dentro de una función"),
    (r"'(await|async \w+)' outside (?:async )?function", "{0} solo vale dentro de una función async"),
    (r"'(break|continue)' (?:outside|not properly in) loop", "{0} solo vale dentro de un bucle"),
    (r"import \* only allowed at module level", "from … import * solo vale fuera de las funciones"),
    (r"nonlocal declaration not allowed at module level", "nonlocal solo vale en una función que está dentro de otra"),
    (r"'.+' is an illegal expression for augmented assignment", "a esto no se le puede cambiar el valor: +=, -=… van detrás de una variable"),
    (r"cannot delete .*", "eso no se puede borrar: del va con una variable, o con un elemento, del a[i]"),
    (r"leading zeros in decimal integer literals.*", "un entero no puede empezar por 0"),
    (r"invalid digit '(.)' in binary literal", "un número que empieza por 0b solo lleva ceros y unos"),
    (r"invalid digit '(.)' in octal literal", "un número que empieza por 0o solo lleva cifras del 0 al 7"),
    (r"invalid decimal literal|invalid (?:hexadecimal|octal|binary) literal|invalid \w+ literal", "esto no es un número ni un nombre: los nombres no empiezan por una cifra"),
    (r"invalid (?:non-printable )?character .*", "hay un carácter raro, quizá copiado de un PDF o de una web"),
    (r"expected 'except' or 'finally' block", "al try le falta su except"),
    (r"expected 'else' after 'if' expression", "a «a if x else b» le falta el else"),
    (r"expected expression (?:before 'if'|after 'else'), but statement is given", "en «a if x else b» van valores, y no instrucciones"),
    (r"unexpected character after line continuation character", "detrás de una \\ no puede ir nada"),
    (r"positional argument follows keyword argument", "los argumentos con nombre van al final"),
    (r"keyword argument repeated: (\w+)", "«{0}» está dos veces"),
    (r"expected argument value expression", "a un argumento le falta su valor, detrás del ="),
    (r"Generator expression must be parenthesized", "si hay algo más, lo que lleva el for va entre sus propios paréntesis: f((x for x in a), 2)"),
    (r"did you forget parentheses around the comprehension target\?", "si cada elemento son varios valores, van entre paréntesis: [(a, b) for a, b in v]"),
    (r"parameter without a default follows parameter with a default|non-default argument follows default argument", "los parámetros con un valor por defecto van al final"),
    (r"duplicate (?:argument|parameter) '(\w+)' in function definition", "hay dos parámetros que se llaman «{0}»"),
    (r"named (?:arguments|parameters) must follow bare \*", "detrás del * falta algún parámetro"),
    (r"(?:arguments|parameters) cannot follow var-keyword (?:argument|parameter)", "el parámetro con ** va el último"),
    (r"\* (?:argument|parameter) may appear only once", "solo puede haber un parámetro con *"),
    (r"Lambda expression parameters cannot be parenthesized", "los parámetros de una lambda van sin paréntesis: lambda a, b: a + b"),
    (r"(?:Function )?[Pp]arameters cannot be parenthesized", "un parámetro no puede ser una tupla: recíbela entera, y sepárala dentro"),
    (r"expected '\('", "a la función le faltan los paréntesis: def f():"),
    (r"name '(\w+)' is (?:assigned to|used prior to|parameter and) .*nonlocal.*", "«nonlocal {0}» tiene que ir antes de usar {0}"),
    (r"name '(\w+)' is (?:assigned to|used prior to|parameter and) .*global.*", "«global {0}» tiene que ir antes de usar {0}"),
    (r"no binding for nonlocal '(\w+)' found", "nonlocal {0}: ninguna función de fuera tiene esa variable"),
    (r"starred assignment target must be in a list or tuple", "con * delante hace falta algo más: a, *resto = v"),
    (r"(?:multiple|two) starred expressions in assignment", "solo uno puede llevar * delante"),
    (r"(?:Invalid star expression|can(?:no|')t use (?:double )?starred expression here|iterable unpacking cannot be used in comprehension|dict unpacking cannot be used in dict comprehension)", "aquí no puede ir un * delante"),
    (r"expression expected after dictionary key and ':'", "a esa clave le falta su valor: {{clave: valor}}"),
    (r"':' expected after dictionary key", "en un diccionario, cada clave va con su valor: {{clave: valor}}"),
    (r"'in' expected after for-loop variables", "al for le falta el in: for x in …"),
    (r"Expected one or more names after 'import'", "falta decir qué se importa"),
    (r"trailing comma not allowed without surrounding parentheses", "sobra la coma del final"),
    (r"multiple exception types must be parenthesized", "si son varios, van entre paréntesis: except (A, B):"),
    (r"'elif' block follows an 'else' block", "el elif va antes que el else"),
    (r"only single target .* can be annotated|illegal target for annotation", "a esto no se le puede poner un tipo detrás"),
    (r"\(unicode error\).*", "en un texto, una \\ se escribe doble: \\\\"),
    (r"too many statically nested blocks", "hay más de veinte bloques, uno dentro de otro"),
]
_DE_UN_TEXTO: List[Tuple[str, str]] = [                                   # lo que hay entre las llaves de una f-string
    (r"(?:valid expression required before|expecting a valid expression after|empty expression not allowed).*", "entre las llaves de una f-string tiene que haber algo: {{x}}"),
    (r"single '\}' is not allowed", "en una f-string, una llave suelta se escribe doble: }}}}"),
    (r"expression part cannot include a backslash", "entre las llaves de una f-string no puede ir una \\: guárdalo antes en una variable"),
    (r"expecting '\}'|newlines are not allowed.*|expecting '=', or '!', or ':', or '\}'|unmatched.*|closing parenthesis.*", "a una llave de esa f-string le falta la que la cierra"),
    (r"invalid conversion character.*|expecting a valid conversion.*", "en una f-string, detrás del ! solo puede ir s, r o a: ¿sobra?"),
]

_NOMBRE_NO = set(keyword.kwlist) - {"None", "True", "False"}
_CABEZAS = {"for", "while", "if", "elif", "else", "def", "class", "with", "try", "except", "finally"}      # las que acaban en :
_VALEN_MENOS = {"yield", "await", "not", "lambda"}                       # las que pueden ir donde un valor
_PALABRAS = [*(_CABEZAS - {"with", "finally"}), *"return import from break continue global nonlocal lambda yield pass and not in is None True False print".split()]
_OPERADORES = set("+ - * / // % ** << >> & | ^ < > <= >= == != = += -= *= /= //= %= **= &= |= ^= <<= >>= := . , @ ~ -> <>".split())
_PIDEN = _OPERADORES - {","} | {"and", "or", "not", "in", "is", "if", "else", "lambda", "import", "from", "as", "for", "while", "elif", "global", "nonlocal", "del", "def", "class", "with", "assert"}
_NO_EMPIEZAN = _OPERADORES - {"+", "-", "~", "*", "**", "@", "."}        # con estos no puede empezar un valor
_CIERRA = {")": "(", "]": "[", "}": "{"}

_DE_C = [                                                                 # lo que se escribe pensando en C++, y no es Python
    (r"^\s*else\s+if\b", "en Python, else if es elif"),
    (r"^\s*(?:if|while|for|else|elif|def|class)\b.*\{\s*$|^\s*\}", "en Python no hay llaves: la línea acaba en «:», y lo de dentro va con sangría"),
    (r"^\s*for\s*\(.*;.*;|^\s*for\s+\w+\s*=", "en Python, for i in range(n):"),
    (r"^\s*(?:int|long|float|double|string|str|char|bool|auto|var|let|const|vector\s*<.*>)\s+\w+\s*(?:[=;,(]|$)", "en Python no se pone el tipo: n = 5"),
    (r"&&", "en Python, && es and"),
    (r"\|\|", "en Python, || es or"),
    (r"!==|===", "en Python se escribe == o !=, con dos signos"),
    (r"=<(?!<)|(?<![=<>!])=>|=!(?!=)", "se escribe al revés: <=, >=, !="),
    (r"!(?!=)", "en Python, ! es not"),
    (r"\w\s*(?:\+\+|--)\s*(?:$|[;)\]])", "en Python no hay ++ ni --: i += 1"),
    (r"\bcout\s*<<|\bcin\s*>>", "eso es de C++. En Python, print(x), y x = int(input())"),
    (r"^\s*//|/\*", "en Python, los comentarios empiezan por #"),
    (r"^[^{\[]*\?.*:", "en Python, a if x > 0 else b"),
]
_DE_OTRO = {"switch": "en Python no hay switch: if … elif … else", "do": "en Python no hay do…while: while True:, y dentro if …: break", "function": "en Python, una función empieza por def",
            "func": "en Python, una función empieza por def", "fn": "en Python, una función empieza por def", "void": "en Python, una función empieza por def", "elseif": "en Python, elseif es elif",
            "elsif": "en Python, elsif es elif", "foreach": "en Python, for x in …:", "until": "en Python no hay until: while not …:", "catch": "en Python, catch es except", "case": "en Python no hay case: if … elif … else"}


class Pieza(NamedTuple):
    tipo: str              # nombre, palabra, numero, texto, signo
    texto: str
    linea: int
    col: int               # la primera es la 1, como en un SyntaxError


_PIEZA = re.compile(r"""(?P<nada>\\\n|[^\S\n]+|\#[^\n]*)|(?P<fin>\n)
    |(?P<texto>(?:[rbuRBUfF]{1,2})?(?:'''(?:\\.|[^\\])*?'''|\"\"\"(?:\\.|[^\\])*?\"\"\"|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"))
    |(?P<numero>\.?\d(?:(?<=[eE])[-+](?=\d)|\.(?!\.)|\w)*)|(?P<nombre>[^\W\d]\w*)
    |(?P<signo>\*\*=?|//=?|>>=?|<<=?|->|<>|\.\.\.|[-+*/%&|^@=!<>:]=|.)""", re.S | re.X)


def _lineas(codigo: str) -> Tuple[List[List[Pieza]], List[Pieza], List[Pieza]]:
    """(las piezas de cada instrucción, que puede ocupar varias líneas, los paréntesis que se quedan sin cerrar, los que se cierran sin haberse abierto)."""
    salen: List[List[Pieza]] = [[]]
    abiertos: List[Pieza] = []
    sobran: List[Pieza] = []
    n = desde = 0
    for m in _PIEZA.finditer(codigo):
        tipo, texto = str(m.lastgroup), m[0]
        p = Pieza("palabra" if tipo == "nombre" and keyword.iskeyword(texto) else tipo, texto, n + 1, m.start() - desde + 1)
        if texto in ("(", "[", "{"):
            abiertos.append(p)
        elif texto in _CIERRA and abiertos and abiertos[-1].texto == _CIERRA[texto]:
            abiertos.pop()
        elif texto in _CIERRA:
            sobran.append(p)
        if tipo == "fin" and not abiertos and salen[-1]:
            salen.append([])
        elif tipo not in ("fin", "nada"):
            salen[-1].append(p)
        if "\n" in texto:
            n, desde = n + texto.count("\n"), m.start() + texto.rindex("\n") + 1
    return salen, abiertos, sobran


def _valor(p: Pieza, acaba: bool) -> bool:
    """Si ahí puede acabar, o empezar, un valor."""
    return p.tipo in ("nombre", "numero", "texto") or p.texto in ("None", "True", "False") or p.texto in (")", "]", "}") if acaba else \
        p.tipo in ("nombre", "numero", "texto") or p.texto in ("None", "True", "False", "lambda")


def _corto(x: str) -> str:
    return x if len(x) < 25 else x[:20] + "…" + x[:1]


def _fuera(l: List[Pieza], x: str) -> Optional[int]:
    """Dónde está el primer x de la instrucción que no va dentro de unos paréntesis ni es de una lambda."""
    hondo = lambdas = 0
    for k, p in enumerate(l):
        if p.texto == x and not hondo and not lambdas:
            return k
        hondo += (p.texto in ("(", "[", "{")) - (p.texto in _CIERRA)
        lambdas += (p.texto == "lambda") - (p.texto == ":" and not hondo and lambdas > 0)
    return None


def _dentro_de(l: List[Pieza], i: int) -> List[Pieza]:
    """Lo que hay delante de la pieza i, dentro de sus mismos paréntesis (sin entrar en los que ya se han cerrado)."""
    salen: List[Pieza] = []
    cerrados = 0
    for p in reversed(l[:i]):
        if p.texto in _CIERRA:
            cerrados += 1
        elif p.texto in ("(", "[", "{"):
            if not cerrados:
                break
            cerrados -= 1
        elif not cerrados:
            salen.append(p)
    return salen[::-1]


def _seguidos(l: List[Pieza], desde: int, hasta: int) -> str:
    """Dos valores uno detrás de otro, sin nada en medio."""
    for k in range(max(desde, 1), min(len(l), hasta)):
        d, s = l[k - 1], l[k]
        if not _valor(d, True) or not _valor(s, False) or d.tipo == s.tipo == "texto":
            continue
        p = difflib.get_close_matches(d.texto, _PALABRAS, 1, .75) if k == 1 and d.tipo == "nombre" and d.texto not in _PALABRAS else []
        if p:
            return f"no se entiende «{d.texto}»: ¿es «{p[0]}»?"
        if d.texto in ("print", "input", "len", "range") and k == 1:
            return f"{d.texto} lleva paréntesis: {d.texto}(…)"
        if l[0].texto in ("import", "from"):
            return "así no se importa: from math import sqrt, o import math"
        return f"entre «{_corto(d.texto)}» y «{_corto(s.texto)}» falta algo: ¿un operador, o una coma?"
    return ""


def _por_las_piezas(l: List[Pieza], i: int, antes: List[List[Pieza]]) -> str:
    """`l`: la instrucción. `i`: la pieza en la que se ha perdido Python; si es el final, len(l). `antes`: las instrucciones de encima."""
    t = [p.texto for p in l] + [""]
    primera, a, x, luego = t[0], t[i - 1] if i else "", t[i], t[i + 1] if i + 1 < len(t) else ""
    dentro = [p.texto for p in _dentro_de(l, i)]
    # Una palabra de Python donde va un nombre: for from, to in …, lambda = 3, def f(in):
    for k in (i, i - 1):
        if not 0 <= k < len(l) or t[k] not in _NOMBRE_NO or t[k] in ("else", "yield", "await"):
            continue
        d, s = t[k - 1] if k else "", t[k + 1]
        if d in ("def", "class", ".", "as", "global", "nonlocal") or s in ("=", ",", "+=", "-=", "*=", "//=") and (d in ("", ",", "(", "for") or s != "," and d == "=") or s == ")" and d in ("(", ",") \
                or d in ("for", ",") and s == "in" or not d and (s == "[" and t[k] in ("in", "is", "from", "as", "global", "lambda", "class", "def") or s == "." and t[k] != "from"):
            return f"«{t[k]}» es una palabra de Python, y no puede ser un nombre: prueba con {t[k]}_"
    if primera in _DE_OTRO and i <= 2:
        return _DE_OTRO[primera]
    if primera == "match" and sys.version_info < (3, 10) and t[len(l) - 1] == ":":
        return f"match es de Python 3.10, y este es el {sys.version_info[0]}.{sys.version_info[1]}"
    if x == "then":
        return "en Python no se pone then: basta con los «:»"
    if i == 0 and primera in ("else", "elif", "except", "finally"):
        suyo = "try" if primera in ("except", "finally") else "if"
        return f"este «{primera}» no tiene su «{suyo}»: va justo encima, y con la misma sangría"
    de_antes = next((o for o in reversed(antes) if o and l and o[0].col <= l[0].col), None)
    if i == 0 and de_antes and de_antes[0].texto == "try" and de_antes[0].col == l[0].col:
        return f"al try de la línea {de_antes[0].linea} le falta su except"
    if i == 0 and antes and antes[-1] and antes[-1][0].texto == "@" or primera == "@" and i in (0, len(l)):
        return "debajo de un decorador, @…, va una función"
    # Las que acaban en :
    if primera in ("def", "class"):
        if i == 1:
            return "a la función le falta el nombre: def f(x):" if primera == "def" else "a la clase le falta el nombre"
        if primera == "def" and i == 2:
            return "a la función le faltan los paréntesis: def f():"
        if primera == "def" and "(" in t[:i] and i < len(l) and l[i].tipo in ("numero", "texto") and a in ("(", ","):
            return "ahí van los nombres de los parámetros: def f(a, b):"
    ultimo_for = max((k for k, p in enumerate(dentro) if p == "for"), default=-1) if primera != "for" or l[0].texto not in dentro else 0
    if "for" in dentro and ultimo_for >= 0 and "in" not in dentro[ultimo_for:] and x != "in":
        return "al for le falta el in: for x in …"
    if a == "for" and x == "in":
        return "al for le falta la variable: for i in …"
    if x == "else" and "for" in dentro:
        return "«a if x else b» va delante del for: [a if x else b for i in v]"
    if x == "return" and "lambda" in dentro:
        return "una lambda no lleva return: lambda x: x + 1"
    if x in ("==", "!=", "<", ">", "<=", ">=") and a in ("or", "and"):
        return f"detrás de «{a}» va otra comparación entera: x == 3 {a} x == 4"
    if x == "=" and (a == "=" or a in ("==", "!=", "<", ">")):
        return f"se escribe {a if a in ('==', '!=') else '==' if a == '=' else a + '='}, sin nada en medio"
    if x == "=" and (primera in ("if", "elif", "while", "return", "assert") or "if" in dentro or "and" in dentro or "or" in dentro or "not" in dentro):
        return "¿querías comparar? Es con =="
    if primera in ("global", "nonlocal") and x == "=":
        return f"{primera} va solo con el nombre: el valor se le da en otra línea"
    if ":=" in t[:3] and i <= 3 and len(l) > 1 and t[1] == ":=":
        return "aquí va un = solo, sin los dos puntos"
    if primera in _CABEZAS and _fuera(l, ":") is None and (i >= len(l) or i and _valor(l[i - 1], True) or a in ("else", "try", "finally")):
        return "falta un «:»"
    if primera == "from" and "import" not in t:
        return "falta decir qué se importa: from … import …"
    if a == "import" and x in ("", "*"):
        return "así no se importa: from math import *" if x else "falta decir qué se importa"
    # Algo a medias
    if "if" in dentro[1 if primera == "if" and not i == 0 and len(dentro) and dentro[0] == "if" else 0:] and "for" not in dentro and "else" not in dentro and a and i and _valor(l[i - 1], True) and x in ("", ")", "]", "}", ",", "for"):
        return "a «a if x else b» le falta el else"
    abre = next((k for k in range(i - 1, -1, -1) if t[k] in ("(", "[", "{") and sum((q in _CIERRA) - (q in ("(", "[", "{")) for q in t[k:i]) < 0), 0)
    if x == "for" and t[abre] == "[" and abre and _valor(l[abre - 1], True):
        return f"entre «{_corto(t[abre - 1])}» y «[» falta algo: ¿un «=»?"
    if x == "for" and "," in dentro and "for" not in dentro and primera != "for":
        return "si cada elemento son varios valores, van entre paréntesis: [(a, b) for a, b in v]"
    if x in ("}", ",") and ":" in dentro and dentro[-1:] != [":"] and ":" not in dentro[max((k for k, p in enumerate(dentro) if p == ","), default=0):]:
        return "en un diccionario, cada clave va con su valor: {clave: valor}"
    if a == "lambda" and x == "(":
        return "los parámetros de una lambda van sin paréntesis: lambda a, b: a + b"
    if x == "<>":
        return "«<>» no es de Python: se escribe !="
    if x == "for" and a in ("(", "[", "{"):
        return "delante del for falta lo que se guarda: [x for x in …]"
    if x == "if" and a in ("=", "return"):
        return "un if no da un valor. Para elegir entre dos: x = a if … else b"
    if i < len(l) and l[i].tipo == "palabra" and x in _NOMBRE_NO - _VALEN_MENOS and (a in _PIDEN or a in ("(", "[", ",")) and x not in ("in", "is", "and", "or", "else", "if"):
        return f"«{x}» empieza una instrucción, y aquí va un valor"
    if a in _PIDEN and (x in ("", ")", "]", "}", ":", ",") or x in _NO_EMPIEZAN or x in ("and", "or", "in", "is", "else")):
        if not x:
            return f"la línea se queda a medias: detrás de «{a}» falta algo"
        return f"falta la condición, entre «{a}» y «:»" if a in ("if", "elif", "while") and x == ":" else f"falta qué se recorre, detrás de in" if a == "in" and "for" in t[:i] else f"entre «{a}» y «{x}» falta algo"
    if a == ".":
        return "detrás del punto falta un nombre: .append(x), .split()…"
    if x == ".":
        return "delante del punto falta algo: ¿de quién es?"
    if a == "[" and x == "]":
        return "entre los corchetes falta el índice"
    if a in _OPERADORES - {",", ":"} and x in ("*", "**", "@") or a in _PIDEN and x == "if" or a in ("if", "elif", "while", "and", "or", "not", "is") and x == "*":
        return f"entre «{a}» y «{x}» falta algo"
    if a == "not" and i > 1 and _valor(l[i - 2], True):
        return f"entre «{_corto(t[i - 2])}» y «not» falta algo: ¿un and, o un or?"
    if a == x and l[i].tipo == "palabra" or a == x == ":":
        return f"«{x}» está dos veces"
    if x == "," and primera in ("if", "elif", "while"):
        return "ahí no va una coma: ¿un and, o un or?"
    if x == "if" and a in ("(", "[", ","):
        return "delante del if falta lo que se da si se cumple: a if x else b"
    if x == ":" and a in ("{", ",") and "{" in t[:i]:
        return "delante de «:» falta la clave: {clave: valor}"
    if x == ":" and (a == "(" or _fuera(l, ":") == i and primera not in _CABEZAS and i < len(l) - 1):
        return "ahí no van los «:»"
    if x in _CABEZAS | {"return", "import", "break", "continue", "pass"} and x not in ("else", "for", "if") and _valor(l[i - 1], True) and i:
        return f"«{x}» va al principio de la línea"
    if x == "," and a == ",":
        return "hay dos comas seguidas"
    if x == "," and a in ("(", "[", "{"):
        return f"sobra la coma de detrás de «{a}»"
    if a == ":" and x == "}":
        return "a esa clave le falta su valor: {clave: valor}"
    dos = _seguidos(l, i, i + 8)
    if dos:
        return dos
    if i < len(l) and l[i].tipo == "numero" and re.search(r"[^\W\d]", x) and not re.match(r"0[xXbBoO]|[\d._]+[eE][-+]?\d+$|[\d._]*[jJ]$", x):
        return "esto no es un número ni un nombre: los nombres no empiezan por una cifra, y para multiplicar hace falta el *"
    if x in ("$", "?", "`", "!", "¿", "¡"):
        return f"«{x}» no es de Python"
    if x and x in _NO_EMPIEZAN and a in ("(", "[", "{", "", ",", "return", "yield"):
        return f"delante de «{x}» falta algo"
    if t[len(l) - 1] == ":" and _fuera(l, ":") == len(l) - 1 and primera not in _CABEZAS:
        return _seguidos(l, 1, len(l)) or "la línea acaba en «:», y no empieza por if, for, while ni def"
    return _seguidos(l, 1, len(l)) if i == len(l) or x == "=" else ""           # antes de Python 3.10, a veces no se da cuenta hasta el final de la línea


def _columna(codigo: str, linea: int) -> int:
    """En qué columna de esa línea se pierde Python: hay que volver a preguntárselo. 0 si no se sabe."""
    try:
        ast.parse(codigo)
    except SyntaxError as e:
        return (e.offset or 0) if e.lineno == linea else 0
    except (ValueError, RecursionError, MemoryError):
        pass
    return 0


def sin_textos(linea: str) -> str:
    return re.sub(r"#.*", "", re.sub(r"\"[^\"\n]*\"|'[^'\n]*'", lambda m: m[0][0] + "_" * (len(m[0]) - 2) + m[0][0], linea)).rstrip()


def por_que(mensaje: str, codigo: str, linea: Optional[int]) -> Tuple[int, str]:
    """(en qué línea, qué pasa). `mensaje` y `linea`: los del SyntaxError."""
    if not linea:
        return 0, _traduce(mensaje)
    lineas = codigo.split("\n")
    esta = sin_textos(lineas[linea - 1]) if linea <= len(lineas) else ""
    if re.match(r"invalid (?:non-printable )?character", mensaje) and letra_rara(esta):
        return linea, letra_rara(esta)
    if not re.search(r"indent|string literal|outside|global|nonlocal|leading zeros|f-string|was never closed|unmatched|does not match", mensaje):
        dice = next((frase for patron, frase in _DE_C if re.search(patron, esta)), "")
        if dice:
            return linea, dice
    if re.search(r"expected an indented block$", mensaje):               # antes de Python 3.10 no dice de cuál
        encima = next((n for n in range(min(linea, len(lineas) + 1) - 1, 0, -1) if lineas[n - 1].split("#")[0].strip()), 0)
        encima = linea if linea <= len(lineas) and esta.endswith(":") and not any(x.strip() for x in lineas[linea:]) else encima
        return linea, f"falta lo que va dentro de la línea {encima}, con sangría" if encima else "falta lo que va dentro, con sangría"
    instrucciones, abiertos, sobran = _lineas(codigo)
    if re.search(r"cannot contain assignment|must be parenthesized|follows keyword|cannot assign|illegal expression", mensaje) and any(p.linea < linea for p in abiertos):
        mensaje = "invalid syntax"                                       # se ha comido las líneas de debajo, y se queja de ellas
    if not re.match(r"invalid syntax(?:\. Perhaps you forgot a comma\?)?$|unexpected EOF while parsing", mensaje):
        suya = next((l for l in instrucciones if l and l[0].linea <= linea <= l[-1].linea), [])
        dos = _seguidos(suya, 1, len(suya)) if "Maybe you meant '=='" in mensaje and suya[:1] and suya[0].texto not in ("if", "elif", "while", "assert") else ""
        return linea, dos or _traduce(mensaje, lineas[linea - 1] if linea <= len(lineas) else "")
    col = _columna(codigo, linea)
    sin_cerrar = [p for p in abiertos if p.linea < linea or p.linea == linea and (not col or p.col <= col)]
    if sin_cerrar:
        return sin_cerrar[-1].linea, f"falta cerrar «{sin_cerrar[-1].texto}»"
    if any(p.linea == linea for p in sobran):
        suelto = next(p.texto for p in sobran if p.linea == linea)
        return linea, f"sobra «{suelto}», o falta «{_CIERRA[suelto]}»"
    for n, l in enumerate(instrucciones):
        if l and l[0].linea <= linea <= l[-1].linea:
            i = next((k for k, p in enumerate(l) if (p.linea, p.col + len(p.texto)) > (linea, col)), len(l))
            if i < len(l) and l[i].tipo == "texto" and re.match("[rR]?[fF]", l[i].texto) and (l[i].linea, l[i].col) < (linea, col):
                return linea, _traduce("f-string")
            dice = _por_las_piezas(l, i, instrucciones[:n])
            if dice:
                return linea, dice
            if i < len(l) and "comma" not in mensaje:
                return linea, f"esto no está bien escrito: se deja de entender en «{_corto(l[i].texto)}»"
    if "EOF" in mensaje:
        for n, l in enumerate(instrucciones):
            if l and l[0].texto == "try" and not any(o and o[0].col == l[0].col and o[0].texto in ("except", "finally") for o in instrucciones[n + 1:]):
                return l[0].linea, "al try le falta su except"
        return linea, "el programa se acaba a medias"
    return linea, "¿falta una coma?" if "comma" in mensaje else "esto no está bien escrito"


def _traduce(mensaje: str, linea: str = "") -> str:
    if mensaje.startswith("f-string") and "string literal" not in mensaje:
        if sys.version_info < (3, 12) and re.search(r"\b[rR]?[fF][rR]?(['\"])(?:(?!\1).)*\{(?:(?!\1)[^}])*\1.*\1.*\}", linea):
            return "dentro de una f-string no pueden ir las mismas comillas que la rodean, salvo en Python 3.12 o uno más nuevo: usa las otras"
        dice = next((frase for patron, frase in _DE_UN_TEXTO if re.search(patron, mensaje)), "lo que hay entre las llaves de esa f-string no está bien escrito")
        return dice.format()
    for patron, frase in _DICE:
        m = re.search(patron, mensaje)
        if m:
            return frase.format(*(g for g in m.groups() if g is not None))
    return mensaje
