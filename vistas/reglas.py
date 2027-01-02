"""reglas.py — de los hechos de cada estructura a un dibujo.

Son el punto de partida y la vara de medir: lo aprendido del corpus (aprender.py) solo las
sustituye cuando acierta más que ellas en programas que no ha visto.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set, Tuple

from .hechos import Uso

# Los dibujos que puede tener una variable. Los nombres son los de web/dibujos/*.js.
DIBUJOS = ["lista", "barras", "texto", "cola", "pila", "prioridad", "mapa", "tabla", "rejilla", "grafo", "arbol", "bosque", "fenwick",
           "segmentos", "monticulo", "trie", "aristas", "matriz", "bipartito", "funcional", "cubetas", "puntos", "intervalos", "rectas", "oculta"]
DIRECCIONES = {"dx", "dy", "dr", "dc", "di", "dj", "dirs", "dir", "moves", "deltas", "dirx", "diry", "movs"}


def forma(v: Any) -> str:
    """'1d', '2d', 'textos'…: lo que se ve sin leer el código."""
    if isinstance(v, str):
        return "suelta" if v in ("¿?", "memoria liberada", "liberada", "…") else "texto"       # avisos de cpp/viz.cpp, no texto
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
        if v and all(isinstance(x, str) and len(x) > 1 and x != "¿?" for x in v):
            return "textos"
        if v and all(x is None or isinstance(x, dict) and "@" in x for x in v) and any(v):
            return "punteros"
        if v and all(isinstance(x, dict) for x in v):
            return "structs"
        return "1d"
    return "suelta"


def _acaban(v: List[int]) -> bool:
    """¿Saltando de cada posición a la que dice se llega siempre al -1, o a la 0 si se apunta a sí misma, sin dar vueltas?"""
    alto = [0] * len(v)                                   # lo lejos que queda del final
    for i in range(len(v)):
        camino, u = [], i
        while u >= 0 and not alto[u] and v[u] != u:
            alto[u] = len(v) + 1                          # en el camino de ahora
            camino.append(u)
            u = v[u]
        if u > 0 and (v[u] == u or alto[u] > len(v)):
            return False
        for k, x in enumerate(reversed(camino), 1):
            alto[x] = k
    return True


def _desde_uno(v: List[int]) -> bool:
    """Lo mismo con los vértices de 1 a n: el 1 no tiene a nadie encima, y ahí hay un 0. Detrás puede sobrar sitio, lleno de ceros."""
    n = max((i for i, x in enumerate(v) if x), default=0) + 1
    return n > 3 and v[0] == v[1] == 0 and all(0 < x < n for x in v[2:n]) and _acaban(v[:n])


def muestras(pasos: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Por variable: la forma de su valor más lleno, cuántas veces cambia y cuánto llega a medir."""
    res: Dict[str, Dict[str, Any]] = {}
    for p in pasos:
        for n, v in p.get("cambia", {}).items():
            m = res.setdefault(n, {"forma": "suelta", "cambios": 0, "largo": 0, "enteros": True, "no_nodos": False, "parejas": False, "todos": False, "padres": False, "claves": False, "de_dos": False, "largas": False, "pasitos": False, "campos": ()})
            f = forma(v)
            t = len(v) if isinstance(v, (list, dict, str)) else 0
            if f != "suelta" and (t >= m["largo"] or m["forma"] == "suelta"):
                m["forma"], m["largo"] = f, max(t, m["largo"])
            if isinstance(v, list) and not all(isinstance(x, int) and not isinstance(x, bool) or x == "¿?" for x in v):
                m["enteros"] = False
            if f.startswith("2d") and any(not isinstance(x, (list, dict)) and not (isinstance(x, int) and 0 <= x <= len(v)) for fila in v for x in fila):
                m["no_nodos"] = True
            if f in ("2d", "structs"):
                m["parejas"] = all((x if isinstance(x, list) else list(x.values())).__len__() == 2 and all(isinstance(y, (int, float)) and not isinstance(y, bool) for y in (x if isinstance(x, list) else x.values())) for x in v)
            if f in ("mapa_listas", "mapa_hijos"):         # {1: [2, 3], 2: [1], 3: []}: lo que hay en las filas son otras claves
                m["claves"] = all(str(y).lower() in v or str(y) in v for fila in v.values() for x in fila if x is not None for y in [x[0] if isinstance(x, list) and x else x])
                m["de_dos"] = all(len(fila) == 2 for fila in v.values())
                m["largas"] = any(len(fila) > 4 for fila in v.values())        # no caben en una casilla
            if f == "1d" and t > 2 and m["enteros"] and "¿?" not in v:             # ¿lleva cada posición a otra? (de 1 a n, o de 0 a n-1)
                m["todos"] = all(1 <= x < t for x in v[1:]) and v[1:] != list(range(1, t)) or v[0] > 0 and all(0 <= x < t for x in v)
                m["padres"] = -1 in v and all(-1 <= x < t for x in v) and sum(x >= 0 for x in v) > 1 and _acaban(v) or _desde_uno(v)
            if f in ("1d", "2d", "structs") and 1 < t < 10:       # los movimientos de una ficha: 0, 1, -1, 2…
                m["pasitos"] = all(isinstance(y, int) and abs(y) < 3 for x in v for y in (x if isinstance(x, list) else x.values() if isinstance(x, dict) else [x]))
            if not m["campos"] and isinstance(v, list) and v and all(isinstance(x, dict) and "@" not in x for x in v):
                m["campos"] = tuple(v[0])                 # los de un struct
            m["cambios"] += 1
    return {n: m for n, m in res.items() if m["forma"] not in ("suelta", "puntero", "punteros")}


