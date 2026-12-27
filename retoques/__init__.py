"""retoques/ — el programa da mal algún caso: ¿en qué línea está el fallo?

Se prueban uno a uno cambios pequeños, los de siempre: un < por un <=, una casilla más allá, una i por una j, empezar en otro valor, un min por un
max, algo que había que mirar antes en cada vuelta… Si con uno pasan todos los casos, ahí está el fallo, o muy cerca. No se adivina nada: se ha
ejecutado. En el editor se dice primero la línea, y el cambio solo si se pide.

Los cambios los pone de_python.py, que los escribe uno a uno, y de_cpp.py, que los mete todos en un solo programa para no compilar cada vez.
"""
from __future__ import annotations

import time
from typing import Any, Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

from jueces import pega

Caso = Sequence[str]                                                      # (entrada, salida que se espera)
Corre = Callable[[Optional[int], str], Dict[str, Any]]                    # (qué cambio, o None sin ninguno; la entrada) → {"salida", "error"}
BASTAN = 3                                                                # líneas distintas en las que se puede arreglar: con más, ya no dice dónde está


class Retoque(NamedTuple):
    """En lugar de codigo[ini:fin], `nuevo`. La fase es lo probable que es: primero se prueban los de la 0. Si añade algo al empezar cada vuelta de un
    bucle, en `vuelta` va qué, y `linea` es la del bucle."""
    fase: int
    linea: int
    ini: int
    fin: int
    nuevo: str
    vuelta: str = ""

    def en(self, codigo: str) -> str:
        return codigo[:self.ini] + self.nuevo + codigo[self.fin:]


def _va_bien(problema: str, caso: Caso, r: Dict[str, Any]) -> bool:
    from traza import coincide
    if r["error"]:
        return False
    mal = pega(problema, caso[0], r["salida"], caso[1])
    return coincide(r["salida"], caso[1]) if mal is None else not mal


def _se_ve(codigo: str, r: Retoque) -> Dict[str, Any]:
    """Cómo se enseña: la línea como está y como quedaría, o vacío si ya no estaría."""
    antes, luego = codigo.split("\n"), r.en(codigo).split("\n")
    i = next((k for k, (a, b) in enumerate(zip(antes, luego)) if a != b), min(len(antes), len(luego)) - 1)
    return {"linea": r.linea, "vuelta": r.vuelta} if r.vuelta else {"linea": r.linea, "antes": antes[i].strip(), "luego": luego[i].strip().removesuffix("pass").removesuffix(";" if luego[i].strip() == ";" else "\0")}


_ultima: Tuple[Any, ...] = ()                                             # lo que se estaba probando, para seguir por donde iba: (qué, los cambios, cómo se prueban, los casos)


def busca(lenguaje: str, codigo: str, casos: Sequence[Caso], problema: str = "", desde: int = 0, segundos: float = 3.0) -> Dict[str, Any]:
    """{"probados": por cuál va, "hay": cuántos son, "casos": cuántos tienen que pasar, "sirven": [{"linea", "antes", "luego"} o {"linea", "vuelta"}, …], "acaba"}. Se deja a
    los `segundos`: para seguir, otra vez con `desde`. {"bien": true} si no falla ninguno, y {"rompe": true, "entrada", "esperada"} si con el primero que va
    mal el programa se rompe: entonces ya se sabe dónde, y por qué."""
    global _ultima
    codigo, t0 = codigo.replace("\r\n", "\n"), time.monotonic()
    que = (lenguaje, codigo, problema, [tuple(c) for c in casos])
    if not _ultima or _ultima[0] != que:
        if lenguaje == "python":
            from .de_python import prepara
        else:
            from .de_cpp import prepara                                   # type: ignore[no-redef]
        todos, corre = prepara(codigo, casos[0][0] if casos else "")      # type: Tuple[List[Retoque], Corre]
        for k, c in enumerate(casos):
            r = corre(None, c[0])
            if r["error"]:
                return {"rompe": True, "entrada": c[0], "esperada": c[1]}
            if not _va_bien(problema, c, r):
                break
        else:
            return {"bien": True}
        _ultima = (que, todos, corre, [casos[k], *casos[:k], *casos[k + 1:]])      # primero, el que va mal: con casi todos los cambios sigue mal, y no hay que mirar más
    _, todos, corre, casos = _ultima
    sirven: List[Dict[str, Any]] = []
    k = desde
    while k < len(todos) and time.monotonic() - t0 < segundos and not (sirven and (len(sirven) >= BASTAN or todos[k].fase > todos[k - 1].fase)):
        if all(todos[k].linea != x["linea"] for x in sirven) and all(_va_bien(problema, c, corre(k, c[0])) for c in casos):
            sirven.append(_se_ve(codigo, todos[k]))
        k += 1
    otra_fase = k < len(todos) and k > 0 and todos[k].fase > todos[k - 1].fase
    return {"probados": k, "hay": len(todos), "casos": len(casos), "sirven": sirven, "acaba": k >= len(todos) or len(sirven) >= BASTAN or bool(sirven) and otra_fase}
