"""recorte.py — de una lista enorme, qué casillas se enseñan.

En los concursos los arrays se declaran de sobra, `int cnt[1000001]`, y con el ejemplo del enunciado se usan unas pocas
casillas. El trazador manda las 300 primeras, que ni se leen bien ni tienen por qué ser las que importan. Aquí se mira por qué
posiciones pasa el programa en los pasos que se ven:

    seguidas desde el principio     se deja hasta la última que se toca
    sueltas, o muy lejos            si son pocas, se enseñan solo esas: `casillas` dice cuáles son
    un Fenwick                      al sumar se sube hasta el final del array: cuenta dónde se empieza, no por dónde se pasa

Las que quedan más allá de las 300 no están en la traza: `lejos` dice cuáles hacen falta, y el programa se vuelve a ejecutar
pidiéndolas (ver traza.trazar).
"""
from __future__ import annotations

import ast
import re
from functools import lru_cache
from typing import Any, Dict, List, Optional, Set

CABEN = 300                                               # las que manda el trazador
HUECO = 12                                                # si entre dos hay menos, se enseñan también las de en medio
MUCHAS = 90                                               # sueltas, más ya no se leen
SUELTAS = (None, "lista", "barras")                       # los dibujos en los que se pueden dejar huecos
POR_VALOR = ("bosque", "funcional", "grafo")              # aquí lo que hay en una casilla es otra posición


class Lista(list):
    """Una lista de la traza con lo que hay en las casillas que se han pedido aparte, en `lejos`."""
    lejos: List[Any] = []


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
def tocadas(traza: Dict[str, Any]) -> Dict[str, Set[int]]:
    """De cada lista que no ha viajado entera, las posiciones por las que pasa en los pasos que se ven."""
    variables, py = traza["variables"], traza["lenguaje"] != "cpp"
    res: Dict[str, Set[int]] = {}
    por_linea: Dict[int, List[Any]] = {}
    for n, d in variables.items():
        if d.get("n", 0) <= CABEN or d.get("tipo") not in ("list", "tuple_list", "structs", "weighted_adj") or d.get("suelta"):
            continue
        res[n] = set()
        sube = any(s in d.get("senales", ()) for s in ("lowbit0", "lowbit1"))
        for que in (d, *d.get("segun", {}).values()):
            for es, lineas in que.get("accesos", ()):
                for l in lineas:
                    por_linea.setdefault(l, []).append((n, es[0], d["n"], sube))
    if not res:
        return res
    vars_: Dict[str, Any] = {}
    antes: Dict[Any, int] = {}

    def pasa(l: Optional[int], nivel: int) -> None:       # por esa línea, tal como están ahora las variables
        for n, texto, largo, sube in por_linea.get(l or 0, ()):
            k = indice(texto, vars_, py)
            if k is None:
                continue
            k += largo if py and k < 0 else 0
            clave = (n, texto, nivel)
            era = antes.get(clave, -1)
            antes[clave] = k
            if 0 <= k < largo and k != era and not (sube and era >= 0 and k in (era + (era & -era), era | era + 1)):
                res[n].add(k)
    for p in traza["pasos"]:
        cambia, nivel = p.get("cambia", {}), p.get("nivel", 0)
        if "llamada" not in p:
            pasa(p.get("tras"), nivel)                    # la que acaba de correr, con lo que había antes
        for n in res.keys() & cambia.keys() if "salta" not in p else ():
            a, b = vars_.get(n), cambia[n]
            if isinstance(a, list) and isinstance(b, list) and "lowbit" not in " ".join(variables[n].get("senales", ())):
                otras = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
                if len(otras) <= HUECO:                   # ordenarla entera no es pasar por ella
                    res[n].update(otras)
        for n in p.get("quita", ()):
            vars_.pop(n, None)
        vars_.update(cambia)
        if not p.get("fin"):
            pasa(p["linea"], nivel)                       # y la que va a correr
    return {n: t for n, t in res.items() if t}


def _elige(d: Dict[str, Any], tocan: Set[int], van: int, valores: List[list]) -> Optional[List[int]]:
    """Las casillas que se enseñan, o None si se queda como está. `van`: cuántas han viajado."""
    if any(s in d.get("senales", ()) for s in ("lowbit0", "lowbit1")):
        hasta = 1
        while hasta < max(tocan):
            hasta *= 2
        return list(range(min(hasta + 1, d["n"]))) if hasta < van else None
    if d.get("vista") not in SUELTAS or any(isinstance(x, list) for v in valores for x in v[:3]) and d.get("tipo") != "tuple_list":
        hasta = max(tocan)
        if d.get("vista") in POR_VALOR:
            for _ in range(20):
                mas = max((x for v in valores for x in v[:hasta + 1] if isinstance(x, int) and x < d["n"]), default=0)
                if mas <= hasta:
                    break
                hasta = mas
        return list(range(hasta + 1)) if hasta < van else None
    orden, fin = sorted(tocan), 3
    for t in orden:
        if t - fin > HUECO:
            break
        fin = max(fin, t)
    res = list(range(min(fin + 1, d["n"])))
    for t in orden:
        if t > res[-1]:
            res += range(res[-1] + 1, t + 1) if t - res[-1] <= HUECO // 3 else [t]
    return res if len(res) <= MUCHAS or len(res) < van and res[-1] == len(res) - 1 else None


