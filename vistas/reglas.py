"""reglas.py — de los hechos de cada estructura a un dibujo.

Son el punto de partida y la vara de medir: lo aprendido del corpus (aprender.py) solo las
sustituye cuando acierta más que ellas en programas que no ha visto.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set, Tuple

from .hechos import Uso

# Los dibujos que puede tener una variable. Los nombres son los de web/dibujos/*.js.
DIBUJOS = ["lista", "barras", "texto", "cola", "pila", "prioridad", "mapa", "tabla", "rejilla", "grafo", "arbol", "bosque", "fenwick",
           "segmentos", "monticulo", "trie", "oculta"]
DIRECCIONES = {"dx", "dy", "dr", "dc", "di", "dj", "dirs", "dir", "moves", "deltas", "dirx", "diry", "movs"}


def forma(v: Any) -> str:
    """'1d', '2d', 'textos'…: lo que se ve sin leer el código."""
    if isinstance(v, str):
        return "suelta" if v in ("¿?", "memoria liberada", "…") else "texto"       # avisos de cpp/viz.cpp, no texto
    if isinstance(v, dict):
        if "@" in v:
            return "puntero"
        vals = list(v.values())
        if vals and any(None in x for x in vals if isinstance(x, list)) and all(isinstance(x, list) and len(x) == 2 and not any(isinstance(y, (list, dict)) for y in x) for x in vals):
            return "mapa_hijos"                           # {nodo: (izquierdo, derecho)}
        return "mapa_listas" if vals and all(isinstance(x, list) for x in vals) else "mapa_mapas" if vals and any(isinstance(x, dict) for x in vals) else "mapa"
    if isinstance(v, list):
        if v and all(isinstance(x, list) for x in v):
            return "2d_desigual" if len({len(x) for x in v}) > 1 else "2d"
        if v and all(isinstance(x, str) and len(x) > 1 for x in v):
            return "textos"
        if v and all(isinstance(x, dict) for x in v):
            return "structs"
        return "1d"
    return "suelta"


def muestras(pasos: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Por variable: la forma de su valor más lleno, cuántas veces cambia y cuánto llega a medir."""
    res: Dict[str, Dict[str, Any]] = {}
    for p in pasos:
        for n, v in p.get("cambia", {}).items():
            m = res.setdefault(n, {"forma": "suelta", "cambios": 0, "largo": 0, "enteros": True, "no_nodos": False})
            f = forma(v)
            t = len(v) if isinstance(v, (list, dict, str)) else 0
            if f != "suelta" and (t >= m["largo"] or m["forma"] == "suelta"):
                m["forma"], m["largo"] = f, max(t, m["largo"])
            if isinstance(v, list) and not all(isinstance(x, int) and not isinstance(x, bool) for x in v):
                m["enteros"] = False
            if f.startswith("2d") and any(not isinstance(x, (list, dict)) and not (isinstance(x, int) and 0 <= x <= len(v)) for fila in v for x in fila):
                m["no_nodos"] = True
            m["cambios"] += 1
    return {n: m for n, m in res.items() if m["forma"] not in ("suelta", "puntero")}


def senales(info: Dict[str, Any], uso: Optional[Uso], muestra: Dict[str, Any]) -> List[str]:
    """Todo lo que se sabe de una variable, en palabras sueltas. Es lo que se guarda en cada contribución."""
    s: Set[str] = {info.get("tipo") or "sin_tipo", muestra["forma"]}
    if uso:
        s |= set(uso.hechos)
    if muestra["cambios"] <= 1:
        s.add("fija")
    if muestra["forma"] == "1d" and not muestra["enteros"]:
        s.add("no_enteros")
    if muestra["forma"] == "2d_desigual" and muestra["no_nodos"]:
        s.add("no_nodos")                                 # lo que hay en sus filas no puede ser un vértice
    return sorted(s)


def regla(nombre: str, senal: Set[str]) -> Tuple[Optional[str], str]:
    """(dibujo, hecho que lo decide). None: que lo decida el visor por la forma del valor."""
    s = set(senal)
    corto = nombre.split(".")[-1].lower()
    lista = "1d" in s and not s & {"deque", "stack", "heap", "set", "str", "heapq"}
    if "fija" in s and corto in DIRECCIONES:
        return "oculta", "fija"
    if "heapq" in s and "1d" in s:
        return "monticulo", "heapq"
    if lista and "no_enteros" not in s:
        for h in ("lowbit1", "lowbit0"):
            if h in s:
                return "fenwick", h
        if "comprime" in s:
            return "bosque", "comprime"
        for h in ("raiz_igual", "raiz_negativa"):
            if h in s and "salta" in s:
                return "bosque", h
    if ("1d" in s or "structs" in s) and not s & {"deque", "stack", "heap", "set", "str", "heapq"}:
        for h in ("hijos1", "hijos0"):
            if h in s:
                return "segmentos", h
    if s & {"2d", "2d_desigual"}:
        if {"salta2", "crea_nodo"} <= s and "2d_desigual" not in s:
            return "trie", "crea_nodo"
        if "vecinos" in s:
            return "grafo", "vecinos"
        if "no_nodos" in s:
            return "rejilla", "no_nodos"
        if "fila_crece" in s and "dos_indices" not in s:
            return None, ""
        if "dos_indices" in s:
            return "rejilla", "dos_indices"
    if "textos" in s and "dos_indices" in s:
        return "rejilla", "dos_indices"
    return None, ""


# Dibujo que elige el visor por la forma cuando no hay regla (copia de porForma() de web/visor.js).
def por_forma(nombre: str, senal: Set[str]) -> str:
    s = set(senal)
    corto = nombre.split(".")[-1]
    if "texto" in s:
        return "texto"
    if "structs" in s:
        return "tabla"
    if "stack" in s or corto in ("stack", "st", "pila"):
        return "pila"
    if "deque" in s or corto in ("queue", "q", "dq", "deque", "cola"):
        return "cola"
    if "heap" in s:
        return "prioridad"
    if s & {"set", "tuple_list", "tuple"}:
        return "lista"
    if "mapa_hijos" in s:
        return "arbol"
    if "weighted_adj" in s or "mapa_listas" in s:
        return "grafo"
    if "mapa" in s:
        return "mapa"
    if "mapa_mapas" in s:
        return "tabla"
    if "2d_desigual" in s:
        return "grafo"
    if "2d" in s:
        return "rejilla"
    return "lista"
