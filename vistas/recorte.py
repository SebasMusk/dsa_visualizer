"""recorte.py — de una lista enorme, qué casillas se enseñan.

En los concursos los arrays se declaran de sobra, `int cnt[1000001]`, y con el ejemplo del enunciado se usan unas pocas
casillas. El trazador manda las 300 primeras, que ni se leen bien ni tienen por qué ser las que importan. Aquí se mira por qué
posiciones pasa el programa en los pasos que se ven:

    seguidas desde el principio     se deja hasta la última que se toca
    sueltas, o muy lejos            si son pocas, se enseñan solo esas: `casillas` dice cuáles son
    un Fenwick                      al sumar se sube hasta el final del array: cuenta dónde se empieza, no por dónde se pasa
    un árbol de segmentos           los nodos por los que se pasa. Si tiene 17 niveles y se usan seis hojas, en casi todos los de en medio
                                    cada nodo tiene un solo hijo con algo: `niveles` dice cuáles se dibujan

Las que quedan más allá de las 300 no están en la traza: `lejos` dice cuáles hacen falta, y el programa se vuelve a ejecutar
pidiéndolas (ver traza.trazar).
"""
from __future__ import annotations

import ast
import re
from functools import lru_cache
from collections import Counter, defaultdict
from typing import Any, Callable, Dict, Iterable, List, Optional, Set

CABEN = 300                                               # las que manda el trazador
HUECO = 12                                                # si entre dos hay menos, se enseñan también las de en medio
MUCHAS = 90                                               # sueltas, más ya no se leen
NODOS, HOJAS = 480, 48                                    # y de un árbol de segmentos: en total, y en el nivel en el que haya más
SUELTAS = (None, "lista", "barras")                       # los dibujos en los que se pueden dejar huecos
POR_VALOR = ("bosque", "funcional", "grafo")              # aquí lo que hay en una casilla es otra posición


class Lista(list):
    """Una lista de la traza con lo que hay en las casillas que se han pedido aparte, en `lejos`: en el orden en que se piden o, en Python, que
    no las pide hasta que hacen falta, {posición: valor}."""
    lejos: Any = ()


# ── Cuánto vale un índice ─────────────────────────────────────────────────────
class _NoSe(Exception):
    pass


@lru_cache(maxsize=4096)
def _lee(texto: str, py: bool) -> Optional[ast.AST]:
    if not py:
        texto = re.sub(r"'(\\?.)'", lambda m: str(ord(m[1][-1])), texto.replace("->", "."))
        texto = re.sub(r"\((?:int|long long|long|ll|size_t|unsigned)\)", "", texto)
        texto = re.sub(r"(?<![\w.])(\d+)[uUlL]+", r"\1", re.sub(r"(?<!/)/(?!/)", "//", texto))
        texto = re.sub(r"\+\+\s*([\w.]+)", r"(\1+1)", re.sub(r"--\s*(?=[A-Za-z_])([\w.]+)", r"(\1-1)", re.sub(r"(?<=[\w\])])(?:\+\+|--)", "", texto)))
    try:
        return ast.parse(texto.strip(), mode="eval").body
    except (SyntaxError, ValueError):
        return None


_OPERA = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.FloorDiv: lambda a, b: a // b, ast.Mod: lambda a, b: a % b,
          ast.BitAnd: lambda a, b: a & b, ast.BitOr: lambda a, b: a | b, ast.BitXor: lambda a, b: a ^ b, ast.LShift: lambda a, b: a << b if b < 64 else 0, ast.RShift: lambda a, b: a >> b}


