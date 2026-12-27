"""errores_python.py — los errores de Python, explicados en castellano: qué ha pasado y, si se puede, qué hacer.

    explica("IndexError", "list index out of range")  →  "índice fuera de la lista"

Lo que no se conoce se queda como lo dice Python. El mensaje original se guarda aparte: es el que hay que buscar en internet.
"""
from __future__ import annotations

import difflib
import re
import sys
from collections import Counter, defaultdict, deque
from typing import Iterable, List, Tuple

TIPOS = {"int": "un entero", "float": "un número con decimales", "str": "un texto", "list": "una lista", "tuple": "una tupla", "dict": "un diccionario", "set": "un set", "NoneType": "None",
         "bool": "un booleano", "map": "un map", "range": "un range", "function": "una función", "builtin_function_or_method": "una función", "deque": "una deque", "generator": "un generador",
         "zip": "un zip", "filter": "un filter", "bytes": "bytes", "type": "una clase", "method": "un método", "defaultdict": "un diccionario", "Counter": "un Counter"}
_T = r"'?([\w.]+)'?"

# De lo que falta importar cuando un nombre no existe.
IMPORTA = {**{k: f"import {k}" for k in ("math", "sys", "heapq", "bisect", "collections", "itertools", "functools", "random", "string", "operator", "copy")},
           **{k: f"from collections import {k}" for k in ("deque", "defaultdict", "Counter", "OrderedDict", "namedtuple")}, **{k: f"from heapq import {k}" for k in ("heappush", "heappop", "heapify", "heappushpop", "heapreplace")},
           **{k: f"from functools import {k}" for k in ("lru_cache", "cache", "reduce", "cmp_to_key")}, **{k: f"from math import {k}" for k in ("gcd", "sqrt", "ceil", "floor", "inf", "log", "log2", "comb", "factorial", "isqrt", "lcm", "pi")},
           **{k: f"from itertools import {k}" for k in ("permutations", "combinations", "product", "accumulate", "groupby")}, **{k: f"from bisect import {k}" for k in ("bisect_left", "bisect_right", "insort")}, "dataclass": "from dataclasses import dataclass"}
# Lo que se escribe pensando en otro lenguaje.
OTRO = {("list", "add"): "append", ("list", "push"): "append", ("list", "push_back"): "append", ("list", "pop_back"): "pop", ("list", "size"): "len(…)", ("list", "length"): "len(…)", ("list", "len"): "len(…)", ("str", "length"): "len(…)", ("str", "size"): "len(…)",
        ("str", "append"): "+=", ("str", "push_back"): "+=", ("set", "append"): "add", ("set", "insert"): "add", ("set", "push"): "add", ("deque", "push"): "append", ("deque", "add"): "append", ("deque", "push_back"): "append", ("deque", "push_front"): "appendleft", ("deque", "pop_front"): "popleft",
        ("dict", "has_key"): "in", ("dict", "add"): "d[clave] = valor", ("dict", "append"): "d[clave] = valor", ("dict", "find"): "in", ("tuple", "append"): "una lista", ("list", "find"): "index", ("list", "contains"): "in", ("list", "sorted"): "sort", ("map", "append"): "list(map(…))", ("map", "sort"): "list(map(…))",
        ("tuple", "sort"): "sorted(…)", ("str", "sort"): "sorted(…)", ("set", "sort"): "sorted(…)", ("dict", "sort"): "sorted(…)", ("deque", "sort"): "sorted(…)", ("tuple", "add"): "una lista", ("list", "popleft"): "una deque", ("list", "appendleft"): "una deque",
        ("list", "join"): "' '.join(…)", ("list", "front"): "[0]", ("deque", "front"): "[0]", ("list", "back"): "[-1]", ("deque", "back"): "[-1]", ("list", "erase"): "pop", ("dict", "erase"): "pop", ("set", "erase"): "discard", ("list", "empty"): "not", ("deque", "empty"): "not", ("set", "empty"): "not",
        ("dict", "empty"): "not", ("deque", "pop_back"): "pop", ("deque", "size"): "len(…)", ("set", "size"): "len(…)", ("dict", "size"): "len(…)", ("deque", "length"): "len(…)", ("set", "length"): "len(…)", ("dict", "contains"): "in", ("set", "contains"): "in", ("set", "find"): "in",
        ("set", "count"): "in", ("dict", "count"): "in", ("set", "push_back"): "add", ("dict", "insert"): "d[clave] = valor", ("dict", "iteritems"): "items", ("str", "contains"): "in"}
