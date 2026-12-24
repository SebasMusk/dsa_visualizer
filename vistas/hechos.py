"""hechos.py — qué hace el código con cada estructura.

Una lista de enteros puede ser un DSU, un Fenwick o un simple array: el valor no lo dice, pero
el código sí. usos_cpp.py y usos_python.py leen el programa y lo reducen a los mismos «sucesos»;
aquí se miran esos sucesos y se apuntan hechos de cada estructura, da igual cómo se llame:

    busca_raiz      while (X[x] != x) x = X[x]; o su versión recursiva, o con X[x] < 0
    lowbit1         i += i & -i                 lowbit0        i |= i + 1
    hijos1          X[v] con X[2*v], X[2*v+1]   hijos0         X[v] con X[2*v+1], X[2*v+2]
    dos_indices     X[i][j]                     salto_binario  X[v][k] = X[X[v][k-1]][k-1]
    crea_nodo       X[u][c] = ++n;  u = X[u][c]
    fila_crece      X[a].push_back(b)           recorre_fila   for v in X[u]
    vecinos         lo que hay en X[u] son vértices, como u
    filas_ajenas    lo que hay en X[u] son otra cosa: consultas, posiciones…
    bipartito       lo de X[u] se empareja con u: Y[v] = u
    aristas         for (a, b, w) in X, y a y b son vértices
    heapq           heappush(X, …)              crece / mengua push_back / pop_back
    salta           x = X[x]                    comprime       X[x] = busca(X[x])
    identidad       X[i] = i                    cuenta         X[i] += …

Las reglas se afinaron leyendo unos 2000 programas de gente distinta: casi todo lo que parece
una rareza de este archivo viene de un caso real.
"""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Set, Tuple

Rango = Tuple[int, int]            # líneas, las dos incluidas


@dataclass
class Acceso:
    """X[i][j] → clave de X y texto de cada índice, sin espacios.

    `bucle` es el bucle más externo que lo contiene (o la función, si no hay): fuera de esas
    líneas, `i` puede ser otra cosa. `funcion` es donde viven las variables que usa."""
    clave: str
    indices: List[str]
    bucle: Rango = (0, 10**9)
    funcion: Rango = (0, 10**9)


@dataclass
class Suceso:
    """Algo que hace el código. `que` es uno de: accede, asigna, compara, recorre, metodo, llama."""
    que: str
    acceso: Optional[Acceso] = None              # sobre qué estructura
    nombre: str = ""                             # variable que recibe el valor, o método
    op: str = ""                                 # =, +=, &=…
    texto: str = ""                              # lado derecho o argumentos, sin espacios
    dentro: List[Acceso] = field(default_factory=list)     # accesos que hay en el lado derecho
    linea: int = 0                               # en una llamada, donde empieza la función llamada
    nombres: List[str] = field(default_factory=list)       # en un recorrido, todos los que reciben algo: for (auto [a, b, w] : X)
    destino: str = ""                            # en una asignación, el lado izquierdo entero: X[v].next[c]


@dataclass
class Uso:
    hechos: Dict[str, str] = field(default_factory=dict)   # hecho → trozo de código que lo demuestra
    indices: Dict[str, Set[Rango]] = field(default_factory=dict)   # nombres que se usan dentro de X[…], y en qué líneas
    recorre: Dict[str, Set[Rango]] = field(default_factory=dict)   # nombres que toman valores de X[u]
    pares: Dict[Tuple[str, str], Set[Rango]] = field(default_factory=dict)     # (i, j) de X[i][j]

    def sin(self, sufijo: str) -> "Uso":
        """Lo mismo, con los nombres sin ese final (ver cpp/arreglos.py)."""
        q = lambda n: n.replace(sufijo, "")      # noqa: E731
        return Uso({h: q(p) for h, p in self.hechos.items()}, {q(n): r for n, r in self.indices.items()}, {q(n): r for n, r in self.recorre.items()},
                   {(q(a), q(b)): r for (a, b), r in self.pares.items()})

    def une(self, otro: "Uso") -> None:
        self.hechos = {**otro.hechos, **self.hechos}
        for mio, suyo in ((self.indices, otro.indices), (self.recorre, otro.recorre), (self.pares, otro.pares)):
            for k, r in suyo.items():
                mio.setdefault(k, set()).update(r)


