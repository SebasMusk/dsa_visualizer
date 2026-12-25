"""errores_python.py — los errores de Python, explicados en castellano: qué ha pasado y, si se puede, qué hacer.

    explica("IndexError", "list index out of range")  →  "índice fuera de la lista"

Lo que no se conoce se queda como lo dice Python. El mensaje original se guarda aparte: es el que hay que buscar en internet.
"""
from __future__ import annotations

import difflib
import re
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
        ("dict", "has_key"): "in", ("dict", "add"): "d[clave] = valor", ("dict", "append"): "d[clave] = valor", ("dict", "find"): "in", ("tuple", "append"): "una lista", ("list", "find"): "index", ("list", "contains"): "in", ("list", "sorted"): "sort", ("map", "append"): "list(map(…))", ("map", "sort"): "list(map(…))"}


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
    (r"invalid literal for int\(\) with base \d+: '(.*\s.*)'", "int() no puede con '{0}': son varios datos, ¿split()?"),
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
    (r"Exceeds the limit \((\d+) digits\) for integer string conversion.*", "un entero de más de {0} cifras no se escribe sin sys.set_int_max_str_digits(0)"),
    (r"negative shift count", "no se puede desplazar un número negativo de bits"),
    (r"sequence item (\d+): expected str instance, (\w+) found", "join() solo une textos, y el elemento {0} es {t1}: ¿map(str, …)?"),
    (r"generator already executing", "el generador se llama a sí mismo"),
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


def explica(tipo: str, mensaje: str, nombres: Iterable[str] = ()) -> str:
    """`nombres`: los que existen en el programa, por si uno está mal escrito."""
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
            parecido = difflib.get_close_matches(n, [x for x in nombres if x != n], 1, .75)
            pista = f": falta «{IMPORTA[n]}»" if n in IMPORTA else f": ¿querías decir «{parecido[0]}»?" if parecido else ""
            return f"no se ha definido «{n}»" + pista
    if tipo == "KeyError":
        return f"no está la clave {mensaje}"
    if tipo == "MemoryError":
        return "pide más memoria de la que hay"
    if tipo == "AssertionError":
        return "el assert no se cumple" + (f": {mensaje}" if mensaje else "")
    if tipo == "AttributeError":
        m = re.match(r"'(\w+)' object has no attribute '(\w+)'", mensaje)
        if m:
            de, k = m.groups()
            if de == "NoneType":
                return f"es None, y None no tiene «{k}»: ¿la función no devuelve nada?"
            return f"{_tipo(de)} no tiene «{k}»" + (f": ¿{OTRO[de, k]}?" if (de, k) in OTRO else "")
    for patron, frase in _ERRORES:
        m = re.search(patron, mensaje)
        if m:
            return _rellena(frase, m.groups())
    return mensaje
