"""retoques/ — el programa da mal algún caso: ¿en qué línea está el fallo?

Se prueban uno a uno cambios pequeños, los de siempre: un < por un <=, una casilla más allá, una i por una j, empezar en otro valor, un min por un
max, algo que había que mirar antes en cada vuelta, un else, marcar lo que ya se ha visto… Si con uno pasan todos los casos, ahí está el fallo, o
muy cerca. No se adivina nada: se ha ejecutado. En el editor se dice primero la línea, y el cambio solo si se pide.

También con un programa que se rompe o que no acaba: el mensaje dice dónde se ha parado, que no siempre es donde está el fallo.

Los cambios los pone de_python.py, que los escribe uno a uno, y de_cpp.py, que los mete todos en un solo programa para no compilar cada vez.
"""
from __future__ import annotations

import time
from typing import Any, Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

from jueces import pega

Caso = Sequence[str]                                                      # (entrada, salida que se espera)
Corre = Callable[[Optional[int], str], Dict[str, Any]]                    # (qué cambio, o None sin ninguno; la entrada) → {"salida", "error"}
BASTAN = 3                                                                # líneas que se enseñan
SEGURO = 8                                                                # con menos casos, algo que no tiene nada que ver puede hacer que pasen todos: se prueban todos los cambios, y se cuenta en cuántas líneas hay alguno


class Retoque(NamedTuple):
    """En lugar de codigo[ini:fin], `nuevo`. La fase es lo raro que es: primero se prueban los de la 0, que son los que le pasan a cualquiera. Si lo que hace es añadir algo, en `pon` va qué, y en
    `donde`: «vuelta», al empezar cada una del bucle de esa línea, «delante» o «detras»."""
    fase: int
    linea: int
    ini: int
    fin: int
    nuevo: str
    pon: str = ""
    donde: str = ""

    def en(self, codigo: str) -> str:
        return codigo[:self.ini] + self.nuevo + codigo[self.fin:]


def _va_bien(problema: str, caso: Caso, r: Dict[str, Any]) -> bool:
    from traza import coincide
    if r["error"]:
        return False
    mal = pega(problema, caso[0], r["salida"], caso[1])
    return coincide(r["salida"], caso[1]) if mal is None else not mal


def _se_ve(codigo: str, r: Retoque) -> Dict[str, Any]:
    """Cómo se enseña: la línea como está y como quedaría, o vacío si ya no estaría. O lo que se añade, y dónde."""
    if r.pon:
        return {"linea": r.linea, "pon": r.pon, "donde": r.donde}
    antes, luego = codigo.split("\n"), r.en(codigo).split("\n")
    while len(antes) > 1 and len(luego) > 1 and antes[-1] == luego[-1]:
        antes.pop(), luego.pop()
    i = next((k for k, (a, b) in enumerate(zip(antes, luego)) if a != b), min(len(antes), len(luego)) - 1)
    antes, luego = antes[i:], luego[i:]
    sobra = min((len(x) - len(x.lstrip()) for x in [*antes, *luego] if x.strip()), default=0)
    junta = lambda ls: "\n".join(x[sobra:].rstrip() for x in ls)          # noqa: E731
    return {"linea": r.linea, "antes": junta(antes), "luego": "" if junta(luego).strip() in (";", "pass") else junta(luego)}


_ultima: Tuple[Any, ...] = ()                                             # lo que se estaba probando, para seguir por donde iba: (qué, los cambios, cómo se prueban, los casos, los que sirven)


def busca(lenguaje: str, codigo: str, casos: Sequence[Caso], problema: str = "", desde: int = 0, segundos: float = 3.0) -> Dict[str, Any]:
    """{"probados": por cuál va, "hay": cuántos son, "casos": cuántos tienen que pasar, "sirven": [{"linea", "antes", "luego"} o {"linea", "pon", "donde"}, …],
    "lineas": en cuántas distintas hay alguno que sirve, "acaba"}. Se deja a los `segundos`: para seguir, otra vez con `desde`. {"bien": true} si no falla
    ninguno."""
    global _ultima
    codigo, t0 = codigo.replace("\r\n", "\n"), time.monotonic()
    que = (lenguaje, codigo, problema, [tuple(c) for c in casos])
    if not _ultima or _ultima[0] != que or not desde:
        if lenguaje == "python":
            from .de_python import prepara
        else:
            from .de_cpp import prepara_en_su_estandar as prepara         # type: ignore[no-redef]
        todos, corre = prepara(codigo, casos[0][0] if casos else "")      # type: Tuple[List[Retoque], Corre]
        for k, c in enumerate(casos):
            if not _va_bien(problema, c, corre(None, c[0])):
                break
        else:
            return {"bien": True}
        _ultima, desde = (que, todos, corre, [casos[k], *casos[:k], *casos[k + 1:]], []), 0      # primero, el que va mal: con casi todos los cambios sigue mal, y no hay que mirar más
    _, todos, corre, casos, sirven = _ultima
    acaba = lambda k: k >= len(todos) or len(casos) >= SEGURO and (len({r.linea for r in sirven}) >= BASTAN or bool(sirven) and todos[k].fase > todos[k - 1].fase)      # noqa: E731
    k = desde
    while not acaba(k) and time.monotonic() - t0 < segundos:
        if all(_va_bien(problema, c, corre(k, c[0])) for c in casos):
            sirven.append(todos[k])
        k += 1
    primeros = {r.linea: r for r in reversed(sirven)}                     # de cada línea, el más probable
    salen = sorted(primeros.values(), key=lambda r: (r.fase, sirven.index(r)))[:BASTAN]
    return {"probados": k, "hay": len(todos), "casos": len(casos), "sirven": [_se_ve(codigo, r) for r in salen], "lineas": len(primeros), "acaba": acaba(k)}