NOMBRE = re.compile(r"[A-Za-z_]\w*")
_NO = r"(?<![\w.])"                               # para que `i` no case dentro de `pi` ni de `a.i`
_CASILLA = r"[\w.>\-]*\[[^\[\]]*\]"               # X[i], sin nada anidado
_PRIMERO = r"(?:\.first|\[0\]|\.to|\.v|\.node|\.a|\.b|\.nodo|\.dest)?"      # el vértice de una arista con peso


def nombres(texto: str) -> Set[str]:
    """Variables que aparecen sueltas en un índice: en `c-w[i]` solo cuenta `c`."""
    prof, fuera = 0, []
    for ch in texto:
        prof += ch == "["
        fuera.append(ch if prof == 0 else " ")
        prof -= ch == "]"
    s = re.sub(r"'[^']*'|\"[^\"]*\"", lambda m: " " * len(m.group()), "".join(fuera))
    return {m.group() for m in NOMBRE.finditer(s) if texto[m.end():m.end() + 1] not in ("(", "[")
            and not s[max(0, m.start() - 1):m.start()] == "." and not m.group().isupper()} - {"int", "long", "size_t", "self", "this", "len", "sizeof"}


_DOBLE = re.compile(r"\(?(?:2\*([A-Za-z_]\w*)|([A-Za-z_]\w*)\*2|([A-Za-z_]\w*)<<1|\(([A-Za-z_]\w*)<<1\)|\(?([A-Za-z_]\w*)\+\5\)?)(?:([+|^])([12]))?\)?")


def _doble(texto: str) -> Optional[Tuple[str, int]]:
    """'2*v+1' → ('v', 1); None si el texto no es el hijo de un nodo."""
    m = _DOBLE.fullmatch(texto)
    return (next(g for g in m.groups()[:5] if g), int(m.group(7) or 0)) if m else None


def _lowbit(v: str, op: str, texto: str) -> Optional[str]:
    """¿Se mueve `v` como en un Fenwick?"""
    n = re.escape(v)
    if re.search(rf"{_NO}{n}&\(?-{n}\b|{_NO}\(?-{n}\)?&\(?{n}\b|{_NO}{n}&\(?~{n}\+1|{_NO}{n}&\(?{n}\^\(?{n}-1", texto) or op in ("+=", "-=") and re.fullmatch(rf"\w+\({n}\)", texto):      # i += lowbit(i)
        return "lowbit1"
    if op == "|=" and texto == f"{v}+1" or op == "&=" and texto in (f"{v}-1", f"{v}+1") or \
            re.search(rf"{_NO}{n}\|\(?{n}\+1|{_NO}{n}&\(?{n}[+-]1", texto):
        return "lowbit0"
    return None


def _mitad(v: str, op: str, texto: str) -> bool:
    """v /= 2, v >>= 1, v = v / 2…: sube al padre en un árbol guardado en una lista."""
    n = re.escape(v)
    return op in ("/=", "//=") and texto == "2" or op == ">>=" and texto == "1" or op == "=" and bool(re.fullmatch(rf"\(?{n}(/|//)2\)?|\(?{n}>>1\)?", texto))


class _Programa:
    """Los sucesos, ordenados para poder preguntar."""

    def __init__(self, sucesos: List[Suceso]) -> None:
        self.sucesos = sucesos
        self.usos: Dict[str, Uso] = {}
        self.asigna: Dict[str, List[Suceso]] = defaultdict(list)          # por la variable que recibe el valor
        self.accesos: Dict[str, List[Acceso]] = defaultdict(list)
        self.sobre: Dict[str, List[Suceso]] = defaultdict(list)           # lo que se le hace a cada estructura
        for s in sucesos:
            if s.que in ("asigna", "llama") and s.nombre:
                self.asigna[s.nombre].append(s)
            if s.acceso:
                self.sobre[s.acceso.clave].append(s)
            for a in ([s.acceso] if s.acceso else []) + s.dentro:
                self.accesos[a.clave].append(a)
                self.usos.setdefault(a.clave, Uso())

    def apunta(self, clave: str, hecho: str, prueba: str) -> None:
        self.usos[clave].hechos.setdefault(hecho, prueba)

    def cambios(self, v: str, funcion: Rango) -> List[Suceso]:
        """Lo que se le asigna a la variable `v` dentro de esa función (o al llamarla)."""
        return [s for s in self.asigna.get(v, []) if funcion[0] <= s.linea <= funcion[1]]

    def es_contador(self, n: str) -> bool:
        return any(s.op in ("++", "+=") or s.op == "=" and s.texto in (f"{n}+1", f"1+{n}") for s in self.asigna.get(n, []))


