"""reconoce.py — de qué ejercicio es un programa.

Quien pega un programa suelto no dice qué resuelve, y entonces «Buscar un fallo» no tiene con qué compararlo. Lo dice el enlace, si está en
el código y, si no, sus casos: se pasan por las soluciones del corpus, y valen las que leen la entrada entera y escriben lo que él espera.
"""
from __future__ import annotations

import re
import time
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from contribuir import Ficha, casos as los_casos, todas
from instrumentor import CodeInstrumentor
from jueces import pega
from lectura import limpia
from leetcode import de_python
from traza import coincide
from tracker import StateTracker

MUCHAS = 4                         # más de estas no es saber cuál es

_ENLACES = [re.compile(r"cses\.fi/(?:problemset|\w+)/(?:task|view|result)/(\d+)"), re.compile(r"codeforces\.com/(?:contest|gym)/(\d+)/problem/(\w+)"),
            re.compile(r"codeforces\.com/problemset/problem/(\d+)/(\w+)")]


def _numero(enlace: str) -> Optional[Tuple[str, ...]]:
    """El mismo problema de Codeforces tiene dos enlaces: contest/4/problem/A y problemset/problem/4/A."""
    return next(((x.pattern[:4], *(g.upper() for g in m.groups())) for x in _ENLACES for m in [x.search(enlace)] if m), None)


def por_enlace(codigo: str, fichas: Sequence[Ficha]) -> List[Ficha]:
    """Los ejercicios que resuelven el problema cuyo enlace está en el código, en un comentario."""
    cual = _numero(codigo)
    return [f for f in fichas if cual and f.autor == "ejemplo" and f.problema and _numero(f.problema) == cual]


def _tipos(linea: str) -> Tuple[str, ...]:
    return tuple("n" if re.fullmatch(r"-?\d+", x) else "d" if re.fullmatch(r"-?\d*\.\d+", x) else "t" for x in linea.split())


def _molde(entrada: str) -> Tuple[Tuple[str, ...], str]:
    """Cómo es la primera línea, dato a dato, y con qué empieza la segunda."""
    lineas = [x for x in entrada.split("\n") if x.strip()] or [""]
    return _tipos(lineas[0]), (_tipos(lineas[1]) or ("",))[0] if len(lineas) > 1 else ""


def _cuadra(suyo: Tuple[Tuple[str, ...], str], moldes: Set[Tuple[Tuple[str, ...], str]]) -> bool:
    """¿Es una entrada como las de ese ejercicio? Si la primera línea es una lista, da igual cuántos datos tenga."""
    if not moldes or suyo[1] and suyo[1] not in {b for _, b in moldes}:
        return False
    primeras = {a for a, _ in moldes}
    return suyo[0] in primeras or len({len(a) for a in primeras}) > 1 and set(suyo[0]) <= {x for a in primeras for x in a}


def _vale(f: Ficha, casos: Sequence[Sequence[str]]) -> int:
    """Con cuántos de los casos escribe lo que se espera. -1 si con alguno falla, no se lee la entrada entera o escribe otra cosa."""
    bien = 0
    for entrada, esperada in casos:
        r = CodeInstrumentor(StateTracker(), timeout_seconds=1.0).run_plain(f.codigo, entrada)
        if r["error"] or r["unread"].strip():
            return -1
        if esperada.strip():
            mal = pega(f.base, entrada, esperada, r["stdout"])
            if mal or mal is None and not coincide(esperada, r["stdout"]):
                return -1
            bien += 1
    return bien


def por_casos(casos: Sequence[Sequence[str]], hasta: float = 5.0) -> Dict[str, Any]:
    """{"fichas": [archivo, …], "por": "salida" o "entrada"}: los ejercicios a los que les van bien estos casos. Si él no ha puesto qué debería
    salir, cuentan los que leen la entrada entera, si son pocos."""
    casos = [(limpia(e), s) for e, s in casos if e.strip()][:6]
    fichas, t0 = todas(), time.monotonic()
    suyos, valen, vistos = los_casos(fichas), [], set()
    moldes = {_molde(e) for e, _ in casos}
    for f in fichas if casos else ():
        if f.lenguaje != "python" or f.autor != "ejemplo" or f.juez or de_python(f.codigo):
            continue
        if not all(_cuadra(m, {_molde(e) for e in [f.entrada, *(e for e, _ in suyos.get(f.archivo, ()))]}) for m in moldes):
            continue
        n = _vale(f, casos)
        if n >= 0 and f.base not in vistos:                       # de un problema con dos soluciones, una basta
            vistos.add(f.base)
            valen.append((n, f))
        if time.monotonic() - t0 > hasta:
            break
    salida = any(n for n, _ in valen)
    valen.sort(key=lambda x: (-x[0], x[1].nivel, x[1].orden))
    return {"fichas": [f.archivo for _, f in valen] if len(valen) <= MUCHAS or salida and len(casos) > 1 else [], "por": "salida" if salida else "entrada"}