OTRO_NOMBRE = {"true": "True", "false": "False", "null": "None", "NULL": "None", "nullptr": "None", "nil": "None", "length": "len", "lenght": "len", "size": "len", "xrange": "range", "raw_input": "input", "printf": "print", "println": "print", "cout": "print", "to_string": "str", "sort": "sorted"}
FUNCIONES = set("abs all any bin bool chr dict divmod enumerate filter float frozenset input int isinstance iter len list map max min next ord pow print range repr reversed round set sorted str sum tuple type zip True False None".split())
_DE = {"list": list, "dict": dict, "set": set, "str": str, "tuple": tuple, "int": int, "float": float, "deque": deque, "defaultdict": defaultdict, "Counter": Counter}


def _tipo(t: str) -> str:
    return TIPOS.get(t, f"un {t}")


_ERRORES: List[Tuple[str, str]] = [
    (r"list assignment index out of range", "no se puede poner nada fuera de la lista: para añadir, append"),
    (r"(string|tuple|list|bytes|range object|array) index out of range", "índice fuera de rango"),
    (r"^index out of range$", "no se puede sacar nada: el montículo está vacío"),
    (r"pop from (?:an )?empty (list|deque|set)", "no se puede sacar nada: está vacía"),
    (r"pop index out of range", "pop() de una posición que no existe"),
    (r"(?:integer )?(?:division|modulo) (?:or modulo )?by zero|float (?:floor )?division by zero|(?:integer|float) modulo(?: by zero)?", "división entre cero"),
    (r"cannot access local variable '(\w+)'|local variable '(\w+)' referenced before assignment", "«{0}» se usa antes de darle un valor en esta función: ¿falta «global {0}» o «nonlocal {0}»?"),
    (r"can only concatenate str \(not \"(\w+)\"\) to str", "no se puede unir un texto con {t0}: usa str(…)"),
    (r"can only concatenate (\w+) \(not \"(\w+)\"\) to \w+", "no se puede unir {t0} con {t1}"),
    (r"unsupported operand type\(s\) for (\S+?):? '(\w+)' and '(\w+)'", "no se puede hacer {0} con {t1} y {t2}"),
    (r"'(\S+)' not supported between instances of '(\w+)' and '(\w+)'", "no se puede comparar {t1} con {t2}"),
    (r"bad operand type for unary (\S+): '(\w+)'", "no se le puede poner {0} delante a {t1}"),
    (r"list indices must be integers or slices, not float|slice indices must be integers.*|'float' object cannot be interpreted as an integer", "aquí hace falta un entero, y es un número con decimales: ¿/ en lugar de //?"),
    (r"(?:list|tuple|string) indices must be integers(?: or slices)?, not '?(\w+)'?", "el índice tiene que ser un entero, y es {t0}"),
    (r"'(\w+)' object cannot be interpreted as an integer", "aquí hace falta un entero, y es {t0}"),
    (r"'NoneType' object is not (?:subscriptable|iterable|callable)", "es None: ¿la función no devuelve nada? (a.sort() tampoco)"),
    (r"'(\w+)' object is not callable", "{t0} no se puede llamar: ¿hay una variable con el nombre de una función?"),
    (r"'int' object is not iterable", "un entero no se puede recorrer: ¿range(…)?"),
    (r"'(?:type|builtin_function_or_method|function)' object is not iterable", "una función no se puede recorrer. En map() va delante: map(int, input().split())"),
    (r"'(\w+)' object is not iterable|cannot unpack non-iterable (\w+) object", "{t0} no se puede recorrer"),
    (r"'(\w+)' object is not subscriptable", "{t0} no se indexa con [ ]"),
    (r"'str' object does not support item assignment", "un texto no se puede cambiar por dentro: pásalo a lista con list(…)"),
    (r"'(\w+)' object does not support item (?:assignment|deletion)", "{t0} no se puede cambiar por dentro"),
    (r"argument of type '(\w+)' is not (?:iterable|a container or iterable)", "no se puede buscar con «in» dentro de {t0}"),
    (r"(?:cannot use '\w+' as a \w+(?: \w+)* \()?unhashable type: '(\w+)'\)?", "{t0} no puede ser clave de un diccionario ni ir en un set: usa una tupla"),
    (r"(\S+)\(\) missing \d+ required (?:positional|keyword-only) arguments?: (.+)", "a {0}() le falta {1}"),
    (r"(\S+)\(\) takes (\d+) positional arguments? but (\d+) (?:was|were) given", "{0}() espera {1} y recibe {2}"),
    (r"(\S+)\(\) takes from (\d+) to (\d+) positional arguments but (\d+) were given", "{0}() espera de {1} a {2} y recibe {3}"),
    (r"(\S+)\(\) got an unexpected keyword argument '(\w+)'.*", "{0}() no tiene ningún «{1}»"),
    (r"object of type '(\w+)' has no len\(\)", "{t0} no tiene largo"),
    (r"int\(\) argument must be .*, not '(\w+)'|float\(\) argument must be .*, not '(\w+)'", "no se puede convertir {t0} en número"),
    (r"(?:invalid literal for int\(\) with base \d+|could not convert string to float): b?'(?:\\[nrt]|\s)*'", "ahí no hay ningún número: es un texto vacío"),
    (r"invalid literal for int\(\) with base \d+: b?'(.*\s.*?)(?:\\n)?'", "int() no puede con '{0}': son varios datos, ¿split()?"),
    (r"invalid literal for int\(\) with base \d+: (.+)", "int() no puede convertir {0} en un entero"),
    (r"could not convert string to float: (.+)", "float() no puede convertir {0} en un número"),
    (r"not enough values to unpack \(expected (?:at least )?(\d+), got (\d+)\)", "se esperaban {0} valores y hay {1}"),
    (r"too many values to unpack \(expected (\d+)(?:, got \d+)?\)", "hay más de {0} valores para repartir"),
    (r"list\.remove\(x\): x not in list|(?:.+ is|x) not in (?:list|deque|tuple)|deque\.remove\(x\): x not in deque|tuple\.index\(x\): x not in tuple|list\.index\(x\): x not in list", "ese valor no está"),
    (r"substring not found", "ese trozo no está en el texto"),
    (r"(max|min)\(\) (?:arg is an empty sequence|iterable argument is empty)", "{0}() de algo vacío"),
    (r"math domain error|expected a (?:nonnegative|positive) input.*", "raíz o logaritmo de un número que no vale"),
    (r"range\(\) arg 3 must not be zero", "el salto de range no puede ser 0"),
    (r"EOF when reading a line", "se ha acabado la entrada: el programa intenta leer más de lo que hay"),
    (r"dictionary changed size during iteration|(?:Set|deque|dictionary keys) (?:changed|mutated) .*during iteration", "se cambia mientras se recorre: recorre una copia, list(…)"),
    (r"cannot convert float infinity to integer", "el infinito no cabe en un entero"),
    (r"cannot convert float NaN to integer", "NaN no es un entero"),
    (r"int too large to convert to float|\(34, .*\)|math range error", "el número es demasiado grande para un float"),
    (r"Exceeds the limit \((\d+)(?: digits)?\) for integer string conversion.*", "Python no escribe enteros de más de {0} cifras. En tu ordenador se le quita el límite con sys.set_int_max_str_digits(0); aquí, de momento, no"),
    (r"can't multiply sequence by non-int of type 'float'", "un texto o una lista solo se repiten un número entero de veces: ¿/ en lugar de //?"),
    (r"can't multiply sequence by non-int of type '(\w+)'", "un texto o una lista se repiten un número de veces, y esto es {t0}: ¿falta un int()?"),
    (r"can only join an iterable", "join() une los textos de una lista"),
    (r"'(\w+)' object is not reversible", "{t0} no se puede recorrer del revés"),
    (r"negative shift count", "no se puede desplazar un número negativo de bits"),
    (r"sequence item (\d+): expected str instance, (\w+) found", "join() solo une textos, y el elemento {0} es {t1}: ¿map(str, …)?"),
    (r"generator already executing", "el generador se llama a sí mismo"),
    (r"generator raised StopIteration", "next() ya no tiene nada más que dar"),
]
_SINTAXIS: List[Tuple[str, str]] = [
    (r"expected ':'", "falta un «:»"),
    (r"Maybe you meant '==' (?:or ':=' )?instead of '='\?", "¿querías comparar? Es con =="),
    (r"Perhaps you forgot a comma\?", "¿falta una coma?"),
    (r"'(.)' was never closed", "falta cerrar «{0}»"),
    (r"unmatched '(.)'", "sobra «{0}»"),
    (r"closing parenthesis '(.)' does not match opening parenthesis '(.)'.*", "«{1}» se cierra con «{0}»"),
    (r"unexpected indent", "sobra sangría"),
    (r"expected an indented block after (.+) on line (\d+)", "falta lo que va dentro de la línea {1}, con sangría"),
    (r"expected an indented block", "falta lo que va dentro, con sangría"),
    (r"unindent does not match any outer indentation level", "la sangría no coincide con ninguna de las de arriba"),
    (r"inconsistent use of tabs and spaces in indentation", "hay tabuladores mezclados con espacios"),
    (r"Missing parentheses in call to '(\w+)'.*", "{0} lleva paréntesis: {0}(…)"),
    (r"unterminated triple-quoted string literal.*|EOF while scanning triple-quoted string literal", "falta cerrar las comillas triples"),
    (r"unterminated (?:f-)?string literal.*|EOL while scanning string literal", "falta cerrar las comillas"),
    (r"'return' outside function", "return solo vale dentro de una función"),
    (r"'yield' outside function", "yield solo vale dentro de una función"),
    (r"'(break|continue)' (?:outside|not properly in) loop", "{0} solo vale dentro de un bucle"),
    (r"cannot assign to (?:function call|expression|comparison|literal|operator|True|False|None|attribute here|subscript here).*", "a esto no se le puede dar un valor: ¿querías comparar con ==?"),
    (r"invalid decimal literal|invalid (?:hexadecimal|octal|binary) literal", "esto no es un número ni un nombre: los nombres no empiezan por una cifra"),
    (r"leading zeros in decimal integer literals.*", "un entero no puede empezar por 0"),
    (r"invalid (?:non-printable )?character .*", "hay un carácter raro, quizá copiado de un PDF o de una web"),
    (r"expected 'except' or 'finally' block", "al try le falta su except"),
    (r"unexpected EOF while parsing", "se acaba a medias: falta cerrar algo"),
    (r"unexpected character after line continuation character", "detrás de una \\ no puede ir nada"),
    (r"positional argument follows keyword argument", "los argumentos con nombre van al final"),
    (r"name '(\w+)' is (?:assigned to|used prior to|parameter and) .*global.*", "«global {0}» tiene que ir antes de usar {0}"),
    (r"no binding for nonlocal '(\w+)' found", "nonlocal {0}: ninguna función de fuera tiene esa variable"),
    (r"^invalid syntax$", "esto no está bien escrito"),
]