def senales(info: Dict[str, Any], uso: Optional[Uso], muestra: Dict[str, Any]) -> List[str]:
    """Todo lo que se sabe de una variable, en palabras sueltas. Es lo que se guarda en cada contribución."""
    s: Set[str] = {info.get("tipo") or "sin_tipo", muestra["forma"]}
    if uso:
        s |= set(uso.hechos)
    if muestra["cambios"] <= 1:
        s.add("fija")
    if muestra["forma"] == "1d" and not muestra["enteros"]:
        s.add("no_enteros")
    if muestra["forma"] == "2d_desigual" and (muestra["no_nodos"] or "intercambia" in s and "vecinos" not in s or uso and not s & {"vecinos", "fila_crece", "recorre_fila", "bipartito", "matriz"}):
        s.add("no_nodos")                                 # lo que hay en sus filas no puede ser un vértice, o nadie lo usa como tal
    casual = muestra["forma"] == "mapa_listas" and muestra["de_dos"] and not s & {"fila_crece", "recorre_fila"}      # en dos[suma] = {i, j}, que la i sea otra clave no dice nada
    if muestra["forma"] in ("mapa_listas", "mapa_hijos") and uso and (casual or not muestra["claves"]) and not s & {"vecinos", "bipartito", "matriz"}:
        s.add("grupos")                                   # nadie va de una clave a otra: cada una tiene sus datos, y ya está
        if muestra["largas"]:
            s.add("filas_largas")
    if muestra["parejas"]:
        s.add("parejas")                                  # cada elemento son dos números: puede ser un punto
    if muestra["todos"] and "salta" in s:
        s.add("todos_saltan")                             # cada posición lleva a otra: un grafo funcional o una permutación
    if muestra["cambios"] > 1 or not (muestra["pasitos"] or muestra["forma"] == "texto" and muestra["largo"] < 10):
        s.discard("desplaza")                             # se suma a algo, pero no son las direcciones
    if muestra["padres"] and "leida" in s and s & {"salta", "al_padre"}:
        s.add("padres")                                   # cada posición dice quién tiene encima, y -1 si nadie
    return sorted(s)