# ── Un detector por familia ───────────────────────────────────────────────────
def _indices(p: _Programa) -> None:
    for clave, accesos in p.accesos.items():
        u = p.usos[clave]
        for a in accesos:
            for i in a.indices:
                for n in nombres(i):
                    u.indices.setdefault(n, set()).add(a.bucle)
            if len(a.indices) >= 2:
                p.apunta(clave, "dos_indices", f"[{a.indices[0]}][{a.indices[1]}]")
                i, j = a.indices[:2]
                if NOMBRE.fullmatch(i) and NOMBRE.fullmatch(j):
                    u.pares.setdefault((i, j), set()).add(a.bucle)


def _dsu(p: _Programa) -> None:
    """Un DSU sube de padre en padre hasta una raíz que se reconoce mirando su propia casilla."""
    for clave, sobre in p.sobre.items():
        raices: Dict[Tuple[str, Rango], str] = {}
        for s in sobre:
            a = s.acceso
            if s.que == "compara" and len(a.indices) == 1 and NOMBRE.fullmatch(a.indices[0]):
                x = a.indices[0]
                if s.op in ("==", "!=") and s.texto == x:
                    p.apunta(clave, "raiz_igual", f"[{x}] {s.op} {x}")
                    raices.setdefault((x, a.funcion), f"[{x}] {s.op} {x}")
                elif s.op in ("<", ">=") and s.texto == "0":
                    p.apunta(clave, "raiz_negativa", f"[{x}] {s.op} 0")
                    raices.setdefault((x, a.funcion), f"[{x}] {s.op} 0")
        for a in p.accesos[clave]:
            if len(a.indices) != 1 or not NOMBRE.fullmatch(a.indices[0]):
                continue
            x = a.indices[0]
            for v in {x} | {n for n in p.asigna if n != x} if raices else {x}:
                for s in p.asigna.get(v, []):
                    if a not in s.dentro or s.op != "=":
                        continue
                    baja = s.que == "asigna" and v == x and re.fullmatch(rf"{_CASILLA}|[\w.>\-]*\[{_CASILLA}\]", s.texto)
                    recursiva = s.que == "llama" and s.linea == a.funcion[0] and re.fullmatch(_CASILLA, s.texto)
                    if baja or recursiva:
                        p.apunta(clave, "salta", f"{v} = {s.texto}" if baja else s.texto)
                        if (x, a.funcion) in raices:
                            p.apunta(clave, "busca_raiz", raices[x, a.funcion])
        corto = re.escape(clave.split(".")[-1])
        for s in sobre:
            a = s.acceso
            if s.que == "asigna" and s.op == "=" and len(a.indices) == 1 and any(b.clave == clave for b in s.dentro):
                doble = re.fullmatch(rf"[\w.>\-]*\b{corto}\[[\w.>\-]*\b{corto}\[[^\[\]]*\]\]", s.texto)
                if doble or re.search(r"\w+\([^()]*\[", s.texto) and "busca_raiz" in p.usos[clave].hechos:
                    p.apunta(clave, "comprime", f"[{a.indices[0]}] = {s.texto}")
                    if doble and (a.indices[0], a.funcion) in raices:
                        p.apunta(clave, "busca_raiz", raices[a.indices[0], a.funcion])
            if s.que == "asigna" and s.op == "=" and len(a.indices) == 1 and a.indices[0] == s.texto and NOMBRE.fullmatch(s.texto):
                p.apunta(clave, "identidad", f"[{s.texto}] = {s.texto}")