def _vale(e: ast.AST, vars_: Dict[str, Any]) -> Any:
    if isinstance(e, ast.Constant):
        return e.value
    if isinstance(e, ast.Name) or isinstance(e, ast.Attribute):
        n = ast.unparse(e)
        if n in vars_:
            return vars_[n]
        if isinstance(e, ast.Attribute):
            v = _vale(e.value, vars_)
            if isinstance(v, dict) and e.attr in v:
                return v[e.attr]
            if isinstance(v, (list, tuple)) and e.attr in ("first", "second") and len(v) == 2:
                return v[e.attr == "second"]
            raise _NoSe
        van = [k for k in vars_ if k.endswith("." + n)]
        if len(van) != 1:
            raise _NoSe
        return vars_[van[0]]
    if isinstance(e, ast.Subscript):
        v, k = _vale(e.value, vars_), _numero(e.slice, vars_)
        if not isinstance(v, (list, tuple, str)) or not -len(v) <= k < len(v):
            raise _NoSe
        return v[k]
    if isinstance(e, ast.BinOp) and type(e.op) in _OPERA:
        return _OPERA[type(e.op)](_numero(e.left, vars_), _numero(e.right, vars_))
    if isinstance(e, ast.UnaryOp) and isinstance(e.op, (ast.USub, ast.UAdd)):
        return _numero(e.operand, vars_) * (-1 if isinstance(e.op, ast.USub) else 1)
    if isinstance(e, ast.Call) and not e.keywords:
        f = ast.unparse(e.func)
        if f in ("min", "max", "abs"):
            return {"min": min, "max": max, "abs": abs}[f](*(_numero(a, vars_) for a in e.args))
        if f == "ord" and len(e.args) == 1 or f == "int" and len(e.args) == 1:
            return _numero(e.args[0], vars_)
        if isinstance(e.func, ast.Attribute) and e.func.attr in ("size", "length") or f == "len" and len(e.args) == 1:
            v = _vale(e.args[0] if f == "len" else e.func.value, vars_)
            if isinstance(v, (list, str)) and len(v) < CABEN:
                return len(v)
    raise _NoSe


def _numero(e: ast.AST, vars_: Dict[str, Any]) -> int:
    v = _vale(e, vars_)
    if isinstance(v, str) and len(v) == 1:
        return ord(v)
    if not isinstance(v, int):
        raise _NoSe
    return int(v)


def indice(texto: str, vars_: Dict[str, Any], py: bool) -> Optional[int]:
    """Cuánto vale esa cuenta con lo que valen ahora las variables. None si no se sabe."""
    e = _lee(texto, py)
    try:
        return None if e is None else _numero(e, vars_)
    except (_NoSe, ValueError, ZeroDivisionError, OverflowError, TypeError, RecursionError):
        return None


# ── Por dónde pasa el programa ────────────────────────────────────────────────
def tocadas(traza: Dict[str, Any]) -> Dict[str, Dict[int, int]]:
    """De cada lista que no ha viajado entera, las posiciones por las que pasa en los pasos que se ven, y en cuál pasa por última vez."""
    variables, py = traza["variables"], traza["lenguaje"] != "cpp"
    res: Dict[str, Dict[int, int]] = {}
    por_linea: Dict[int, List[Any]] = {}
    for n, d in variables.items():
        if d.get("n", 0) <= CABEN or d.get("tipo") not in ("list", "tuple_list", "structs", "weighted_adj") or d.get("suelta"):
            continue
        res[n] = {}
        sube = any(s in d.get("senales", ()) for s in ("lowbit0", "lowbit1"))
        for que in (d, *d.get("segun", {}).values()):
            for es, lineas in que.get("accesos", ()):
                for l in lineas:
                    por_linea.setdefault(l, []).append((n, es[0], d["n"], sube))
    if not res:
        return res
    vars_: Dict[str, Any] = {}
    antes: Dict[Any, int] = {}

    def pasa(l: Optional[int], nivel: int, i: int) -> None:       # por esa línea, tal como están ahora las variables
        for n, texto, largo, sube in por_linea.get(l or 0, ()):
            k = indice(texto, vars_, py)
            if k is None:
                continue
            k += largo if py and k < 0 else 0
            clave = (n, texto, nivel)
            era = antes.get(clave, -1)
            antes[clave] = k
            if 0 <= k < largo and k != era and not (sube and era >= 0 and k in (era + (era & -era), era | era + 1)):
                res[n][k] = i
    for i, p in enumerate(traza["pasos"]):
        cambia, nivel = p.get("cambia", {}), p.get("nivel", 0)
        if "llamada" not in p:
            pasa(p.get("tras"), nivel, i)                 # la que acaba de correr, con lo que había antes
        for n in res.keys() & cambia.keys() if "salta" not in p else ():
            a, b = vars_.get(n), cambia[n]
            if isinstance(a, list) and isinstance(b, list) and "lowbit" not in " ".join(variables[n].get("senales", ())):
                otras = [k for k, (x, y) in enumerate(zip(a, b)) if x != y]
                if len(otras) <= HUECO:                   # ordenarla entera no es pasar por ella
                    res[n].update(dict.fromkeys(otras, i))
        for n in p.get("quita", ()):
            vars_.pop(n, None)
        vars_.update(cambia)
        if not p.get("fin"):
            pasa(p["linea"], nivel, i)                    # y la que va a correr
    return {n: t for n, t in res.items() if t}


