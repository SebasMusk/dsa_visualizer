"""retoques/ — el programa da mal algún caso: ¿en qué línea está el fallo?

Se prueban uno a uno cambios pequeños, los de siempre: un < por un <=, una casilla más allá, una i por una j, empezar en otro valor, un min por un
max, algo que había que mirar antes en cada vuelta, un else, marcar lo que ya se ha visto… Si con uno pasan todos los casos, ahí está el fallo, o
muy cerca. No se adivina nada: se ha ejecutado. En el editor se dice primero la línea, y el cambio solo si se pide.

También con un programa que se rompe o que no acaba: el mensaje dice dónde se ha parado, que no siempre es donde está el fallo.

Los cambios los pone de_python.py, que los escribe uno a uno, y de_cpp.py, que los mete todos en un solo programa para no compilar cada vez.
"""
from __future__ import annotations

import time
from typing import Any, Callable, Dict, Iterator, List, NamedTuple, Optional, Sequence, Tuple

from jueces import pega

from .cabos import ULTIMA, pistas

Caso = Sequence[str]                                                      # (entrada, salida que se espera)
Corre = Callable[..., Dict[str, Any]]                                     # (qué cambio, o None sin ninguno; la entrada; ¿sin prisa?) → {"salida", "error"}
BASTAN = 3                                                                # líneas que se enseñan
SEGURO = 8                                                                # con menos casos, algo que no tiene nada que ver puede hacer que pasen todos: se prueban todos los cambios, y se cuenta en cuántas líneas hay alguno


class Retoque(NamedTuple):
    """En lugar de codigo[ini:fin], `nuevo`. La fase es lo raro que es: primero se prueban los de la 0, que son los que le pasan a cualquiera. Si lo que hace es añadir algo, en `pon` va qué, y en
    `donde`: «vuelta», al empezar cada una del bucle de esa línea, «entra», al empezar la función, «delante» o «detras»."""
    fase: int
    linea: int
    ini: int
    fin: int
    nuevo: str
    pon: str = ""
    donde: str = ""

    def en(self, codigo: str) -> str:
        return codigo[:self.ini] + self.nuevo + codigo[self.fin:]


def letras_de(entrada: str) -> List[str]:
    """Las que puede haber en una tabla, «#», «.», «A»…, por si al programa le falta la línea en la que las mira. Si hay muchas distintas, no es una tabla."""
    van = [x for x in dict.fromkeys(entrada) if x.isprintable() and not x.isspace() and not x.isdigit() and x not in "-+,\"'\\[](){}"]
    return sorted(van, key=str.isalpha)[:4] if len(van) < 7 else []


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


def _pasan(problema: str, casos: Sequence[Caso], corre: Corre, k: Optional[int]) -> int:
    return sum(_va_bien(problema, c, corre(k, c[0])) for c in casos)