def _arbol_en_lista(p: _Programa) -> None:
    """Fenwick, árbol de segmentos y montículo: cómo se mueve el índice."""
    for clave, accesos in p.accesos.items():
        dobles: Dict[str, Dict[int, str]] = defaultdict(dict)             # w → {0: "[2*w]", 1: "[2*w+1]"}
        sueltos = {(a.indices[0], r) for a in accesos if a.indices for r in (a.bucle, a.funcion)}
        por_v: Dict[str, Set[Rango]] = defaultdict(set)                   # v → funciones donde aparece X[v]
        for a in accesos:
            if a.indices:
                m = re.fullmatch(r"[-+]*(\w+)([-+]*|[-+|&]=.*)", a.indices[0])
                if m:
                    por_v[m.group(1)].add(a.funcion)
        for a in accesos:
            if not a.indices:
                continue
            i = a.indices[0]
            d = _doble(i)
            if d and ((d[0], a.bucle) in sueltos or any(s.que == "llama" for s in p.cambios(d[0], a.funcion))):
                dobles[d[0]][d[1]] = f"[{i}]"                             # X[2*v], y también X[v] ahí mismo
        for v, funciones in por_v.items():
            cambios = list({id(s): s for f in funciones for s in p.cambios(v, f)}.values())
            for s in cambios:
                h = _lowbit(v, s.op, s.texto)
                if h:
                    p.apunta(clave, h, f"{v} {s.op} {s.texto}")
                d = _doble(s.texto) if s.op == "=" else None
                if d and d[0] in por_v and not (s.que == "asigna" and v != d[0] and any(q.op == "+=" and q.texto == d[0] for q in p.asigna[v])):       # j = 2*i; j += i es una criba
                    dobles[d[0]][d[1]] = f"{v} = {s.texto}"
                    for mas in p.accesos[clave]:                          # hijo = 2*i, y luego X[hijo+1]
                        if mas.indices and mas.indices[0] in (f"{v}+1", f"{v}|1", f"{v}^1", f"1+{v}"):
                            dobles[d[0]][d[1] + 1] = f"[{mas.indices[0]}]"
                    for t in p.asigna.values():
                        for q in t:
                            if q.op == "=" and q.texto in (f"{v}+1", f"{v}|1", f"{v}^1") or q.op == "++" and q.nombre == v:
                                dobles[d[0]][d[1] + 1] = f"{q.nombre} = {q.texto}" if q.texto else f"{v}++"
                if _mitad(v, s.op, s.texto):
                    par = any(q.op == "+=" and re.fullmatch(r"[A-Za-z_]\w*(\.size\(\))?|len\(\w+\)", q.texto) for q in cambios) or next((a.indices[0] for a in accesos if a.indices and re.fullmatch(rf"\(?{re.escape(v)}\^1\)?|\(?1\^{re.escape(v)}\)?|\(?2\*{re.escape(v)}(\+1)?\)?|\(?{re.escape(v)}<<1(\|1)?\)?", a.indices[0])), None)
                    if par:
                        p.apunta(clave, "hijos1", f"{v} {s.op} {s.texto}")
        for w, hs in dobles.items():
            if 1 in hs and (0 in hs or 2 in hs):
                p.apunta(clave, "hijos0" if 2 in hs and 0 not in hs else "hijos1", hs[1])


def _trie_de_structs(p: _Programa) -> None:
    """vector<Nodo> t;  u = t[u].next[c];  t[u].next[c] = t.size()"""
    hijo = re.compile(r"([\w.>\-]*?)(\w+)\[([^\[\]]*)\]\.(\w+)\[(.*)\]")
    baja, crea = {}, {}
    for s in p.sucesos:
        if s.que == "asigna" and s.op == "=":
            m = hijo.fullmatch(s.texto)
            if m and s.nombre in nombres(m.group(3)):
                baja[m.group(2)] = f"{s.nombre} = {s.texto}"
            m = hijo.fullmatch(s.destino)
            if m and not s.dentro and (re.fullmatch(r"\+\+[\w.]+|[\w.]+\+\+|(\(int\))?\(?[\w.]+\.size\(\)\)?|len\([\w.]+\)|\w+\([^()]*\)", s.texto) or NOMBRE.fullmatch(s.texto) and p.es_contador(s.texto)):
                crea[m.group(2)] = f"{s.destino} = {s.texto}"
    for clave in p.usos:
        n = clave.split(".")[-1]
        if n in baja and n in crea:
            p.apunta(clave, "salta2", baja[n])
            p.apunta(clave, "crea_nodo", crea[n])


