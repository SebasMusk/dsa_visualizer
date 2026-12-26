"""juntas.py — una estructura repartida en varias listas: el grafo de head, nxt y to; el árbol de izq y der; la lista de ne.

En los concursos es muy corriente no usar punteros, sino la posición en unas listas. Quien lee `der[izq[p]]` ve un árbol,
pero en la memoria solo hay números. hechos.py averigua qué papel hace cada lista (ver _repartidas), y aquí, con lo que
valen en cada paso, se monta lo que son entre todas:

    un grafo    una variable más de la traza, con los vecinos de cada vértice: {"head, nxt, to": [[], [[2, 4]], …]}
    un árbol    nodos, como los de punteros: {"3": {"t": …, "c": {"val": 5, "izq": {"@": 1}, "der": null}}}
    una lista   también nodos

Las listas de las que sale dejan de dibujarse una a una, pero siguen ahí: se pueden volver a pedir.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

NADA = "¿?"
MAXIMO = 200                                              # vértices o nodos: más no se podrían leer


def visible(clave: str, cerca: str, variables: Dict[str, Any]) -> Optional[str]:
    """«Grafo.nxt» → «g.nxt», si la que se conoce es «g.head»."""
    if "[]." in clave:                                    # red[].vista: un campo de lo que hay en red
        return clave
    corto, mia = clave.split(".")[-1], cerca.removesuffix("[]")
    pref = mia[:len(mia) - len(mia.split(".")[-1])]
    return next((n for n in (pref + corto, corto, corto + "[]", *variables) if n in variables and (n.removesuffix("[]").split(".")[-1] == corto)), None)


def _lee(vars_: Dict[str, Any], pieza: List[Any], i: int) -> Any:
    """Lo que hay en la posición i de esa pieza: ["arista", ["sig"], cola] → arista[i].sig. None si no está.
    `cola`: lo que hay detrás de lo que ha viajado en la traza, si la lista es más larga."""
    v = vars_.get(pieza[0])
    if not isinstance(v, (list, str)) or i < 0 or i >= len(v) and pieza[2] is None:
        return None
    v = v[i] if i < len(v) else pieza[2]
    for k in pieza[1]:
        if isinstance(v, dict) and k in v or isinstance(v, list) and isinstance(k, int) and k < len(v):
            v = v[k]
        else:
            return None
    return v


def _entero(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _estados(pasos: List[Dict[str, Any]], miran: set):
    """Cada paso, con las variables que hay en él; y si ha cambiado alguna de las que interesan."""
    vars_: Dict[str, Any] = {}
    for p in pasos:
        toca = bool(miran & p.get("cambia", {}).keys()) or any(n in miran for n in p.get("quita", ()))
        for n in p.get("quita", ()):
            vars_.pop(n, None)
        vars_.update(p.get("cambia", {}))
        yield p, vars_, toca


def junta(traza: Dict[str, Any], nombre: str, como: Dict[str, Any]) -> bool:
    """`nombre`: la lista donde se han visto los hechos. True si se ha podido montar."""
    variables, pasos = traza["variables"], traza["pasos"]
    def ve(pieza):
        n = visible(pieza[0], nombre, variables)
        return [n, pieza[1], variables[n].get("cola")] if n else None

    piezas = {k: ve(como[k]) for k in ("sigue", "destino") if k in como}
    piezas |= {f"hijo{i}": ve(q) for i, q in enumerate(como.get("hijos", ()))}
    if None in piezas.values():
        return False
    valores, vuelve = ([q for q in map(ve, como.get(k, ())) if q] for k in ("valores", "vuelve"))
    if como["que"] == "grafo":
        return _grafo(traza, nombre, piezas["sigue"], piezas["destino"], valores, ve(como["residuo"]) if "residuo" in como else None)
    if any(p.get("nodos") for p in pasos):                # ya hay nodos de verdad
        return False
    if como["que"] == "arbol" and _doble(pasos, *piezas.values()):      # izq[der[u]] == u: no es un árbol, es una lista que se recorre en los dos sentidos
        como = {**como, "que": "lista"}
        vuelve, piezas = [piezas["hijo0"]], {"sigue": piezas["hijo1"]}
    cabeza = visible(como["cabeza"], nombre, dict.fromkeys(n for p in pasos for n in p.get("cambia", ()))) if "cabeza" in como else None
    return _nodos(traza, como, list(piezas.values()), valores, vuelve, cabeza, como.get("primero"))


def _doble(pasos: List[Dict[str, Any]], izq: List[Any], der: List[Any]) -> bool:
    si = no = 0
    for p, vars_, toca in _estados(pasos, {izq[0], der[0]}):
        largo = len(vars_[der[0]]) if toca and isinstance(vars_.get(der[0]), list) else 0
        for i in range(1, min(largo, MAXIMO)):
            x = _lee(vars_, der, i)
            if _entero(x) and x > 0 and x != i:
                si, no = si + (_lee(vars_, izq, x) == i), no + (_lee(vars_, izq, x) != i)
    return si > no


def _sin_nadie(pasos: List[Dict[str, Any]], miran: set, piezas: List[List[Any]]) -> int:
    """Qué vale «ninguno»: -1 si sale alguna vez, y si no, 0."""
    for p, vars_, toca in _estados(pasos, miran):
        if toca and any(_lee(vars_, q, i) == -1 for q in piezas for i in range(len(vars_.get(q[0]) or ()) if isinstance(vars_.get(q[0]), list) else 0)):
            return -1
    return 0


def _grafo(traza: Dict[str, Any], cabezas: str, sigue: List[Any], destino: List[Any], valores: List[List[Any]], residuo: Optional[List[Any]]) -> bool:
    pasos, variables = traza["pasos"], traza["variables"]
    todas = list(dict.fromkeys([cabezas, sigue[0], destino[0], *(v[0] for v in valores)]))
    miran, nombre = set(todas), ", ".join(todas)
    nadie, empieza, antes, montados = _sin_nadie(pasos, {cabezas}, [[cabezas, [], None]]), False, None, []
    total = min(variables[cabezas].get("n") or MAXIMO, MAXIMO)      # de int head[100010] solo ha viajado lo que cambia: el último vértice, si de él no sale nada, no está en H
    for p, vars_, toca in _estados(pasos, miran):
        H = vars_.get(cabezas)
        if not toca and antes is not None or not isinstance(H, list) or len(H) > MAXIMO:
            continue
        empieza = empieza or nadie == 0 or nadie in H         # antes del memset(head, -1, …), los ceros no son aristas
        ady: List[List[Any]] = []
        for i in H if empieza else ():
            fila: List[Any] = []
            pasadas = set()
            while _entero(i) and i != nadie and i >= 0 and i not in pasadas and len(fila) < MAXIMO:
                v = _lee(vars_, destino, i)
                if not _entero(v) or not 0 <= v < max(len(H), total):
                    break
                pasadas.add(i)
                if residuo:                                   # una red de flujo: por donde ya no cabe nada no se pasa
                    fila.append({"to": v, "cap": _lee(vars_, residuo, i), **{_llama(q): _lee(vars_, q, i) for q in valores if q != residuo}})
                else:
                    fila.append([v, *(_lee(vars_, q, i) for q in valores)] if valores else v)
                i = _lee(vars_, sigue, i)
            ady.append(fila)
        if any(ady) and ady != antes:
            p.setdefault("cambia", {})[nombre] = antes = ady
            montados.append(ady)
    if antes is None:
        return False
    cuantos = max(1 + (e[0] if isinstance(e, list) else e["to"] if isinstance(e, dict) else e) for ady in montados for fila in ady for e in fila)
    for ady in montados:                                      # con los mismos vértices de principio a fin
        ady += [[] for _ in range(cuantos - len(ady))]
    d = variables[cabezas]
    variables[nombre] = {"tipo": "weighted_adj" if valores else "list", "vista": "grafo", "por": "regla", "motivo": "el código lo recorre como un grafo", "deriva": todas,
                         **{k: d[k] for k in ("visto", "vistos", "grupo", "esperan", "recorre") if k in d}}
    _guarda(variables, todas)
    return True


def _llama(q: List[Any]) -> str:
    """Cómo se llama lo que hay en esa pieza: ["arista", ["peso"]] → peso, ["val", []] → val."""
    return q[1][-1] if q[1] and isinstance(q[1][-1], str) else q[0].split(".")[-1].removesuffix("[]")


def _nodos(traza: Dict[str, Any], como: Dict[str, Any], enlaces: List[List[Any]], valores: List[List[Any]], vuelve: List[List[Any]], cabeza: Optional[str],
           primero: Optional[int] = None) -> bool:
    """`cabeza`: la variable que dice dónde empieza la lista. `primero`: o el nodo, que no guarda nada, del que cuelga."""
    pasos, variables = traza["pasos"], traza["variables"]
    miran = {q[0] for q in enlaces + valores + vuelve} | ({cabeza} if cabeza else set())
    nadie = _sin_nadie(pasos, miran, enlaces)
    claves = ["izq", "der"] if como["que"] == "arbol" else ["sig"]
    de_struct = {q[0] for q in enlaces if q[1] and isinstance(q[1][0], str)}      # tr[p].s[0]: el nodo entero es un struct, con todos sus campos
    titulo = ", ".join(dict.fromkeys(q[0] for q in enlaces + vuelve + valores))
    aparte = {q[1][0] for q in enlaces + vuelve if q[1]}
    antes: Dict[int, Any] = {}
    nacidos: set = set()
    nuevos: List[Any] = []
    recien: Optional[Dict[int, Any]] = None               # los enlaces de un array global de C++ del que aún no se ha usado nada: todo ceros, y «ninguno» es -1
    cogidos: set = set()                                  # los nodos a los que se ha llegado alguna vez
    for p, vars_, toca in _estados(pasos, miran):
        if not toca:
            continue
        largo = max((len(vars_[q[0]]) for q in enlaces + valores if isinstance(vars_.get(q[0]), list)), default=0)
        if largo > MAXIMO * 5:
            return False
        hijos = {i: [_lee(vars_, q, i) for q in enlaces] for i in range(largo)}
        vale = lambda x: _entero(x) and x != nadie and 0 <= x < largo      # noqa: E731
        # Un nodo existe cuando alguien lo enlaza, o cuando se escribe algo en su sitio
        if len(claves) == 2 and any(vale(hs[0]) and hs[0] == hs[1] for hs in hijos.values()):      # los dos lados llevan al mismo sitio: no eran los hijos
            return False
        if recien is None:
            recien = hijos if nadie and hijos and not any(nadie in hs for hs in hijos.values()) else {}
        hechos = {i: hs for i, hs in hijos.items() if hs != recien.get(i)}
        nacidos |= {x for hs in hechos.values() for x in hs if vale(x)} if nadie == 0 or any(nadie in hs for hs in hechos.values()) else set()
        nacidos |= {i for i in hechos if i != nadie and any(vale(x) for x in hechos[i])}
        for q in valores:
            v = vars_.get(q[0])
            if isinstance(v, (list, str)):
                nacidos |= {i for i in range(len(v)) if i != nadie and _lee(vars_, q, i) not in (0, None, NADA, "", "\0", False)}
        empieza = vars_.get(cabeza) if cabeza else _lee(vars_, enlaces[0], primero) if primero is not None else None
        cabezas = [empieza] if not isinstance(empieza, list) else empieza if nadie == 0 or nadie in empieza else []      # una, o una tabla de cabezas
        nacidos |= {x for x in cabezas if vale(x)}
        if recien:                                        # y hasta que no se enlaza, el 0 de un nodo nuevo no lleva a ningún sitio
            cogidos |= {x for hs in [*hechos.values(), cabezas] for x in hs if vale(x)}
            hijos = {i: [None] * len(hs) if i not in hechos and i not in cogidos else hs for i, hs in hijos.items()}
        ahora = {}
        for i in sorted(nacidos):
            if i not in hijos:
                continue
            c = {_llama(q): _lee(vars_, q, i) for q in valores}
            for n in de_struct:
                c.update({k: v for k, v in (_lee(vars_, [n, [], variables[n].get("cola")], i) or {}).items() if not isinstance(v, (list, dict)) and k not in aparte})
            c["nº"] = i
            c.update({k: {"@": x} if vale(x) else None for k, x in zip(claves, hijos[i])})
            c.update({"padre" if como["que"] == "arbol" else "ant": {"@": x} if vale(x) else None for q in vuelve[:1] for x in [_lee(vars_, q, i)]})
            ahora[i] = {"t": titulo, "c": c, "deriva": True}
        if len(ahora) > MAXIMO:
            return False
        if _entero(empieza):                              # los que ya no cuelgan de la cabeza se han quitado de la lista
            i, dentro = empieza, set()
            while i in ahora and i not in dentro:
                dentro.add(i)
                i = hijos[i][0]
            for i in ahora.keys() - dentro:
                ahora[i]["fuera"] = True
        dif = {str(i): n for i, n in ahora.items() if antes.get(i) != n}
        if dif:
            nuevos.append((p, dif))
            antes = ahora
    if not nuevos:
        return False
    for p, dif in nuevos:
        p["nodos"] = {**p.get("nodos", {}), **dif}
    hay = dict.fromkeys(n for p in pasos for n in p.get("cambia", ()))
    for n, lineas in como["nombres"].items():             # la p de izq[p] señala el nodo p
        v = visible(n, enlaces[0][0], hay)
        if v:
            variables.setdefault(v, {})["nodo"] = lineas
    _guarda(variables, sorted({q[0] for q in enlaces + valores + vuelve} | ({cabeza} if cabeza in variables and como["que"] == "lista" and variables[cabeza].get("tipo") == "list" else set())))
    return True


def _guarda(variables: Dict[str, Any], nombres: List[str]) -> None:
    for n in nombres:
        variables[n]["vista"], variables[n]["por"] = "oculta", "junta"