# En un árbol de segmentos los hijos de k están en 2k y 2k + 1 o, si la raíz está en la 0, en 2k + 1 y 2k + 2.
def _nivel(k: int, base: int) -> int:
    return (k + 1 - base).bit_length() - 1


def _padre(k: int, base: int) -> int:
    return (k + 1 - base >> 1) - 1 + base


def _con_padres(nodos: Iterable[int], base: int) -> Set[int]:
    res: Set[int] = set()
    for k in nodos:
        while k >= base and k not in res:
            res.add(k)
            k = _padre(k, base)
    return res


def _niveles(nodos: Set[int], base: int) -> Optional[List[int]]:
    """Los niveles que se dibujan, o None si son todos: se quitan los de en medio de una tira en la que cada nodo tiene un solo hijo con algo."""
    por: Dict[int, Set[int]] = defaultdict(set)
    for k in nodos:
        por[_nivel(k, base)].add(k)
    hondo = max(por, default=0)
    igual = [d > 0 and len(por[d]) == len(por[d - 1]) and {_padre(k, base) for k in por[d]} == por[d - 1] for d in range(hondo + 1)] + [False]
    fuera = {d for d in range(hondo) if igual[d] and igual[d + 1]}
    fuera = {d for d in fuera if fuera & {d - 1, d + 1}}      # por uno solo no compensa
    return [d for d in range(hondo + 1) if d not in fuera] if fuera else None


def _elige(d: Dict[str, Any], tocan: Dict[int, int], van: int, valores: List[list], salto: int) -> Optional[List[int]]:
    """Las casillas que se enseñan, o None si se queda como está. `van`: cuántas han viajado. `salto`: el último paso en el que se han saltado
    vueltas de un bucle."""
    if any(s in d.get("senales", ()) for s in ("lowbit0", "lowbit1")):
        hasta = 1
        while hasta < max(tocan):
            hasta *= 2
        return list(range(min(hasta + 1, d["n"]))) if hasta < van else None
    if d.get("vista") == "segmentos" and max(tocan) >= 255:
        nodos = _con_padres(tocan, d.get("base", 1))
        if len(nodos) <= NODOS and max(Counter(_nivel(k, d.get("base", 1)) for k in nodos).values()) <= HOJAS:
            return sorted(nodos)
    if d.get("vista") not in SUELTAS and d.get("por") != "junta" or any(isinstance(x, list) for v in valores for x in v[:3]) and d.get("tipo") != "tuple_list":
        hasta = max(tocan)
        if d.get("vista") in POR_VALOR:
            for _ in range(20):
                mas = max((x for v in valores for x in v[:hasta + 1] if isinstance(x, int) and x < d["n"]), default=0)
                if mas <= hasta:
                    break
                hasta = mas
        return list(range(hasta + 1)) if hasta < van else None
    def junta(orden: List[int], cuantas: int) -> List[int]:
        fin = 3
        for t in orden:
            if t - fin > HUECO:
                break
            fin = max(fin, t)
        res = list(range(min(fin + 1, d["n"], cuantas)))
        for t in orden:
            if t > res[-1]:
                res += range(res[-1] + 1, t + 1) if t - res[-1] <= HUECO // 3 else [t]
        return res
    res = junta(sorted(tocan), d["n"])
    if len(res) <= MUCHAS or len(res) < van and res[-1] == len(res) - 1:
        return res
    # Son demasiadas. Lo normal es que casi todas sean de una criba, o de otra cosa que se precalcula: de esas, las primeras, y luego las que se consultan.
    res = junta(sorted(k for k, i in tocan.items() if k < MUCHAS or i > salto), MUCHAS) if salto >= 0 else []
    return res if 0 < len(res) <= 2 * MUCHAS else None


def _salto(traza: Dict[str, Any]) -> int:
    return max((i for i, p in enumerate(traza["pasos"]) if "salta" in p), default=-1)


def lejos(traza: Dict[str, Any], tocan: Dict[str, Dict[int, int]]) -> Dict[str, List[int]]:
    """Las casillas que hacen falta y no han viajado: {variable: [posiciones]}."""
    res, salto = {}, _salto(traza)
    for n, t in tocan.items():
        valores = [p["cambia"][n] for p in traza["pasos"] if isinstance(p.get("cambia", {}).get(n), list)]
        van = max(map(len, valores), default=0)
        quiere = _elige(traza["variables"][n], t, van, valores, salto) if valores else None
        faltan = [k for k in quiere or () if k >= CABEN - 1]
        if faltan:
            res[n] = faltan
    return res