def _dos_dimensiones(p: _Programa) -> None:
    """Trie y tabla de saltos: u = X[u][c] se escribe igual en los dos, pero solo el trie crea nodos."""
    for clave, sobre in p.sobre.items():
        corto = re.escape(clave.split(".")[-1])
        for s in sobre:
            if s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 2 and re.search(rf"\b{corto}\[[\w.>\-]*\b{corto}\[", s.texto):
                p.apunta(clave, "salto_binario", f"[{s.acceso.indices[0]}][{s.acceso.indices[1]}] = {s.texto}")
        for v, ss in p.asigna.items():
            for s in ss:
                if s.op == "=" and any(a.clave == clave and len(a.indices) == 2 and v in nombres(a.indices[0]) for a in s.dentro) and s.texto.endswith("]"):
                    p.apunta(clave, "salta2", f"{v} = {s.texto}")
        u = p.usos[clave].hechos
        if "salta2" in u and "salto_binario" not in u:
            for s in sobre:
                if s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 2 and not s.dentro and (
                        re.fullmatch(r"\+\+[\w.]+|[\w.]+\+\+|\(?(int\)?)?\(?[\w.]+\.size\(\)\)?|len\([\w.]+\)|\w+\([^()]*\)", s.texto) or NOMBRE.fullmatch(s.texto) and p.es_contador(s.texto)):
                    p.apunta(clave, "crea_nodo", f"[{s.acceso.indices[0]}][{s.acceso.indices[1]}] = {s.texto}")


def _otros(p: _Programa) -> None:
    for clave, sobre in p.sobre.items():
        for s in sobre:
            a, m = s.acceso, s.nombre
            if s.que == "asigna" and s.op in ("+=", "++") and a.indices:
                p.apunta(clave, "cuenta", f"[{a.indices[0]}] {s.op}")
            elif s.que == "recorre":
                for n in ({s.nombre} if s.nombre else set()) | (nombres(a.indices[0]) if a.indices else set()):
                    p.usos[clave].recorre.setdefault(n, set()).add(a.bucle)
                if a.indices:
                    p.apunta(clave, "recorre_fila", f"for {s.nombre} : [{a.indices[0]}]")
            elif s.que == "metodo":
                if m == "heapq":
                    p.apunta(clave, "heapq", s.texto)
                elif m in ("push_back", "emplace_back", "append", "insert", "add", "emplace", "push_front", "appendleft"):
                    p.apunta(clave, "fila_crece" if a.indices else "crece", m)
                elif m in ("pop_back", "pop", "popleft", "pop_front"):
                    p.apunta(clave, "mengua", m)
                elif m == "iota":
                    p.apunta(clave, "identidad", "iota")
                elif m == "sort":
                    p.apunta(clave, "ordena", "sort")


