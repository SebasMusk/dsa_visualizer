"""arreglos.py — cosas que el juez acepta y nuestro análisis no, y que tienen arreglo sin cambiar el programa.

Cada arreglo recibe el código y el error, y devuelve el código retocado o None. Nunca mueven una línea
de sitio, así que los errores y los pasos siguen señalando la correcta. El código que se enseña es siempre
el original.
"""
from __future__ import annotations

import re
from typing import Optional

SUFIJO = "_vz0"                                    # lo que se añade a un nombre que choca; se quita de la traza
_TEXTO = r'"(?:\\.|[^"\\\n])*"|' + r"'(?:\\.|[^'\\\n])*'" + r"|//[^\n]*|/\*.*?\*/"


def _posicion(b: bytes, linea: int, columna: int) -> int:
    ini = 0
    for _ in range(linea - 1):
        ini = b.index(b"\n", ini) + 1
    return ini + columna - 1


def _nombre_ambiguo(codigo: str, e) -> Optional[str]:
    """`int visit[N]`: desde C++17 existe std::visit. `int link[N]`: en Linux y macOS existe la función link()."""
    m = re.match(r"reference to '(\w+)' is ambiguous|redefinition of '(\w+)' as different kind of symbol", e.mensaje)
    n = (m.group(1) or m.group(2)) if m else ""
    if not n or n.endswith(SUFIJO):
        return None
    return re.sub(rf"{_TEXTO}|(?<![\w.])(?<!->)(?<!::)\b{n}\b", lambda x: n + SUFIJO if x.group() == n else x.group(), codigo, flags=re.S)


def _array_a_cero(codigo: str, e) -> Optional[str]:
    """`int a[n] = {0};` lo admite g++ y no clang: se declara sin valor y se rellena detrás."""
    if e.mensaje != "variable-sized object may not be initialized":
        return None
    b = codigo.encode()
    i = _posicion(b, e.linea, e.columna)
    m = re.compile(rb"[^\[\]]*\]((?:\s*\[[^\[\]]*\])*)(\s*=?\s*\{([^{}]*)\})").match(b, i)
    nombre = re.search(rb"(\w+)\s*(?:\[[^\[\]]*\]\s*)*\[[^\[\]]*$", b[:i])
    fin = b.find(b";", m.end()) if m else -1
    if not m or not nombre or fin < 0:
        return None
    n, mas = nombre.group(1), m.group(1).count(b"[")
    valores = [v.strip() for v in re.split(rb",(?![^()]*\))", m.group(3)) if v.strip()]
    if mas and len(valores) > 1:
        return None
    detras = b" memset(" + n + b", 0, sizeof " + n + b");" + b"".join(b" %s[%d]%s = %s;" % (n, k, b"[0]" * mas, v) for k, v in enumerate(valores) if v not in (b"0", b"false"))
    return (b[:m.start(2)] + b[m.end():fin + 1] + detras + b[fin + 1:]).decode()


def _main_sin_tipo(codigo: str, e) -> Optional[str]:
    """`main() {`: g++ lo admite."""
    if e.mensaje != "a type specifier is required for all declarations":
        return None
    return re.sub(r"^(\s*)main(\s*\()", r"\1signed main\2", codigo, count=1, flags=re.M)


def _cabecera_de_otro(codigo: str, e) -> Optional[str]:
    """`#include <conio.h>` y `<windows.h>` solo están en Windows; `<malloc.h>`, en Mac no; y `<immintrin.h>` es de los procesadores de Intel y de AMD.
    Casi siempre están de más: se cambia por un #pragma que nadie mira (ver avisos/cpp.py), y si de verdad se usa algo de ella, ya saldrá."""
    m = re.match(r"'((?:conio|windows|malloc|\w*intrin)\.h)' file not found", e.mensaje)
    if m:
        cual = re.escape(m[1])
    elif re.search(r"only meant to be used on x86|'__builtin_ia32_", e.mensaje):      # con solo g++, libclang lee las de g++, y no las entiende
        cual = r"\w*intrin\.h|windows\.h"
    else:
        return None
    return re.sub(rf"^[ \t]*#[ \t]*include[ \t]*[<\"]({cual})[>\"]", r"#pragma vz0 \1 ", codigo, flags=re.M)


def _a_medias(codigo: str, e) -> Optional[str]:
    """Aún se está escribiendo: el ; que va detrás de un struct o de una lambda (el editor cierra la llave solo) y un for o un if sin cuerpo."""
    b = codigo.encode()
    i = _posicion(b, e.linea, e.columna)
    if re.match(r"expected ';' at end of declaration", e.mensaje):          # auto f = [&](int x) { … }
        if not b[:i].rstrip().endswith(b"}"):
            return None
    elif not re.match(r"expected (';' after (struct|class|enum|union)|statement$)", e.mensaje):
        return None
    return (b[:i] + b";" + b[i:]).decode()


def arregla(codigo: str, e, a_medias: bool = False) -> Optional[str]:
    for f in (_nombre_ambiguo, _array_a_cero, _main_sin_tipo, _cabecera_de_otro, *([_a_medias] if a_medias else [])):
        nuevo = f(codigo, e)
        if nuevo is not None and nuevo != codigo:
            return nuevo
    return None
