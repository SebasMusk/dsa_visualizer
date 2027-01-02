"""avisos/pasos.py — los despistes que solo se ven al ejecutarlo, mirando la traza: buscar a medias en una lista que no está ordenada, una letra que
no se ve en la salida, un número que es lo que había en la memoria. Son los mismos en los dos lenguajes.
"""
from __future__ import annotations

import re
from typing import Any, Dict, Iterator, List, Optional, Tuple

from . import Aviso
from .estado import Estado, hechas

_X = r"([A-Za-z_][\w.]*)"
_BUSCAN = [                                                               # en C++ y en Python. Con otro orden (un argumento más), no se mira
    re.compile(rf"\b(lower_bound|upper_bound|binary_search|equal_range)\s*\(\s*{_X}\s*\.\s*begin\s*\(\s*\)\s*,\s*\2\s*\.\s*end\s*\(\s*\)()\s*,"),
    re.compile(rf"\b(lower_bound|upper_bound|binary_search|equal_range)\s*\(\s*{_X}\s*,\s*\2\s*\+\s*(\w+)\s*,"),
    re.compile(rf"\b(bisect_left|bisect_right|bisect|insort_left|insort_right|insort)\s*\(\s*{_X}()\s*,"),
]
_CUANTAS = 150                                                            # veces que se mira, como mucho: con la primera que falla basta


def _sola(linea: str, i: int) -> bool:
    """Si detrás de esa coma solo queda un argumento, que es lo que se busca."""
    hondo = 0
    for c in linea[i:]:
        if c == "," and not hondo:
            return False
        hondo += (c in "([{") - (c in ")]}")
        if hondo < 0:
            return True
    return False


def _desordenada(v: Any) -> bool:
    v = list(v) if isinstance(v, str) else v
    if not isinstance(v, list) or "¿?" in repr(v):
        return False
    if all(type(x) in (int, float) or isinstance(x, str) and re.fullmatch(r"-?\d{16,}|-?∞", x) for x in v):      # los enormes y los infinitos viajan como texto
        v = [float(x.replace("∞", "inf")) if isinstance(x, str) and "∞" in x else int(x) if isinstance(x, str) else x for x in v]
    try:
        return any(b < a for a, b in zip(v, v[1:]))
    except TypeError:                                                     # tienen de todo: no se sabe
        return False


def _binaria(t: Dict[str, Any], lineas: List[str]) -> Iterator[Aviso]:
    """lower_bound(v.begin(), v.end(), x), o bisect_left(v, x), con v sin ordenar: da cualquier cosa."""
    buscan = {n: m for n, l in enumerate(lineas, 1) for p in _BUSCAN for m in [p.search(l)] if m and _sola(l, m.end()) and not re.search(rf"\bsort|\b{re.escape(m[2])}\s*(?:=|\.\s*(?:push|insert|append))", l[:m.start()])}
    if not buscan:
        return
    e, quedan, vistas = Estado(t, 0), _CUANTAS, set()                     # type: Estado, int, set

    def falla(n: int) -> Optional[Tuple[int, str]]:
        nonlocal quedan
        m = buscan.get(n)
        k = e.nombre(m[2]) if m and quedan > 0 else None
        if m is None or k is None:
            return None
        quedan -= 1
        v = e.v[k]
        cuantos = e.v.get(e.nombre(m[3]) or "", m[3]) if m[3] else None    # lower_bound(a, a + n, x)
        cuantos = int(cuantos) if cuantos is not None and re.fullmatch(r"\d+", str(cuantos)) else None
        if m[3] and cuantos is None or isinstance(v, (list, str)) and len(v) < (cuantos if cuantos is not None else e.mide[k] or 0):
            return None                                                   # no ha viajado entera
        if not _desordenada(v if cuantos is None else v[:cuantos]):
            return None
        antes = f"sort({m[2]}, {m[2]} + {m[3]})" if m[3] else f"sort({m[2]}.begin(), {m[2]}.end())" if "bound" in m[1] or m[1] in ("binary_search", "equal_range") else f"{m[2]}.sort()"
        return n, f"{m[1]} solo acierta si la lista está ordenada, y {m[2]} no lo está: antes, {antes}"

    for p in t["pasos"]:
        for n in hechas(p):
            dice = falla(n) if n not in vistas else None
            if dice:
                vistas.add(n)
                yield (*dice, None)
        e.pasa(p)