def _sin_subir(traza: Dict[str, Any], n: str, cual: Callable[[int], Optional[int]]) -> None:
    """for (; i < N; i += i & -i) t[i] += x;   con N = 200000 y ocho números, casi todas las vueltas son por donde ya no se ve nada: se
    dejan en un solo paso. `cual`: en qué vuelta está cuando pasa por esa casilla, o None si se ve."""
    d, py = traza["variables"][n], traza["lenguaje"] != "cpp"
    donde: Dict[int, str] = {}                            # línea → con qué cuenta se elige la casilla
    for es, lineas in sorted(d.get("accesos", ()), key=lambda x: x[0][0].isidentifier()):       # si se puede elegir, la más sencilla
        for a, b in d.get("indices", {}).get(re.split(r"\W", es[0])[0], ()):
            donde.update({l: es[0] for l in range(a, b + 1)} if any(a <= l <= b for l in lineas) else {})
    otras = {x for x, q in traza["variables"].items() if q.get("vista") == d.get("vista")} | {x for es, _ in d.get("accesos", ()) for e in es for x in re.findall(r"\w+", e)}
    vars_: Dict[str, Any] = {}
    res: List[Dict[str, Any]] = []
    van: List[int] = []                                   # por qué vueltas va el paso que se está juntando,
    corren: Set[int] = set()                              # y qué líneas han corrido en ellas: el bucle empieza en la primera
    for p in traza["pasos"]:
        for x in p.get("quita", ()):
            vars_.pop(x, None)
        vars_.update(p.get("cambia", {}))
        texto = donde.get(p.get("tras")) if not p.keys() & {"llamada", "fin", "salta", "nodos"} else None
        k = indice(texto, vars_, py) if texto else None
        k = cual(k) if k is not None and not p.get("cambia", {}).keys() - {n, *re.findall(r"\w+", texto), *otras} else None      # si por el camino cambia algo más, se ve
        if k is None:
            van = []
            res.append(p)
            continue
        van.append(k)
        suyas = {p["tras"], *(abs(l) for l, _ in p.get("si", ()))}
        if len(van) > 1 and res[-1].get("nivel") == p.get("nivel"):
            corren |= suyas
            q = res[-1]
            q.update({c: x for c, x in p.items() if c not in ("cambia", "quita", "vuelven", "si", "vueltas", "tras")})
            q["cambia"] = {**q.get("cambia", {}), **p.get("cambia", {})}
            if "quita" in p:
                q["quita"] = [*q.get("quita", ()), *p["quita"]]
            if len(set(van)) > 2:
                q["salta"] = [min(corren), len(set(van)) - 1]   # en la última ya se ha salido
        else:
            van, corren = [k], suyas
            res.append(dict(p))
    for q in res:
        if "salta" in q:
            q.pop("tras", None)
    traza["pasos"][:] = res


def recorta(traza: Dict[str, Any], tocan: Dict[str, Dict[int, int]], pedidas: Dict[str, Any]) -> None:
    """Deja en cada lista enorme las casillas que se enseñan. `pedidas`: las que se han traído aparte, en `Lista.lejos`; en Python, con lo que
    había en cada una antes de llegar a ella."""
    salto = _salto(traza)
    for n, t in tocan.items():
        d = traza["variables"].get(n)
        pasos = [p for p in traza["pasos"] if isinstance(p.get("cambia", {}).get(n), list)]
        valores = [p["cambia"][n] for p in pasos]
        if not d or not valores:
            continue
        van, trae = max(map(len, valores)), pedidas.get(n, ())
        quiere = _elige(d, t, van, valores, salto)
        if quiere is None or len(quiere) >= van and not trae:
            continue
        cola = d.get("cola")
        seguidas = quiere[-1] == len(quiere) - 1
        primeras = trae if isinstance(trae, dict) else dict.fromkeys(trae)
        antes, nace, cambian = None, [], set()
        for p in traza["pasos"]:
            if n in p.get("quita", ()):
                antes = None
            v = p.get("cambia", {}).get(n)
            if not isinstance(v, list):
                continue
            suyas = getattr(v, "lejos", ())
            suyas = {**primeras, **(suyas if isinstance(suyas, dict) else dict(zip(trae, suyas)))}
            nueva = v[:len(quiere)] if seguidas else [suyas[k] if k in suyas else v[k] if k < len(v) else cola for k in quiere]
            p["cambia"][n] = nueva
            nace = nace or nueva
            cambian |= {k for k, x, y in zip(quiere, nueva, nace) if x != y}
            if nueva == antes and n not in p.get("vuelven", ()):       # lo que ha cambiado no se enseña
                del p["cambia"][n]
                if not p["cambia"]:
                    del p["cambia"]
            antes = nueva
        if not seguidas:
            d["casillas"] = quiere
            if d.get("vista") == "segmentos":
                base = d.get("base", 1)
                niveles = _niveles(_con_padres(cambian or quiere, base), base)
                if niveles:
                    d["niveles"] = niveles
                    _sin_subir(traza, n, lambda k: None if k < base or _nivel(k, base) in niveles else _nivel(k, base))
        elif any(s in d.get("senales", ()) for s in ("lowbit0", "lowbit1")):
            hasta = len(quiere) - 1
            _sin_subir(traza, n, lambda k: None if k <= hasta else k)