def _rellena(frase: str, grupos: Iterable[str]) -> str:
    g = [re.sub(r"(?<!\w)'(\w+)'(?!\w)", r"«\1»", x).replace("» and «", "» y «") if "'" in x and "missing" not in x and frase.startswith("a {0}()") else x for x in grupos if x is not None]
    return frase.format(*g, **{f"t{i}": _tipo(x) for i, x in enumerate(g)})


def _de_la_tabla(mensaje: str) -> str:
    for patron, frase in _ERRORES:
        m = re.search(patron, mensaje)
        if m:
            return _rellena(frase, m.groups())
    return mensaje


def _parecido(n: str, nombres: Iterable[str]) -> str:
    """Si es otro mal escrito, cuál."""
    otros = sorted(x for x in nombres if x != n and not x.startswith("__"))
    p = [x for x in otros if x.lower() == n.lower()] or difflib.get_close_matches(n, otros, 1, .75)
    return f": ¿querías decir «{p[0]}»?" if p else ""


def _de_un_modulo(m: str, k: str) -> str:
    tiene = dir(sys.modules[m]) if m in sys.modules else []
    return f"{m}.{k} no se puede usar aquí" if k in tiene else f"{m} no tiene «{k}»" + _parecido(k, tiene)


_PALABRAS = "while for if elif else return def import from class break continue global nonlocal lambda yield try except pass and not in is None True False print".split()
_COSTUMBRES = [                                                            # lo que se escribe pensando en C++, y no es Python
    (r"^\s*else\s+if\b", "en Python, else if es elif"),
    (r"^\s*(?:if|while|for|else|elif|def|class)\b.*\{\s*$|^\s*\}", "en Python no hay llaves: la línea acaba en «:», y lo de dentro va con sangría"),
    (r"^\s*for\s*\(.*;.*;", "en Python, for i in range(n):"),
    (r"^\s*(?:int|long|float|double|string|str|char|bool|auto|var|let|const|vector\s*<.*>)\s+\w+\s*(?:[=;,(]|$)", "en Python no se pone el tipo: n = 5"),
    (r"&&", "en Python, && es and"),
    (r"\|\|", "en Python, || es or"),
    (r"!(?!=)", "en Python, ! es not"),
    (r"\w\s*(?:\+\+|--)\s*(?:$|[;)\]])", "en Python no hay ++ ni --: i += 1"),
    (r"\bcout\s*<<|\bcin\s*>>", "eso es de C++. En Python, print(x), y x = int(input())"),
    (r"^\s*(?://|/\*)", "en Python, los comentarios empiezan por #"),
    (r"=<|=>|=!", "se escribe al revés: <=, >=, !="),
    (r"\?.*:", "en Python, a if x > 0 else b"),
]