def _monticulo(t: Dict[str, Any], lineas: List[str]) -> Iterator[Aviso]:
    """heapq.heappop(h), con una h que no es un montículo: lo que saca no es el menor."""
    usan = {n: m for n, l in enumerate(lineas, 1) for m in [re.search(rf"\b(heappop|heappush|heappushpop|heapreplace)\s*\(\s*{_X}\s*[,)]", l)] if m and "heapify" not in l} if t["lenguaje"] == "python" else {}
    if not usan:
        return
    e, quedan, vistas = Estado(t, 0), _CUANTAS, set()                     # type: Estado, int, set
    for p in t["pasos"]:
        for n in hechas(p):
            k = e.nombre(usan[n][2]) if n in usan and n not in vistas and quedan > 0 else None
            v = e.v.get(k) if k else None
            if isinstance(v, list) and len(v) == (e.mide[k] or len(v)):   # type: ignore[index]
                quedan -= 1
                try:
                    mal = any(v[i] < v[(i - 1) // 2] for i in range(1, len(v)))
                except TypeError:
                    mal = False
                if mal:
                    vistas.add(n)
                    yield n, f"{usan[n][2]} no es un montículo, y {usan[n][1]} no lo arregla: antes de empezar, heapify({usan[n][2]})", None
        e.pasa(p)


def _objetos(t: Dict[str, Any], _: List[str]) -> Iterator[Aviso]:
    """print(map(…)) escribe <map object at 0x7f…>, y no lo que lleva dentro."""
    if t["lenguaje"] != "python":
        return
    m = re.search(r"<(?:(map|zip|filter|enumerate|generator|\w*iterator|range_iterator|itertools\.\w+) object[^>\n]*|(?:function|bound method|built-in (?:function|method)) ([\w.<>]+)[^>\n]*|(?:__main__\.)?([A-Za-z_]\w*) object at 0x[\da-fA-F]+)>", t["salida"])
    if m and _donde(t, m.start()):
        f = (m[2] or "").split(".")[-1]
        yield _donde(t, m.start()), "aquí se escribe el objeto, y no lo que lleva dentro: print(*…), o list(…)" if m[1] else f"a {f} le faltan los paréntesis: así no se la llama, y se escribe la función" if m[2] else \
            f"aquí se escribe el objeto, y no lo que lleva dentro: un campo suyo, o un def __repr__(self) en la clase {m[3]}", None


def _donde(t: Dict[str, Any], i: int) -> int:
    """Qué línea ha escrito la letra i de la salida."""
    return next((p.get("tras") or p["linea"] for p in t["pasos"] if p.get("salida", 0) > i), 0)


def _no_se_ve(t: Dict[str, Any], _: List[str]) -> Iterator[Aviso]:
    """string s; s += 5; o char c = 3; cout << c: escribe la letra número 5, y no un 5."""
    m = re.search(r"[\x00-\x06\x0b\x0e-\x1a\x1c-\x1f]", t["salida"])
    if m and _donde(t, m.start()):
        n = ord(m[0])
        yield _donde(t, m.start()), f"aquí se escribe la letra número {n}, que no se ve: " + (
            "¿es de fuera del texto, o un char al que no se le ha dado nada?" if not n else f"¿era un {n}? " + ("Con to_string(…), o sumándole '0'" if t["lenguaje"] == "cpp" else "Con str(…)")), None


def _basura(t: Dict[str, Any], _: List[str]) -> Iterator[Aviso]:
    """-1431655765 es lo que hay en la memoria que nadie ha tocado, más 1: el trazador de C++ la deja llena de 0xAA o, con g++, de 0xFE."""
    if t["lenguaje"] != "cpp":
        return
    for m in re.finditer(r"(?<![\w.])-?\d{8,20}(?![\w.])", t["salida"]):
        if any(abs(int(m[0]) - int.from_bytes(bytes([b]) * n, "big", signed=s)) < 10 ** 5 for b in (0xAA, 0xFE) for n in (4, 8) for s in (True, False)) and any("¿?" in repr(p.get("cambia")) for p in t["pasos"]):
            yield _donde(t, m.start()), f"{m[0]} sale de lo que había en la memoria: se ha contado con algo a lo que no se le ha dado ningún valor", None
            return


def de_los_pasos(t: Dict[str, Any], hay: List[Aviso]) -> List[Aviso]:
    """`hay`: los avisos que ya se han encontrado leyendo el código."""
    if t["error"]:
        return []
    dicho = " ".join(dice or "" for _, dice, _ in hay)
    miran = [_binaria, _monticulo, _objetos, *([] if "la letra número" in dicho else [_no_se_ve]), *([] if re.search("(?:dado|darle) un valor", dicho) else [_basura])]
    return [a for mira in miran for a in mira(t, t["codigo"]) if a[0]]