def regla(nombre: str, senal: Set[str]) -> Tuple[Optional[str], str]:
    """(dibujo, hecho que lo decide). None: que lo decida el visor por la forma del valor."""
    s = set(senal)
    corto = nombre.split(".")[-1].lower()
    lista = "1d" in s and not s & {"deque", "stack", "heap", "set", "str", "heapq"}
    if "desplaza" in s or "fija" in s and corto in DIRECCIONES:
        return "oculta", "desplaza"
    if "heapq" in s and s & {"1d", "tuple_list", "parejas", "structs"}:
        return "monticulo", "heapq"
    if "busca_raiz" in s and ("mapa" in s or "mapa_listas" in s and not s & {"fila_crece", "recorre_fila"}):      # un DSU con nombres, {ana: luis, luis: luis}, o de casillas
        return "bosque", "busca_raiz"
    for h in ("lowbit1", "lowbit0") if lista else ():
        if h in s:
            return "fenwick", h
    if lista and "no_enteros" not in s:
        if "busca_raiz" in s:
            return "bosque", "busca_raiz"
        if "todos_saltan" in s:
            return "funcional", "salta"
        if "padres" in s:
            return "bosque", "salta"
    if "malla" in s and (lista or s & {"mapa", "texto"}) and not s & {"hijos0", "hijos1"}:
        return "rejilla", "malla"
    if lista and "pila_a_mano" in s and not s & {"hijos0", "hijos1"}:      # h[1] = h[n--] también es sacar de un montículo
        return "pila", "pila_a_mano"
    if "aristas" in s and s & {"2d", "structs"}:
        return "aristas", "aristas"
    if "intervalos" in s and s & {"2d", "structs"}:
        return "intervalos", "intervalos"
    if "rectas" in s and not s & {"hijos0", "hijos1", "1d"}:       # en un árbol de Li Chao, cada nodo del árbol tiene la suya
        return "rectas", "rectas"
    if {"geometria", "parejas"} <= s and not s & {"deque", "heap", "set", "heapq", "en_orden"}:
        return "puntos", "geometria"
    if "structs" in s and {"salta2", "crea_nodo"} <= s:
        return "trie", "crea_nodo"
    if s & {"1d", "structs", "2d"} and not s & {"deque", "stack", "heap", "set", "str", "heapq", "vecinos", "bipartito", "matriz", "fila_crece"}:
        for h in ("hijos1", "hijos0"):
            if h in s:                                    # en un árbol de Li Chao también hay swap(r, t[p]), pero r no es de la lista
                return ("monticulo" if "entre_si" in s or "1d" in s and s & {"intercambia", "por_niveles"} else "segmentos"), h
    if "2d_desigual" in s and not s & {"vecinos", "bipartito", "matriz"}:      # una lista en cada nodo: ordenada, o las aristas que viven en su tramo
        for h in ("hijos1", "hijos0"):
            if h in s:
                return "segmentos", h
    if "grupos" in s:
        return ("cubetas" if s & {"fila_crece", "recorre_fila", "crece", "filas_largas"} else "mapa"), "grupos"
    if s & {"1d", "tuple_list"} and not s & {"deque", "stack", "heap", "set", "str"}:      # con structs se ve mejor la tabla, que dice qué es cada dato
        for h, dibujo in (("solo_el_final", "pila"), ("sale_por_delante", "cola")):
            if h in s:
                return dibujo, h
    if lista and "ordena_a_mano" in s and "no_enteros" not in s:
        return "barras", "ordena_a_mano"
    if "de_un_grafo" in s and "2d" in s:                  # [v, cabe]: de cada arista, sus datos en una casilla. Por filas ocuparía más que el grafo
        return "lista", "de_un_grafo"
    if s & {"2d", "2d_desigual"}:
        if {"salta2", "crea_nodo"} <= s and "2d_desigual" not in s:
            return "trie", "crea_nodo"
        for h, dibujo in (("vecinos", "grafo"), ("bipartito", "bipartito"), ("cubetas", "cubetas")):
            if h in s:
                return dibujo, h
        if "matriz" in s and "2d_desigual" not in s:
            return "matriz", "matriz"
        if {"fila_crece", "fila_mengua"} <= s:                # varias pilas, como las torres de Hanoi
            return "cubetas", "fila_mengua"
        for h in ("no_nodos", "filas_ajenas"):
            if h in s:                                    # un triángulo de Pascal o una tabla dispersa son tablas, aunque no todas las filas midan igual
                return "cubetas" if "2d_desigual" in s and ("dos_indices" not in s or s & {"fila_crece", "recorre_fila"}) or "fila_crece" in s and "dos_indices" not in s else "rejilla", h
        if s & {"filas_enteras", "por_filas"} and "recorre_fila" not in s and ("2d_desigual" in s or "fila_crece" in s and "dos_indices" not in s):      # nadie pregunta por la fila de un vértice: se miran todas, una a una
            return "cubetas" if "fila_crece" in s else "rejilla", "filas_enteras" if "filas_enteras" in s else "por_filas"
        if "fila_crece" in s and "dos_indices" not in s:
            return None, ""
        if "dos_indices" in s and not s & {"tuple_list", "deque", "stack", "heap", "set"}:      # a[i][0], si a es una lista de tuplas de Python, es un campo, no una columna
            return "rejilla", "dos_indices"
    if "textos" in s and s & {"dos_indices", "por_filas"}:
        return "rejilla", "dos_indices" if "dos_indices" in s else "por_filas"
    return None, ""


# Dibujo que elige el visor por la forma cuando no hay regla (copia de porForma() de web/visor.js).
def por_forma(nombre: str, senal: Set[str]) -> str:
    s = set(senal)
    corto = nombre.split(".")[-1]
    if "texto" in s:
        return "texto"
    if "structs" in s and not s & {"stack", "deque", "heap"}:
        return "tabla"
    if "heap" in s:
        return "prioridad"
    if "set" in s:
        return "lista"
    if "stack" in s or corto in ("stack", "st", "pila") and "mengua" in s:
        return "pila"
    if "deque" in s or corto in ("queue", "q", "dq", "deque", "cola") and "mengua" in s:
        return "cola"
    if s & {"tuple_list", "tuple"}:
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