def _sin_textos(linea: str) -> str:
    return re.sub(r"#.*", "", re.sub(r"\"[^\"\n]*\"|'[^'\n]*'", lambda m: m[0][0] + "_" * (len(m[0]) - 2) + m[0][0], linea)).rstrip()


def _mal_escrito(mensaje: str, linea: str) -> str:
    """Python solo dice que no está bien: por la línea se suele ver qué se quería escribir."""
    l = _sin_textos(linea)
    if not l or re.search(r"indent|sangr|string literal|outside|global|nonlocal|leading zeros", mensaje):
        return ""
    for patron, frase in _COSTUMBRES:
        if re.search(patron, l) and not (patron.startswith(r"\?") and "invalid" not in mensaje):
            return frase
    if "expected 'else' after 'if' expression" in mensaje:
        return "a «a if x else b» le falta el else"
    if mensaje in ("invalid syntax", "expected ':'") or mensaje.startswith("invalid syntax. Perhaps"):
        w = re.match(r"\s*([A-Za-z]+)\s+\S", l)
        p = difflib.get_close_matches(w[1], _PALABRAS, 1, .75) if w and w[1] not in _PALABRAS else []
        if p:
            return f"no se entiende «{w[1]}»: ¿es «{p[0]}»?"               # type: ignore[index]
    if mensaje == "invalid syntax":
        abren, cierran = len(re.findall(r"[(\[]", l)), len(re.findall(r"[)\]]", l))
        if abren != cierran:
            return "falta cerrar un paréntesis" if abren > cierran else "sobra un paréntesis, o falta el que lo abre"
    return ""