def lejos(traza: Dict[str, Any], tocan: Dict[str, Set[int]]) -> Dict[str, List[int]]:
    """Las casillas que hacen falta y no han viajado: {variable: [posiciones]}."""
    res = {}
    for n, t in tocan.items():
        valores = [p["cambia"][n] for p in traza["pasos"] if isinstance(p.get("cambia", {}).get(n), list)]
        van = max(map(len, valores), default=0)
        quiere = _elige(traza["variables"][n], t, van, valores) if valores else None
        faltan = [k for k in quiere or () if k >= CABEN - 1]
        if faltan:
            res[n] = faltan
    return res


def _al_principio(valores: List[list], cuantas: int) -> List[Any]:
    """Lo primero que se sabe de cada una de las casillas pedidas: en Python no se piden hasta que hacen falta."""
    res: List[Any] = []
    for v in valores:
        res += getattr(v, "lejos", [])[len(res):]
    return res + [None] * (cuantas - len(res))


def _sin_subir(traza: Dict[str, Any], n: str, hasta: int) -> None:
    """for (; i < N; i += i & -i) t[i] += x;   con N = 200000 y ocho números, casi todas las vueltas son por donde ya no se ve nada: se
    dejan en un solo paso."""
    d, py = traza["variables"][n], traza["lenguaje"] != "cpp"
    donde: Dict[int, Any] = {}                            # línea → con qué cuenta se elige la casilla y dónde empieza el bucle
    for es, lineas in d.get("accesos", ()):
        for a, b in d.get("indices", {}).get(re.split(r"\W", es[0])[0], ()):
            donde.update({l: (es[0], a) for l in range(a, b + 1)} if any(a <= l <= b for l in lineas) else {})
    vars_: Dict[str, Any] = {}
    res: List[Dict[str, Any]] = []
    van: List[int] = []                                   # por qué posiciones va el paso que se está juntando
    for p in traza["pasos"]:
        for x in p.get("quita", ()):
            vars_.pop(x, None)
        vars_.update(p.get("cambia", {}))
        texto, linea = donde.get(p.get("tras"), (None, 0)) if not p.keys() & {"llamada", "fin", "salta", "nodos"} else (None, 0)
        k = indice(texto, vars_, py) if texto else None
        if k is None or k <= hasta:
            van = []
            res.append(p)
            continue
        van.append(k)
        if len(van) > 1 and res[-1].get("nivel") == p.get("nivel"):
            q = res[-1]
            q.update({c: x for c, x in p.items() if c not in ("cambia", "quita", "vuelven", "si", "vueltas", "tras")})
            q["cambia"] = {**q.get("cambia", {}), **p.get("cambia", {})}
            if "quita" in p:
                q["quita"] = [*q.get("quita", ()), *p["quita"]]
            if len(set(van)) > 2:
                q["salta"] = [linea, len(set(van)) - 1]   # en la última ya se ha salido
        else:
            van = [k]
            res.append(dict(p))
    for q in res:
        if "salta" in q:
            q.pop("tras", None)
    traza["pasos"][:] = res


def recorta(traza: Dict[str, Any], tocan: Dict[str, Set[int]], pedidas: Dict[str, List[int]]) -> None:
    """Deja en cada lista enorme las casillas que se enseñan. `pedidas`: las que se han traído aparte, en `Lista.lejos`."""
    for n, t in tocan.items():
        d = traza["variables"].get(n)
        pasos = [p for p in traza["pasos"] if isinstance(p.get("cambia", {}).get(n), list)]
        valores = [p["cambia"][n] for p in pasos]
        if not d or not valores:
            continue
        van, trae = max(map(len, valores)), {k: i for i, k in enumerate(pedidas.get(n, ()))}
        quiere = _elige(d, t, van, valores)
        if quiere is None or len(quiere) >= van and not trae:
            continue
        cola = d.get("cola")
        seguidas = quiere[-1] == len(quiere) - 1
        primeras = _al_principio(valores, len(trae))
        antes = None
        for p in traza["pasos"]:
            if n in p.get("quita", ()):
                antes = None
            v = p.get("cambia", {}).get(n)
            if not isinstance(v, list):
                continue
            suyas = getattr(v, "lejos", None) or primeras
            if seguidas:
                nueva = v[:len(quiere)]
            else:
                nueva = [(suyas if trae[k] < len(suyas) else primeras)[trae[k]] if k in trae else v[k] if k < len(v) else cola for k in quiere]
            p["cambia"][n] = nueva
            if nueva == antes and n not in p.get("vuelven", ()):       # lo que ha cambiado no se enseña
                del p["cambia"][n]
                if not p["cambia"]:
                    del p["cambia"]
            antes = nueva
        if not seguidas:
            d["casillas"] = quiere
        elif any(s in d.get("senales", ()) for s in ("lowbit0", "lowbit1")):
            _sin_subir(traza, n, len(quiere) - 1)