def _grafos(p: _Programa) -> None:
    """vector<vector<int>> puede ser un grafo o consultas agrupadas: ¿es lo de X[u] de la misma clase que u?"""
    for clave, u in p.usos.items():
        # El vecino puede llegar en dos pasos: e = X[u][i] o for e in X[u], y luego v = e.first.
        for v, ss in p.asigna.items():
            for s in ss:
                if s.op == "=" and "fila_crece" in u.hechos and re.fullmatch(rf"\(?[\w.>\-]*\[[^\[\]]*\](\[[^\[\]]*\]|\.(back|front|top|pop)\(\)){_PRIMERO}\)?", s.texto):
                    for a in s.dentro:
                        if a.clave == clave and len(a.indices) == (2 if s.texto.count("[") > 1 else 1):
                            p.apunta(clave, "recorre_fila", f"{v} = {s.texto}")
                            for n in {v} | nombres(a.indices[0]):
                                u.recorre.setdefault(n, set()).add(a.bucle)
        for v, ss in p.asigna.items():
            for e, rangos in list(u.recorre.items()):
                if any(s.op == "=" and re.fullmatch(rf"\(?{re.escape(e)}\)?{_PRIMERO[:-1]}", s.texto) and any(r[0] <= s.linea <= r[1] for r in rangos) for s in ss):
                    u.recorre.setdefault(v, set()).update(rangos)

    empuja: Dict[str, Set[str]] = defaultdict(set)                        # contenedor → nombres que se le meten
    for clave, sobre in p.sobre.items():
        for s in sobre:
            if s.que == "metodo" and not s.acceso.indices and s.texto:
                empuja[clave] |= nombres(re.sub(r"[{}()]", " ", s.texto))
    for clave, u in p.usos.items():
        filas = [(a.indices[0], s) for s in p.sobre[clave] for a in [s.acceso] if s.que == "metodo" and len(a.indices) == 1 and "fila_crece" in u.hechos and s.texto]
        for i, s in filas:                                                # X[a].push_back(b) y X[b].push_back(a)
            for j, t in filas:
                if i != j and re.match(rf"[{{(]*{re.escape(j)}(\b|$)", s.texto) and re.match(rf"[{{(]*{re.escape(i)}(\b|$)", t.texto):
                    p.apunta(clave, "vecinos", f"[{i}].{s.nombre}({s.texto})")
        if "recorre_fila" not in u.hechos:
            continue
        idx = {n for a in p.accesos[clave] if a.indices for n in nombres(a.indices[0])}
        rec = set(u.recorre) - {n for s in p.sobre[clave] if s.que == "recorre" and s.acceso.indices for n in nombres(s.acceso.indices[0])} or set(u.recorre)
        prueba = u.hechos["recorre_fila"]
        por_v = lambda ts: any(re.fullmatch(rf"\(?{re.escape(v)}\)?{_PRIMERO}", t) for t in ts for v in rec)      # noqa: E731
        ajena, variable = False, any(s.que == "recorre" and s.acceso.indices and nombres(s.acceso.indices[0]) for s in p.sobre[clave])
        if rec & idx or por_v(s.texto for n in idx for s in p.asigna.get(n, []) if s.que == "llama"):
            p.apunta(clave, "vecinos", prueba)
            continue
        partes = {n: {s.acceso.bucle} for s in p.sobre[clave] if s.que == "recorre" and s.acceso.indices for n in s.nombres}      # (l, id) de una consulta
        for otra, w in p.usos.items():
            if otra != clave and set(w.indices) & rec and any(_pisan(w.indices[n], u.recorre[n]) for n in set(w.indices) & rec):
                if set(w.indices) & idx:
                    p.apunta(clave, "vecinos", prueba)
                ajena = True
            ajena |= otra != clave and any(n in partes and _pisan(w.indices[n], partes[n]) for n in w.indices)
        for cont, metidos in empuja.items():                              # q.push(v) … u = q.front()
            corto = cont.split(".")[-1]
            if metidos & rec and any(re.search(rf"\b{re.escape(corto)}\.(front|top|back|popleft|pop)\(|\b{re.escape(corto)}\[|\*{re.escape(corto)}\.r?begin\(|heappop\({re.escape(corto)}", s.texto) for n in idx for s in p.asigna.get(n, [])):
                p.apunta(clave, "vecinos", prueba)
        if "vecinos" in u.hechos:
            continue
        for s in p.sucesos:                                               # pareja[v] = u: los dos lados de un grafo bipartito
            if s.que == "asigna" and s.op == "=" and s.acceso and len(s.acceso.indices) == 1 and s.acceso.indices[0] in rec and s.texto in idx and _pisan([s.acceso.bucle], u.recorre[s.acceso.indices[0]]):
                p.apunta(clave, "bipartito", f"{s.destino} = {s.texto}")
        if ajena and variable and "bipartito" not in u.hechos:
            p.apunta(clave, "filas_ajenas", prueba)


def _aristas(p: _Programa) -> None:
    """for (auto [a, b, w] : X) con a y b en el mismo papel: dist[a] y dist[b], une(a, b), find(a) != find(b)…"""
    llamadas: Dict[int, Set[str]] = defaultdict(set)                      # función llamada → con qué
    for s in p.sucesos:
        if s.que == "llama":
            llamadas[s.linea].add(s.texto)
    for clave, sobre in p.sobre.items():
        for s in sobre:
            if s.que != "recorre" or s.acceso.indices:
                continue
            e = re.escape(s.nombre)
            campos = {t for w in p.accesos.values() for a in w for t in a.indices if re.fullmatch(rf"{e}(\.\w+|\[\d\])+", t)} | \
                {t for ts in llamadas.values() for t in ts if re.fullmatch(rf"{e}(\.\w+|\[\d\])+", t)}
            papeles = set(s.nombres) if len(s.nombres) > 1 else campos
            for grupo in [{a.indices[0] for a in w if a.indices and _pisan([a.bucle], [s.acceso.bucle])} for k, w in p.accesos.items() if k != clave] + list(llamadas.values()):
                if len(papeles & grupo) >= 2:
                    p.apunta(clave, "aristas", " y ".join(sorted(papeles & grupo)[:2]))


def _pisan(a: Iterable[Rango], b: Iterable[Rango]) -> bool:
    return any(x[0] <= y[1] and y[0] <= x[1] for x in a for y in b)


def reunir(sucesos: List[Suceso]) -> Dict[str, Uso]:
    """Sucesos → qué se sabe de cada estructura."""
    p = _Programa(sucesos)
    for detector in (_indices, _dsu, _arbol_en_lista, _dos_dimensiones, _trie_de_structs, _otros, _grafos, _aristas):
        detector(p)
    return p.usos