def _por_la_linea(tipo: str, mensaje: str, linea: str) -> str:
    """Un TypeError dice los tipos, pero no qué se ha escrito mal: la línea sí."""
    l = _sin_textos(linea)
    m = re.match(r"'(\w+)' object is not callable", mensaje)
    if m and m[1] in _DE or m and m[1] == "deque":
        quien = [x for x in re.findall(r"(?<![\w.])([A-Za-z_]\w*)\s*\(", l) if x not in _PALABRAS]
        if len(set(quien) & FUNCIONES) == 1 and len(set(quien) - FUNCIONES) == 0:
            return f"hay una variable que se llama {quien[0]}, y tapa a la función {quien[0]}(): cámbiale el nombre"
        suyas = [x for x in quien if x not in FUNCIONES]
        if len(set(suyas)) == 1:
            return f"«{suyas[0]}» es {_tipo(m[1])}, y no una función: {suyas[0]}[…] lleva corchetes" if m[1] in ("list", "dict", "tuple", "str", "deque", "defaultdict", "Counter") else ""
    m = re.match(r"'(?:builtin_function_or_method|function|method|type)' object has no attribute '(\w+)'", mensaje) or re.match(r"type object '\w+' has no attribute '(\w+)'", mensaje) if tipo == "AttributeError" else None
    q = re.search(rf"\b(\w+)\.{m[1]}\b", l) if m else None
    if q and not q[1][:1].isupper():
        return f"a {q[1]} le faltan los paréntesis: {q[1]}().{m[1]}"        # type: ignore[index]
    if re.search(r"'(?:builtin_function_or_method|function|method)' object is not (?:iterable|subscriptable)|not '(?:builtin_function_or_method|function|method)'", mensaje):
        q = re.search(r"\.(\w+)\b(?!\s*[(.\w])", l) or re.search(r"\b(input)\b(?!\s*\()", l)
        return f"a {q[1]} le faltan los paréntesis: {q[1]}()" if q else ""
    m = re.match(r"descriptor '\w+' (?:for|requires a) '(?:\w+\.)*(\w+)' ", mensaje)
    if m:
        return f"es {_tipo(m[1])} sin crear: le faltan los paréntesis, {m[1]}()"
    m = re.search(r"\b(max|min)\(", l)
    if m and re.match(r"'(?:int|float)' object is not iterable", mensaje):
        return f"{m[1]}() necesita dos números, o una lista"
    if re.match(r"invalid literal for int\(\) with base 10: '\s'", mensaje) and re.search(r"map\(int,\s*(?:input\(\)|[\w.]*readline\(\))\s*\)", l):
        return "sin split(), map va letra a letra: map(int, input().split())"
    if re.search(r"'map'|\bmap\b", mensaje) and tipo == "TypeError":
        return re.sub(r"\.$", "", _de_la_tabla(mensaje)) + ". Un map no es una lista ni un número: list(map(…)), o int(input()) si es uno solo"
    return ""