def _prueba(lenguaje: str, codigo: str, casos: Sequence[Caso], problema: str, uno: bool) -> Iterator[Dict[str, Any]]:
    """Cómo va, después de cada cosa que se prueba. Primero, de uno en uno. Si con ninguno pasan todos, a lo mejor hay dos fallos: con los que hacen que
    pasen más casos que antes, se vuelve a empezar."""
    if lenguaje == "python":
        from .de_python import prepara
    else:
        from .de_cpp import prepara_en_su_estandar as prepara             # type: ignore[no-redef]
    todos, corre, sueltos = prepara(codigo, casos[0][0] if casos else "")      # type: Tuple[List[Retoque], Corre, List[Any]]
    dan = [corre(None, c[0]) for c in casos]
    bien = [_va_bien(problema, c, r) for c, r in zip(casos, dan)]
    cuelga = any((r["error"] or {}).get("tipo") in ("timeout", "TimeoutError") for r in dan)      # que acabe y además salgan todos bien es más difícil que sea casualidad, y probar los demás cambios tarda
    if all(bien):
        yield {"bien": True}
        return
    casos = sorted(casos, key=lambda c: bien[casos.index(c)])             # primero, los que van mal: con casi todos los cambios siguen mal, y no hay que mirar más
    malos, sirven, probados, hay = bien.count(False), [], 0, len(todos)   # type: int, List[Retoque], int, int

    def va(**mas: Any) -> Dict[str, Any]:
        primeros = {r.linea: r for r in reversed(sirven)}                 # de cada línea, el más probable
        salen = sorted(primeros.values(), key=lambda r: (r.fase, sirven.index(r)))[:BASTAN]
        return {"probados": probados, "hay": hay, "casos": len(casos), "sirven": [_se_ve(codigo, r) for r in salen], "lineas": len(primeros), "acaba": False, **mas}

    cortados: List[int] = []                                              # a los que no se les ha dejado acabar
    for k, r in enumerate(todos):
        if len(casos) >= (5 if cuelga else SEGURO) and (len({x.linea for x in sirven}) >= BASTAN or sirven and r.fase > todos[k - 1].fase) or sirven and r.fase == ULTIMA != todos[k - 1].fase:
            break
        for c in casos:
            sale = corre(k, c[0])
            if not _va_bien(problema, c, sale):
                cortados += [k] if (sale["error"] or {}).get("corto") else []
                break
        else:
            sirven.append(r)
        probados = k + 1
        yield va()
    for k in cortados if not sirven else ():
        if all(_va_bien(problema, c, corre(k, c[0], True)) for c in casos):
            sirven.append(todos[k])
        yield va()
    fijate = {} if sirven or uno else {"pistas": [{"linea": i, "dice": x} for i, x in pistas(sueltos)[:3]]}
    if sirven or len(casos) < 5 or malos < 2 or uno:
        yield va(acaba=True, **fijate)
        return

    mejoran: List[Tuple[int, int]] = []                                   # (cuántos pasan, con qué cambio)
    todos = [r for r in todos if r.fase != ULTIMA]
    hay += len(todos)
    for k, r in enumerate(todos):
        if any(_va_bien(problema, c, corre(k, c[0])) for c in casos[:min(malos, 4)]):
            n = _pasan(problema, casos, corre, k)
            mejoran += [(n, k)] if n > len(casos) - malos else []
        probados += 1
        yield va()
    mejoran.sort(key=lambda x: (-x[0], x[1]))
    primeros = [(n, todos[k]) for i, (n, k) in enumerate(mejoran) if all(todos[k].linea != todos[q].linea for _, q in mejoran[:i])][:4]
    dos: List[Tuple[int, List[Dict[str, Any]]]] = []
    for n, r in primeros if len(casos) >= SEGURO else []:
        otro = r.en(codigo)
        try:
            mas, corre, _ = prepara(otro, casos[0][0])
        except Exception:                                                 # con el cambio puesto de verdad ya no se entiende: a por el siguiente
            continue
        mas = [s for s in mas if s.fase != ULTIMA]
        hay += len(mas)
        for k, s in enumerate(mas):
            probados += 1
            if all(_va_bien(problema, c, corre(k, c[0])) for c in casos):
                baja = r.nuevo.count("\n") - codigo[r.ini:r.fin].count("\n")      # si el primero ha puesto una línea más, las de detrás se han corrido
                dos.append((r.fase + s.fase, [{**_se_ve(codigo, r), "pasan": n}, {**_se_ve(otro, s), "linea": s.linea - (baja if s.linea > r.linea else 0)}]))
                hay -= len(mas) - k - 1
                break
            yield va()
    if dos:
        yield va(dos=min(dos, key=lambda x: x[0])[1], acaba=True)
        return
    n, r = primeros[0] if primeros else (0, None)                         # type: ignore[assignment]
    mejor = r is not None and n >= len(casos) - malos + max(2, len(casos) // 5)
    yield va(acaba=True, **fijate, **({"mejora": {**_se_ve(codigo, r), "pasan": n, "pasaban": len(casos) - malos}} if mejor else {}))


_ultima: Tuple[Any, ...] = ()                                             # lo que se estaba probando, para seguir por donde iba


def busca(lenguaje: str, codigo: str, casos: Sequence[Caso], problema: str = "", desde: int = 0, segundos: float = 3.0, uno: bool = False) -> Dict[str, Any]:
    """{"probados": por cuál va, "hay": cuántos son, "casos": cuántos tienen que pasar, "sirven": [{"linea", "antes", "luego"} o {"linea", "pon", "donde"}, …],
    "lineas": en cuántas distintas hay alguno que sirve, "acaba"}. Si con ninguno pasan todos: "dos", dos cambios con los que sí, el primero con cuántos "pasan" solo
    con él; o "mejora", uno con el que "pasan" más de los que "pasaban"; con `uno`, eso no se busca. Y entonces, "pistas", lo que hay de raro en el programa: [{"linea", "dice"}, …]. {"bien": true} si no falla ninguno. Se deja a los `segundos`: para
    seguir, otra vez con `desde` distinto de 0."""
    global _ultima
    codigo, t0 = codigo.replace("\r\n", "\n"), time.monotonic()
    que = (lenguaje, codigo, problema, [tuple(c) for c in casos], uno)
    if not desde or not _ultima or _ultima[0] != que:
        _ultima = (que, _prueba(lenguaje, codigo, [tuple(c) for c in casos], problema, uno))
    va: Dict[str, Any] = {}
    for va in _ultima[1]:
        if va.get("acaba") or time.monotonic() - t0 >= segundos:
            break
    return va