def tablas(traza: Dict[str, Any]) -> None:
    """int d[505][505], que se llena entera de infinitos antes de usar cinco filas: se deja hasta donde se llega cuando ya han acabado los bucles largos."""
    salto, variables, py = _salto(traza), traza["variables"], traza["lenguaje"] != "cpp"
    if salto < 0:
        return
    es_tabla = lambda v: isinstance(v, list) and len(v) > 1 and all(isinstance(f, list) and len(f) == len(v[0]) for f in v)      # noqa: E731
    hasta: Dict[str, List[int]] = {n: [-1, -1] for p in traza["pasos"] for n, v in p.get("cambia", {}).items()
                                   if variables.get(n, {}).get("vista") in (None, "rejilla", "matriz") and "casillas" not in variables.get(n, {"casillas": 0}) and es_tabla(v)}
    por_linea: Dict[int, List[Any]] = defaultdict(list)
    for n in hasta:
        for es, lineas in variables[n].get("accesos", ()):
            for li in lineas:
                por_linea[li].append((n, es))
    vars_: Dict[str, Any] = {}
    se_sabe: Dict[Any, bool] = {}                         # si alguna de esas cuentas no se ha podido hacer nunca, no se sabe por dónde anda

    def pasa(linea: Optional[int]) -> None:
        for n, es in por_linea.get(linea or 0, ()):
            for k, e in enumerate(es[:2]):
                i = indice(e, vars_, py)
                se_sabe[n, linea, e] = se_sabe.get((n, linea, e), False) or i is not None
                hasta[n][k] = max(hasta[n][k], -1 if i is None else i)
    for i, p in enumerate(traza["pasos"]):
        cambia = p.get("cambia", {})
        if i > salto and "llamada" not in p:
            pasa(p.get("tras"))
        for n in hasta.keys() & cambia.keys() if i > salto else ():
            for f, (a, b) in enumerate(zip(vars_[n], cambia[n]) if es_tabla(vars_.get(n)) and es_tabla(cambia[n]) else ()):
                for c in [c for c, (x, y) in enumerate(zip(a, b)) if x != y]:
                    hasta[n] = [max(hasta[n][0], f), max(hasta[n][1], c)]
        for n in p.get("quita", ()):
            vars_.pop(n, None)
        vars_.update(cambia)
        if i > salto and not p.get("fin"):
            pasa(p["linea"])
    for n, (f, c) in hasta.items():
        valores = [p["cambia"][n] for p in traza["pasos"] if n in p.get("cambia", {})]
        if min(f, c) < 1 or not all(x for (q, *_), x in se_sabe.items() if q == n) or not all(map(es_tabla, valores)):
            continue
        if max(map(len, valores)) <= f + 3 and max(len(v[0]) for v in valores) <= c + 3:
            continue
        antes = None
        for p in traza["pasos"]:
            if n in p.get("quita", ()):
                antes = None
            if n not in p.get("cambia", {}):
                continue
            nueva = p["cambia"][n] = [x[:c + 1] for x in p["cambia"][n][:f + 1]]
            if nueva == antes and n not in p.get("vuelven", ()):
                del p["cambia"][n]
                if not p["cambia"]:
                    del p["cambia"]
            antes = nueva