def explica(tipo: str, mensaje: str, nombres: Iterable[str] = (), linea: str = "") -> str:
    """`nombres`: los que existen en el programa, por si uno está mal escrito. `linea`: lo que pone en la línea que falla."""
    dice = _mal_escrito(mensaje, linea) if tipo == "SyntaxError" else _por_la_linea(tipo, mensaje, linea) if linea else ""
    if dice:
        return dice
    if tipo == "SyntaxError":
        for patron, frase in _SINTAXIS:
            m = re.search(patron, mensaje)
            if m:
                return _rellena(frase, m.groups())
        return mensaje
    if tipo == "NameError":
        m = re.match(r"name '(\w+)' is not defined", mensaje)
        if m:
            n = m.group(1)
            if n == "open":
                return "aquí no hay archivos: lee con input() o con sys.stdin"
            return f"no se ha definido «{n}»" + (f": falta «{IMPORTA[n]}»" if n in IMPORTA else f": ¿querías decir «{OTRO_NOMBRE[n]}»?" if n in OTRO_NOMBRE else _parecido(n, {*nombres, *FUNCIONES}))
    if tipo == "KeyError":
        return f"no está la clave {mensaje}"
    if tipo == "StopIteration":
        return "next() ya no tiene nada más que dar"
    if tipo == "MemoryError":
        return "pide más memoria de la que hay"
    if tipo == "AssertionError":
        return "el assert no se cumple" + (f": {mensaje}" if mensaje else "")
    if tipo == "AttributeError":
        m = re.match(r"'(?:\w+\.)*(\w+)' object has no attribute '(\w+)'", mensaje)
        if m:
            de, k = m.groups()
            if de == "NoneType":
                return f"es None, y None no tiene «{k}»: ¿la función no devuelve nada?"
            if de == "FakeSys":                              # el sys de los programas (instrumentor.py)
                return _de_un_modulo("sys", k)
            suyo = de if (de, k) in OTRO else {"defaultdict": "dict", "Counter": "dict"}.get(de, de)
            return f"{_tipo(de)} no tiene «{k}»" + (f": ¿{OTRO[suyo, k]}?" if (suyo, k) in OTRO else _parecido(k, dir(_DE[de]) if de in _DE else nombres))
        m = re.match(r"(?:partially initialized )?module '(\w+)' has no attribute '(\w+)'", mensaje)
        if m:
            return _de_un_modulo(*m.groups())
        m = re.match(r"type object '(\w+)' has no attribute '(\w+)'", mensaje)
        if m:
            return f"{m[1]} no tiene «{m[2]}»" + _parecido(m[2], nombres)
    if tipo == "ImportError":
        m = re.match(r"cannot import name '(\w+)' from '(\w+)'", mensaje)
        if m:
            return _de_un_modulo(m[2], m[1])
        m = re.match(r"'([\w.]+)' está bloqueado en el sandbox\. Permitidos: (.*)\.$", mensaje)
        if m:
            parecido = "" if m[1] in getattr(sys, "stdlib_module_names", ()) else _parecido(m[1], m[2].split(", "))
            return f"no hay ningún módulo «{m[1]}»" + parecido if parecido else f"«{m[1]}» no se puede importar aquí. Se puede: {m[2]}"
    return _de_la_tabla(mensaje)
