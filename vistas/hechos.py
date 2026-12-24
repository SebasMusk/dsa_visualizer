"""hechos.py — qué hace el código con cada estructura.

Una lista de enteros puede ser un DSU, un Fenwick o un simple array: el valor no lo dice, pero
el código sí. usos_cpp.py y usos_python.py leen el programa y lo reducen a los mismos «sucesos»;
aquí se miran esos sucesos y se apuntan hechos de cada estructura, da igual cómo se llame:

    comprime        X[x] = busca(X[x])          salta          x = X[x]
    raiz_igual      X[x] == x                   raiz_negativa  X[x] < 0
    lowbit1         i += i & -i                 lowbit0        i |= i + 1
    hijos1          X[2*i], X[2*i+1], i /= 2    hijos0         X[2*i+1], X[2*i+2]
    dos_indices     X[i][j]                     salta2         u = X[u][c]
    fila_crece      X[a].push_back(b)           recorre_fila   for v in X[u]
    vecinos         lo de X[u] sirve de índice  crea_nodo      X[u][c] = ++n
    heapq           heappush(X, …)              crece / mengua push_back / pop_back
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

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
    texto: str = ""                              # lado derecho, sin espacios
    dentro: List[Acceso] = field(default_factory=list)     # accesos que hay en el lado derecho
    linea: int = 0


@dataclass
class Uso:
    hechos: Dict[str, str] = field(default_factory=dict)   # hecho → trozo de código que lo demuestra
    indices: Dict[str, Set[Rango]] = field(default_factory=dict)   # nombres que se usan dentro de X[…], y en qué líneas
    recorre: Dict[str, Set[Rango]] = field(default_factory=dict)   # nombres que toman valores de X[u]
    pares: Dict[Tuple[str, str], Set[Rango]] = field(default_factory=dict)     # (i, j) de X[i][j]

    def une(self, otro: "Uso") -> None:
        self.hechos = {**otro.hechos, **self.hechos}
        for mio, suyo in ((self.indices, otro.indices), (self.recorre, otro.recorre), (self.pares, otro.pares)):
            for k, r in suyo.items():
                mio.setdefault(k, set()).update(r)


NOMBRE = re.compile(r"[A-Za-z_]\w*")
_NO = r"(?<![\w.])"                               # para que `i` no case dentro de `pi` ni de `a.i`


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


def _mitades(v: str, op: str, texto: str) -> Optional[str]:
    """¿Se mueve `v` por un árbol guardado en una lista, o por un Fenwick?"""
    n = re.escape(v)
    if re.search(rf"{_NO}{n}&\(?-{n}\b|{_NO}{n}&\(?~{n}\+1|\b(lowbit|lsb|low)\({n}\)", texto):
        return "lowbit1"
    if op == "|=" and texto == f"{v}+1" or op == "&=" and texto in (f"{v}-1", f"{v}+1") or \
            re.search(rf"{_NO}{n}\|\(?{n}\+1|{_NO}{n}&\(?{n}[+-]1", texto):
        return "lowbit0"
    if op in ("/=", "//=") and texto == "2" or op == ">>=" and texto == "1" or \
            op == "=" and re.fullmatch(rf"\(?{n}(/|//)2\)?|\(?{n}>>1\)?", texto):
        return "hijos1"
    if op == "=" and re.fullmatch(rf"\(?\(?{n}-1\)?(/|//)2\)?|\(?\(?{n}-1\)?>>1\)?", texto):
        return "hijos0"
    return None


_DOBLE = re.compile(r"\(?(?:2\*([A-Za-z_]\w*)|([A-Za-z_]\w*)\*2|([A-Za-z_]\w*)<<1|\(([A-Za-z_]\w*)<<1\))(?:(\+|\|)([12]))?\)?")


def _doble(texto: str) -> Optional[Tuple[str, int]]:
    """'2*v+1' → ('v', 1); None si el texto no es el hijo de un nodo."""
    m = _DOBLE.fullmatch(texto)
    return (next(g for g in m.groups()[:4] if g), int(m.group(6) or 0)) if m else None


def _movimientos(accesos: List[Acceso], cambios) -> List[Tuple[str, Suceso, bool]]:
    """(índice, asignación que recibe, ¿el índice es esa variable y nada más?) sin repetir."""
    res, visto = [], set()
    for a in accesos:
        m = re.fullmatch(r"[-+]*(\w+)([-+]*|[-+|&]=.*)", a.indices[0])
        for v in sorted(set().union(*(nombres(i) for i in a.indices))):
            for s in cambios(v, a):
                sola = bool(m and m.group(1) == v)
                if (v, id(s), sola) not in visto:
                    visto.add((v, id(s), sola))
                    res.append((v, s, sola))
    return res


def reunir(sucesos: List[Suceso]) -> Dict[str, Uso]:
    """Sucesos → qué se sabe de cada estructura."""
    usos: Dict[str, Uso] = {}

    def uso(clave: str) -> Uso:
        return usos.setdefault(clave, Uso())

    def apunta(clave: str, hecho: str, prueba: str) -> None:
        uso(clave).hechos.setdefault(hecho, prueba)

    asigna: Dict[str, List[Suceso]] = {}

    def cambios(v: str, a: Acceso) -> List[Suceso]:
        """Asignaciones a la variable `v` que ve el acceso `a`: las de su misma función."""
        return [s for s in asigna.get(v, []) if a.funcion[0] <= s.linea <= a.funcion[1]]

    for s in sucesos:
        if s.que in ("asigna", "llama") and s.nombre:
            asigna.setdefault(s.nombre, []).append(s)
        for a in ([s.acceso] if s.acceso else []) + s.dentro:
            u = uso(a.clave)
            for i in a.indices:
                for n in nombres(i):
                    u.indices.setdefault(n, set()).add(a.bucle)
            if len(a.indices) >= 2:
                apunta(a.clave, "dos_indices", f"[{a.indices[0]}][{a.indices[1]}]")
                i, j = a.indices[:2]
                if NOMBRE.fullmatch(i) and NOMBRE.fullmatch(j):
                    u.pares.setdefault((i, j), set()).add(a.bucle)

    dobles: Dict[str, Set[int]] = {}
    for clave, u in usos.items():
        accesos = [a for s in sucesos for a in ([s.acceso] if s.acceso else []) + s.dentro if a.clave == clave and a.indices]
        for a in accesos:
            d = _doble(a.indices[0])
            if d:
                dobles.setdefault(clave, set()).add(d[1])
                apunta(clave, "hijos", f"[{a.indices[0]}]")
            if re.search(r"\b\w+\^1\b", a.indices[0]):
                apunta(clave, "hijos1", f"[{a.indices[0]}]")
        # Cómo se mueven las variables que hacen de índice.
        for v, s, sola in _movimientos(accesos, cambios):
            h = _mitades(v, s.op, s.texto) if sola else None              # cnt[n % 2] no es un árbol
            if h:
                apunta(clave, h, f"{v} {s.op} {s.texto}")
            d = _doble(s.texto) if s.op == "=" else None
            if d and (d[0] in u.indices):
                dobles.setdefault(clave, set()).add(d[1])
                apunta(clave, "hijos", f"{v} = {s.texto}")
            for a in s.dentro:
                if a.clave != clave or s.op != "=":
                    continue
                if len(a.indices) == 1 and v in nombres(a.indices[0]) and re.fullmatch(r"[\w.>\-]*\[[^\[\]]*\]", s.texto):
                    apunta(clave, "salta", f"{v} = {s.texto}")
                if len(a.indices) == 2 and v in nombres(a.indices[0]) and s.texto.endswith("]"):
                    apunta(clave, "salta2", f"{v} = {s.texto}")
    for clave, ds in dobles.items():
        apunta(clave, "hijos0" if 2 in ds else "hijos1", usos[clave].hechos.get("hijos", ""))
    for u in usos.values():
        u.hechos.pop("hijos", None)

    for s in sucesos:
        a = s.acceso
        if s.que == "asigna" and a is not None and s.op == "=":
            if len(a.indices) == 1:
                mismos = [b for b in s.dentro if b.clave == a.clave]
                corto = re.escape(a.clave.split(".")[-1])
                if any(re.search(rf"\b{corto}\[", b.indices[0]) for b in mismos) \
                        or any(b.indices == a.indices for b in mismos) and re.search(r"\w+\([^()]*\[", s.texto) and not re.match(r"(std::)?(min|max|abs|gcd|__gcd)\(", s.texto):
                    apunta(a.clave, "comprime", f"[{a.indices[0]}] = {s.texto}")
                if a.indices[0] == s.texto and NOMBRE.fullmatch(s.texto):
                    apunta(a.clave, "identidad", f"[{a.indices[0]}] = {s.texto}")
            elif len(a.indices) == 2 and not s.dentro and "salta2" in usos[a.clave].hechos and re.fullmatch(r"\+\+\w+|\w+\+\+|\(?(int\)?)?\(?[\w.]+\.size\(\)\)?|len\([\w.]+\)|[A-Za-z_][\w.]*(\(\))?", s.texto):
                apunta(a.clave, "crea_nodo", f"[{a.indices[0]}][{a.indices[1]}] = {s.texto}")
        elif s.que == "asigna" and a is not None and s.op in ("+=", "++"):
            apunta(a.clave, "cuenta", f"[{a.indices[0]}] {s.op}")
        elif s.que == "compara" and a is not None and len(a.indices) == 1:
            if s.op in ("==", "!=") and s.texto == a.indices[0]:
                apunta(a.clave, "raiz_igual", f"[{a.indices[0]}] {s.op} {s.texto}")
            elif s.op in ("<", ">=") and s.texto == "0":
                apunta(a.clave, "raiz_negativa", f"[{a.indices[0]}] {s.op} 0")
        elif s.que == "recorre" and a is not None:
            for n in ({s.nombre} if s.nombre else set()) | (nombres(a.indices[0]) if a.indices else set()):
                uso(a.clave).recorre.setdefault(n, set()).add(a.bucle)
            if a.indices:
                apunta(a.clave, "recorre_fila", f"for {s.nombre} : [{a.indices[0]}]")
        elif s.que == "metodo" and a is not None:
            m = s.nombre
            if m == "heapq":
                apunta(a.clave, "heapq", s.texto)
            elif m in ("push_back", "emplace_back", "append", "insert", "add", "emplace"):
                apunta(a.clave, "fila_crece" if a.indices else "crece", f"{m}")
            elif m in ("pop_back", "pop", "popleft", "pop_front"):
                apunta(a.clave, "mengua", f"{m}")
            elif m == "iota":
                apunta(a.clave, "identidad", "iota")
            elif m == "sort":
                apunta(a.clave, "ordena", "sort")
        elif s.que == "llama":                    # busca(X[x]) cuando el parámetro de busca es x
            for b in s.dentro:
                if len(b.indices) == 1 and s.nombre in nombres(b.indices[0]) and re.fullmatch(r"[\w.>\-]*\[[^\[\]]*\]", s.texto):
                    apunta(b.clave, "salta", s.texto)

    # El vecino puede llegar en dos pasos: e = X[u][i] o for e in X[u], y luego v = e.first.
    for clave, u in usos.items():
        for v, ss in asigna.items():
            for s in ss:
                if s.op == "=" and "fila_crece" in u.hechos and re.fullmatch(r"[\w.>\-]*\[[^\[\]]*\]\[[^\[\]]*\](\.first|\[0\]|\.to)?", s.texto):
                    for a in s.dentro:
                        if a.clave == clave:
                            u.hechos.setdefault("recorre_fila", f"{v} = {s.texto}")
                            for n in {v} | nombres(a.indices[0]):
                                u.recorre.setdefault(n, set()).add(a.bucle)
        for v, ss in asigna.items():
            for e, rangos in list(u.recorre.items()):
                if any(s.op == "=" and re.fullmatch(rf"\(?{re.escape(e)}\)?(\.first|\[0\]|\.to|\.v|\.node)", s.texto) and any(r[0] <= s.linea <= r[1] for r in rangos) for s in ss):
                    u.recorre.setdefault(v, set()).update(rangos)

    # Es un grafo si los elementos de una fila sirven a su vez para indexar o para llamar a la función.
    todos = set().union(*(u.indices for u in usos.values())) if usos else set()
    for u in usos.values():
        if "recorre_fila" in u.hechos:
            pasados = {s.texto for s in sucesos if s.que == "llama" and s.nombre in u.indices}
            rec, idx = set(u.recorre), set(u.indices)
            if rec & pasados or (rec & todos) - idx or (rec & idx and "fila_crece" in u.hechos):
                u.hechos.setdefault("vecinos", u.hechos["recorre_fila"])
    return usos
