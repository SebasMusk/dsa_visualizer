"""hechos.py — qué hace el código con cada estructura.

Una lista de enteros puede ser un DSU, un Fenwick o un simple array: el valor no lo dice, pero
el código sí. usos_cpp.py y usos_python.py leen el programa y lo reducen a los mismos «sucesos»;
aquí se miran esos sucesos y se apuntan hechos de cada estructura, da igual cómo se llame:

    busca_raiz      while (X[x] != x) x = X[x]; o su versión recursiva, o con X[x] < 0
    lowbit1         i += i & -i                 lowbit0        i |= i + 1
    hijos1          X[v] con X[2*v], X[2*v+1]   hijos0         X[v] con X[2*v+1], X[2*v+2]
    por_niveles     además, nadie escribe en X: es un árbol que viene hecho
    dos_indices     X[i][j]                     salto_binario  X[v][k] = X[X[v][k-1]][k-1]
    crea_nodo       X[u][c] = ++n;  u = X[u][c]
    fila_crece      X[a].push_back(b)           recorre_fila   for v in X[u]
    fila_mengua     X[u].pop_back()             fila_borra     X[u].erase(v)
    vecinos         lo que hay en X[u] son vértices, como u
    filas_ajenas    lo que hay en X[u] son otra cosa: consultas, posiciones…
    bipartito       lo de X[u] se empareja con u: Y[v] = u
    aristas         for (a, b, w) in X, y a y b son vértices
    matriz          X[u][v] dice si hay arista entre u y v
    cubetas         X[h(x)].push_back(x): una tabla hash
    intervalos      for (l, r) in X: if (l >= fin) fin = r
    rectas          X[i].k * x + X[i].b: cada elemento es la recta y = k·x + b
    geometria       el programa multiplica diferencias de coordenadas
    heapq           heappush(X, …)              crece / mengua push_back / pop_back
    salta           x = X[x]                    comprime       X[x] = busca(X[x])
    al_padre        t[X[i]] += t[i]: cada uno le pasa lo suyo al que tiene encima
    leida           además, X viene de la entrada y el programa no tiene grafos: X es el árbol
    pila_a_mano     X[n++] = x  y  X[--n]       cola_a_mano    X[fin++] = x  y  X[ini++], con ini < fin
    identidad       X[i] = i                    cuenta         X[i] += …
    estrella        for (i = X[u]; i; i = sig[i]) y a[i] es un vértice: las listas de vecinos, en arrays
    seguidos        X[i] y X[i+1] a la vez      da_la_vuelta   X[(i+1) % n]
    malla           X[i*m + j]: una tabla en una lista, una fila detrás de otra
    desplaza        lo de X solo se suma a algo: nx = x + X[d]. Con números pequeños, son las direcciones
    intercambia     swap(X[i], y)               ordena_a_mano  además, compara X[i] con X[j]
    entre_si        swap(X[i], X[j])
    solo_el_final   X solo se toca por el final: append, pop() y X[-1]
    sale_por_delante  se mete por detrás y se saca con pop(0)
    por_filas       for fila in X: … fila[j]    filas_enteras  for fila in X: for y in fila
    en_orden        insort(X, v)                de_un_grafo    X[i], con i en g[u]: las aristas, que ya se ven en el grafo

Las reglas se afinaron leyendo unos 2000 programas de gente distinta: casi todo lo que parece
una rareza de este archivo viene de un caso real.
"""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field, replace
from typing import Any, Callable, Dict, Iterable, List, Optional, Set, Tuple

Rango = Tuple[int, int]            # líneas, las dos incluidas

ESTRICTO = False                   # en las pruebas, un fallo de aquí se ve. En el editor, el programa se dibuja con las pistas que haya


def sin_fallar(f: Callable[..., Any], *args: Any, si_falla: Any = None) -> Any:
    try:
        return f(*args)
    except Exception:
        if ESTRICTO:
            raise
        return si_falla


@dataclass
class Acceso:
    """X[i][j] → clave de X y texto de cada índice, sin espacios.

    `bucle` es el bucle más externo que lo contiene (o la función, si no hay): fuera de esas
    líneas, `i` puede ser otra cosa. `funcion` es donde viven las variables que usa."""
    clave: str
    indices: List[str]
    bucle: Rango = (0, 10**9)
    funcion: Rango = (0, 10**9)
    linea: int = 0
    de: str = ""                                 # si X es el campo de un objeto, de cuál: this.t, otro.t. «?» si no se sabe


@dataclass
class Suceso:
    """Algo que hace el código. `que` es uno de: accede, asigna, campo (X[i].sig = …), compara, recorre, metodo, llama, rama (una función que se
    llama a sí misma dentro de un «for»: en `nombres`, por dónde va)."""
    que: str
    acceso: Optional[Acceso] = None              # sobre qué estructura
    nombre: str = ""                             # variable que recibe el valor, o método
    op: str = ""                                 # =, +=, &=…
    texto: str = ""                              # lado derecho o argumentos, sin espacios
    dentro: List[Acceso] = field(default_factory=list)     # accesos que hay en el lado derecho
    linea: int = 0                               # en una llamada, donde empieza la función llamada; en lo que va con `acceso`, puede faltar
    nombres: List[str] = field(default_factory=list)       # en un recorrido, todos los que reciben algo: for (auto [a, b, w] : X)
    destino: str = ""                            # en una asignación, el lado izquierdo entero: X[v].next[c]
    desde: int = 0                               # en una llamada, la línea que llama
    funcion: Rango = (0, 10**9)                  # y la función desde la que se llama, o en la que se asigna
    vuelta: Rango = (0, 10**9)                   # en una asignación, el bucle más interior en el que está (o la función, si no hay)
    hasta: int = 0                               # en un «for x in X», la última línea del bucle, si va elemento a elemento y en orden
    orden: Tuple[str, int] = ("0", 1)            # y en qué posición empieza (negativa, desde el final) y cuánto avanza: ("1", 1) en X[1:]


@dataclass
class Uso:
    hechos: Dict[str, str] = field(default_factory=dict)   # hecho → trozo de código que lo demuestra
    indices: Dict[str, Set[Rango]] = field(default_factory=dict)   # nombres que se usan dentro de X[…], y en qué líneas
    recorre: Dict[str, Set[Rango]] = field(default_factory=dict)   # nombres que toman valores de X[u]
    vueltas: Set[Tuple[Tuple[str, ...], Rango, Tuple[str, ...], Tuple[str, int]]] = field(default_factory=set)  # «for x in X[i]»: (x,), sus líneas, (i,) y el orden
    casillas: Dict[Tuple[str, ...], Set[Tuple[int, Rango]]] = field(default_factory=dict)      # ("i-1", "j") de X[i-1][j] → línea y bucle
    datos: Dict[str, Any] = field(default_factory=dict)    # lo que el dibujo necesita saber: qué campo es el vértice…
    por: Dict[str, "Uso"] = field(default_factory=dict)    # del campo de una clase, qué se hace con el de cada objeto: {"this.t": …, "otro.t": …}
    donde: Set[Rango] = field(default_factory=set)         # y en cada uno de esos, en qué funciones se usa

    def sin(self, sufijo: str) -> "Uso":
        """Lo mismo, con los nombres sin ese final (ver cpp/arreglos.py)."""
        q = lambda n: n.replace(sufijo, "")      # noqa: E731
        return Uso({h: q(p) for h, p in self.hechos.items()}, {q(n): r for n, r in self.indices.items()}, {q(n): r for n, r in self.recorre.items()},
                   {(tuple(map(q, n)), r, tuple(map(q, e)), o) for n, r, e, o in self.vueltas}, {tuple(map(q, e)): r for e, r in self.casillas.items()}, self.datos,
                   {k: u.sin(sufijo) for k, u in self.por.items()}, self.donde)

    def une(self, otro: "Uso") -> None:
        listas = {k: [x for u in (self, otro) for x in u.datos.get(k, [])] for k in ("trozos", "llaman")}      # cada función, con los nombres que ella le da
        self.hechos, self.datos, self.vueltas = {**otro.hechos, **self.hechos}, {**otro.datos, **self.datos}, self.vueltas | otro.vueltas
        for k, xs in listas.items():
            if xs:
                self.datos[k] = [x for i, x in enumerate(xs) if x not in xs[:i]]
        for mio, suyo in ((self.indices, otro.indices), (self.recorre, otro.recorre), (self.casillas, otro.casillas)):
            for k, r in suyo.items():
                mio.setdefault(k, set()).update(r)
        for k, u in otro.por.items():
            self.por.setdefault(k, Uso()).une(u)
        self.donde |= otro.donde

    @property
    def pares(self) -> Dict[Tuple[str, str], Set[Rango]]:
        """Las parejas de nombres que indexan dos dimensiones: (i, j) de X[i][j]."""
        res: Dict[Tuple[str, str], Set[Rango]] = defaultdict(set)
        for es, sitios in self.casillas.items():
            if len(es) > 1 and all(map(NOMBRE.fullmatch, es[:2])):
                res[es[:2]] |= {b for _, b in sitios}
        return dict(res)

    def senala(self, quietas: Set[str]) -> Dict[str, Any]:
        """Qué casillas hay que marcar, y cuándo. `quietas`: variables que nunca cambian, como la n.

        `indices` y `pares` son los que van señalando mientras dura el bucle: la i de X[i]. `accesos`, las
        casillas que toca cada línea: X[i - peso] solo se marca cuando le toca a esa línea."""
        indices: Dict[str, Set[Rango]] = defaultdict(set)
        pares: Dict[Tuple[str, str], Set[Rango]] = defaultdict(set)
        accesos: Dict[Tuple[str, ...], Set[int]] = defaultdict(set)
        solos = {_SUBE.sub("", e) for es in self.casillas for e in es if NOMBRE.fullmatch(_SUBE.sub("", e))}
        juntos = {es for es in self.pares if not {*es} <= quietas}
        for es, sitios in self.casillas.items():
            sitios = {s for s in sitios if len(es) > 1 or not any(len(x) > 1 and x[0] == es[0] and s in y for x, y in self.casillas.items())}      # de X[i][j] no cuenta también X[i]
            if not sitios:
                continue
            es, bucles = es[:2], {b for _, b in sitios}
            nom = [_mueven(e) for e in es]
            vivos = [n - quietas for n in nom]
            if len(es) == 2:
                if es in juntos or not juntos and all(len(n) < 2 and _LLANO.fullmatch(e) for n, e in zip(nom, es)) and all(nom) and any(vivos):
                    pares[es] |= bucles
            accesos[es] |= {linea for linea, _ in sitios if linea}
            for e, n, v in zip(es, nom, vivos):
                e = _SUBE.sub("", e)                                      # pila[tope++]: el que señala es tope
                if v and (NOMBRE.fullmatch(e) or len(es) == 1 and len(n) == 1 and not n & solos and _LLANO.fullmatch(e)):      # si solo se usa X[i-1], lo que señala es i-1
                    indices[e] |= bucles
        return {"indices": dict(indices), "pares": dict(pares), "accesos": dict(accesos)}


NOMBRE = re.compile(r"[A-Za-z_]\w*")
_NO = r"(?<![\w.])"                               # para que `i` no case dentro de `pi` ni de `a.i`
_CASILLA = r"[\w.>\-]*\[[^\[\]]*\]"               # X[i], sin nada anidado
_INDICE = r"\[(?:[^\[\]]|\[[^\[\]]*\])*\]"            # [i], y también [sig[u]++]
_GET = re.compile(r"^(?:std::)?get<(\d)>\((.+)\)$")     # get<1>(e): lo mismo que e[1]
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


_SUBE = re.compile(r"\+\+|--")
_LLANO = re.compile(r"[\w+*-]+")                    # i, i-1, 2*i: sin nada que buscar en otro sitio


def _mueven(texto: str) -> Set[str]:
    """Variables de las que depende la casilla. En `m ^ (1 << b)`, solo `m`: `b` es un bit, no un sitio."""
    return nombres(re.sub(r"\b1(?:[uU]?[lL]*)<<(\w+|\([^()]*\))", "1", texto))


_DOBLE = re.compile(r"\(?(?:2\*([A-Za-z_]\w*)|([A-Za-z_]\w*)\*2|([A-Za-z_]\w*)<<1|\(([A-Za-z_]\w*)<<1\)|\(?([A-Za-z_]\w*)\+\5\)?)(?:([+|^])([12]))?\)?")


def _doble(texto: str) -> Optional[Tuple[str, int]]:
    """'2*v+1' → ('v', 1); None si el texto no es el hijo de un nodo."""
    m = _DOBLE.fullmatch(texto)
    return (next(g for g in m.groups()[:5] if g), int(m.group(7) or 0)) if m else None


def _lowbit(v: str, op: str, texto: str) -> Optional[str]:
    """¿Se mueve `v` como en un Fenwick? «lowbit1», si empieza en 1; «lowbit0», si en 0; «lowbit», si eso solo no lo dice: i &= i - 1 se hace en los dos."""
    n = re.escape(v)
    if re.search(rf"{_NO}{n}&\(?-{n}\b|{_NO}\(?-{n}\)?&\(?{n}\b|{_NO}{n}&\(?~{n}\+1|{_NO}{n}&\(?{n}\^\(?{n}-1", texto) or op in ("+=", "-=") and re.fullmatch(rf"\w+\({n}\)", texto):      # i += lowbit(i)
        return "lowbit1"
    if op in ("|=", "&=") and texto == f"{v}+1" or re.search(rf"{_NO}{n}[|&]\(?{n}\+1", texto):
        return "lowbit0"
    return "lowbit" if op == "&=" and texto == f"{v}-1" or re.search(rf"{_NO}{n}&\(?{n}-1", texto) else None


def _mitad(v: str, op: str, texto: str) -> bool:
    """v /= 2, v >>= 1, v = v / 2…: sube al padre en un árbol guardado en una lista."""
    n = re.escape(v)
    return op in ("/=", "//=") and texto == "2" or op == ">>=" and texto == "1" or op == "=" and bool(re.fullmatch(rf"\(?{n}(/|//)2\)?|\(?{n}>>1\)?", texto))


# Las funciones de una línea que solo hacen una cuenta: int izq(int i) { return 2*i + 1; }, #define izq(i) (2*i + 1), izq = lambda i: 2*i + 1
_ATAJOS = [(re.compile(r"(?<![\w.])(\w+)\(([^(){};=]*)\)\s*(?:const)?\s*\{\s*return\b\s*([^;{}]+);\s*\}"), -1),
           (re.compile(r"(?<![\w.])(\w+)=\[[^\]]*\]\(([^(){};]*)\)\s*(?:->\s*\w+)?\s*\{\s*return\b\s*([^;{}]+);\s*\}"), -1),
           (re.compile(r"\bdef (\w+)\((?:self,?)?([^()]*)\)(?:->\w+)?:\s*return (.+)"), 0),
           (re.compile(r"(?<![\w.])(\w+)=lambda ([\w,]*):(.+)"), 0)]
_MACRO = re.compile(r"^[ \t]*#[ \t]*define[ \t]+(\w+)(?:\(([\w, \t]*)\))?[ \t]+(.+?)[ \t]*(?://.*)?$", re.M)
_SOLO_CUENTAS = re.compile(r"(?:\d+|(?<![\w)])[A-Za-z_]\w*(?!\()|<<|>>|[-+*/%&|^~()])+")


def _sin_parentesis(t: str) -> str:
    """'(2*i+1)' → '2*i+1'"""
    while t.startswith("(") and t.endswith(")"):
        prof = 0
        for i, ch in enumerate(t):
            prof += (ch == "(") - (ch == ")")
            if prof == 0:
                break
        if i < len(t) - 1:
            break
        t = t[1:-1]
    return t


def atajos(codigo: str) -> Dict[str, Tuple[Optional[List[str]], str]]:
    """nombre → (parámetros, cuenta). Los parámetros son None en un «#define izq 2*i»."""
    res: Dict[str, Tuple[Optional[List[str]], str]] = {}
    hay = [(m.group(1), m.group(2), m.group(3), cual) for patron, cual in _ATAJOS for m in patron.finditer(_junto(codigo))]
    hay += [(m.group(1), m.group(2), _junto(m.group(3)), 0) for m in _MACRO.finditer(codigo)]
    for nombre, params, cuenta, cual in hay:
        cuenta = re.sub(r"(?<!\w)\((\w+)\)", r"\1", re.sub(r"\b(?:self|this)\.", "", _sin_parentesis(cuenta.strip().replace("->", "."))))      # (i)*2+1
        quienes = None if params is None else [NOMBRE.findall(q)[cual] for q in params.split(",") if NOMBRE.search(q)]
        usa = nombres(cuenta)
        vale = _SOLO_CUENTAS.fullmatch(cuenta) and re.search(r"[-+*/%&|^<>]", cuenta) and usa and (quienes is None or usa & set(quienes))
        if nombre in res and res[nombre] != (quienes, cuenta) or not vale:
            res[nombre] = ([], "")                                        # hay dos distintas, o hace algo más
        else:
            res[nombre] = (quienes, cuenta)
    return {n: a for n, a in res.items() if a[1] and n not in ("if", "while", "for", "switch", "return")}


def _expande(texto: str, corto: Dict[str, Tuple[Optional[List[str]], str]], patron: "re.Pattern[str]") -> str:
    """'izq(i)' → '2*i+1'"""
    desde = 0
    for _ in range(20):
        m = patron.search(texto, desde)
        if not m:
            break
        params, cuenta = corto[m.group(1)]
        fin, args, prof, ini = m.end(), [], 0, m.end() + 1
        if params is not None:
            for k in range(m.end(), len(texto)):
                prof += (texto[k] in "([{") - (texto[k] in ")]}")
                if prof == 0 or prof == 1 and texto[k] == ",":
                    args.append(_sin_parentesis(texto[ini:k]))
                    ini = k + 1
                if prof == 0:
                    fin = k + 1
                    break
            if len(args) != len(params) or prof:
                desde = m.end()
                continue
        da = dict(zip(params or (), args))
        nuevo = re.sub(r"(?<![\w.])[A-Za-z_]\w*", lambda x: (lambda a: a if re.fullmatch(r"[\w.]+", a) else f"({a})")(da.get(x.group(), x.group())), cuenta)
        solo = texto[m.start() - 1:m.start()] in ("", "[", "(", ",") and texto[fin:fin + 1] in ("", "]", ")", ",")
        texto = texto[:m.start()] + (nuevo if solo else f"({nuevo})") + texto[fin:]
        desde = m.start() if params is not None else m.start() + len(nuevo)
    return texto


def _desenvuelve(sucesos: List[Suceso], codigo: str) -> None:
    """X[izq(i)] se mira como X[2*i+1]: así se sabe qué casilla es y a qué estructura se parece."""
    corto = atajos(codigo)
    if not corto:
        return
    con, sin = [n for n, (q, _) in corto.items() if q is not None], [n for n, (q, _) in corto.items() if q is None]
    patron = re.compile(r"(?<![\w.])(" + "|".join([rf"{n}(?=\()" for n in con] + [rf"{n}(?!\w)" for n in sin]) + ")")
    for s in sucesos:
        s.texto, s.destino = _expande(s.texto, corto, patron), _expande(s.destino, corto, patron)
        for a in ([s.acceso] if s.acceso else []) + s.dentro:
            a.indices = [_expande(i, corto, patron) for i in a.indices]


def corchetes(t: str) -> str:
    """En C++, X.at(i) es X[i]. El texto viene ya sin espacios."""
    while m := re.search(r"(?<=[\w\])])(?:\.|->)at\(", t):
        prof, fin = 1, m.end()
        while fin < len(t) and prof:
            prof += (t[fin] == "(") - (t[fin] == ")")
            fin += 1
        if prof:
            break
        t = f"{t[:m.start()]}[{t[m.end():fin - 1]}]{t[fin:]}"
    return t


def _junto(codigo: str) -> str:
    """Sin espacios, menos los que separan dos palabras."""
    return corchetes(re.sub(r"(?<!\w)[ \t]+|[ \t]+(?!\w)", "", codigo))


class _Programa:
    """Los sucesos, ordenados para poder preguntar."""

    def __init__(self, sucesos: List[Suceso], codigo: str) -> None:
        self.sucesos, self.lineas = sucesos, re.sub(r"\bself\.(?=\w)", "", _junto(codigo).replace("this->", "").replace("->", ".")).split("\n")
        self.usos: Dict[str, Uso] = {}
        # De cada grafo, qué funciones apuntan en una lista a dónde han llegado (None), y cuáles solo miran en ella con qué vértices ya no se cuenta
        self.miran: Dict[str, Dict[Rango, Optional[Dict[str, Any]]]] = {}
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
    def usos(a: Acceso) -> List[Uso]:                    # el de la estructura y, si es el campo de un objeto, además el de ese objeto
        u = p.usos[a.clave]
        return [u, u.por.setdefault(a.de, Uso())] if a.de else [u]
    for s in p.sucesos:
        if s.que == "recorre" and s.hasta and s.nombres:
            for u in usos(s.acceso):
                u.vueltas.add((tuple(s.nombres), (s.linea, s.hasta), tuple(s.acceso.indices), s.orden))
    for clave, accesos in p.accesos.items():
        for a in accesos:
            for u in usos(a):
                u.donde.add(a.funcion)
                for i in a.indices:
                    for n in nombres(i):
                        u.indices.setdefault(n, set()).add(a.bucle)
                if a.indices:
                    u.casillas.setdefault(tuple(a.indices), set()).add((a.linea, a.bucle))
            if len(a.indices) >= 2:
                p.apunta(clave, "dos_indices", f"[{a.indices[0]}][{a.indices[1]}]")


def _seguidos(p: _Programa) -> None:
    for clave, accesos in p.accesos.items():
        for a in accesos:
            m = re.fullmatch(r"\(?(\w+)\+1(\)?%.+)?|\((\w+)\+1==.+\?0:\3\+1\)?", a.indices[0]) if len(a.indices) == 1 else None
            if m and any(b.indices == [m.group(1) or m.group(3)] and _pisan([a.bucle], [b.bucle]) for b in accesos):
                p.apunta(clave, "seguidos", f"[{a.indices[0]}]")
                if m.group(2) or m.group(3):
                    p.apunta(clave, "da_la_vuelta", f"[{a.indices[0]}]")


def _letras(p: _Programa) -> None:
    """X[c - 'a']: la posición k es la letra 'a' + k. `letra` si es el último índice; `letra_fila`, si es el de las filas. De dónde sale, si es un nombre."""
    def base(t: str, sigue: int = 2) -> Optional[str]:
        while "[" in t and "]" in t and t != (t := re.sub(r"\[[^\[\]]*\]", "", t)):      # to[u][c-'a'] no es una letra: es lo que hay en su casilla
            pass
        m = re.search(r"-'(\w)'(?:\+(\d+)(?![\w*]))?|-ord\('(\w)'\)(?:\+(\d+)(?![\w*]))?", t)
        if m or not sigue:
            return m and chr(ord(m.group(1) or m.group(3)) - int(m.group(2) or m.group(4) or 0))      # c - 'a' + 1: la 'a' está en la 1
        if re.fullmatch(r"ord\(.+\)-(9[67]|6[45]|48)|.+-(9[67]|6[45]|48)", t):
            return chr(int(re.search(r"\d+$", t).group()))
        if NOMBRE.fullmatch(t):
            return next((b for s in p.asigna.get(t, []) if s.op == "=" for b in [base(s.texto, sigue - 1)] if b), None)
        return None
    for clave, accesos in p.accesos.items():
        por_dentro = any(s.que in ("metodo", "recorre") and s.acceso.indices and s.nombre != "size" for s in p.sobre[clave])      # pos[c - 'a'].push_back(i): lo que hay ahí es otra lista
        hondo = max([len(a.indices) for a in accesos] + [1 + max([len(s.acceso.indices) for s in p.sobre[clave] if s.que in ("metodo", "recorre")] or [0])] * por_dentro)
        for dato, cual in (("letra", hondo - 1), ("letra_fila", 0)) if hondo > 1 else (("letra", 0),):
            letra = next((b for a in accesos if len(a.indices) > cual for b in [base(a.indices[cual])] if b), None)
            if letra:
                p.usos[clave].datos[dato] = letra
        metidos = [s.texto for s in p.sobre[clave] if s.que == "metodo" and s.acceso.indices and s.texto]
        if "letra_fila" in p.usos[clave].datos and metidos and not any(base(re.split(",", re.sub(r"^[({]+|^\w+\(", "", t))[0]) for t in metidos):
            p.apunta(clave, "filas_ajenas", f"[c - '{p.usos[clave].datos['letra_fila']}'] ← {metidos[0]}")      # dónde sale cada letra: no son vecinas
    for s in p.sucesos:                                                   # un trie de structs: t[u].next[c - 'a']
        m = re.search(r"(\w+)\[[^\[\]]*\]\.\w+\[([^\[\]]*)\]", s.texto or s.destino) if s.que == "asigna" else None
        for clave in [k for k in p.usos if m and k.split(".")[-1] == m.group(1)]:
            b = base(m.group(2))
            if b:
                p.usos[clave].datos.setdefault("letra", b)


_BITS = [r"{n}\)?&\(?1(?:[uU]?[lL]*)<<", r"1(?:[uU]?[lL]*)<<\(?[\w+-]+\)*&\(?{n}", r"{n}>>\(?[\w+-]+\)*&1", r"{n}[|^]=?\(?1(?:[uU]?[lL]*)<<", r"{n}&=?~\(?1(?:[uU]?[lL]*)<<",
         r"(?:popcount(?:ll|l)?|ctz(?:ll|l)?|clz(?:ll|l)?|bin)\({n}\)", r"{n}<\(?1(?:[uU]?[lL]*)<<", r"\({n}-1\)&(?!{n})"]


def mascaras(codigo: str) -> Set[str]:
    """Variables que se usan como un conjunto de bits: mask & (1 << i), mask >> i & 1, popcount(mask)…"""
    c, res = _junto(codigo), set()
    for patron in _BITS:
        res |= {m.group(1) for m in re.finditer(patron.replace("{n}", r"(?<![\w.])([A-Za-z_]\w*)", 1).replace("{n}", r"\1"), c)}
    return res - {"return", "if", "while", "and", "or", "not", "in"}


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
                    baja = s.que == "asigna" and v == x and re.fullmatch(rf"{_CASILLA}|[\w.>\-]*\[{_CASILLA}\]", s.texto) and \
                        re.match(rf"([\w.>\-]*[.>])?{re.escape(clave.split('.')[-1])}\[", s.texto)          # en x = Y[X[x]] el que salta es Y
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
        hijos: Dict[str, Set[str]] = defaultdict(set)                     # y todo lo que se compara con el tamaño: {"2*w", "2*w+1"}
        sueltos = {(a.indices[0], r) for a in accesos if a.indices for r in (a.bucle, a.funcion)}
        por_v: Dict[str, Set[Tuple[Rango, Rango]]] = defaultdict(set)     # v → bucles (y funciones) donde aparece X[v]
        lineas_v: Dict[str, Set[int]] = defaultdict(set)                  # y en qué líneas
        for a in accesos:
            if a.indices:
                m = re.fullmatch(r"[-+]*(\w+)([-+]*|[-+|&]=.*)", a.indices[0])
                if m:
                    por_v[m.group(1)].add((a.bucle, a.funcion))
                    lineas_v[m.group(1)].add(a.linea)
        for a in accesos:
            if not a.indices:
                continue
            i = a.indices[0]
            d = _doble(i)
            if d and ((d[0], a.bucle) in sueltos or any(s.que == "llama" and s.linea == a.funcion[0] for s in p.cambios(d[0], a.funcion))):
                dobles[d[0]][d[1]] = f"[{i}]"                             # X[2*v], y también X[v] ahí mismo, o v es el nodo que se le pasa
                hijos[d[0]].add(i)
        duda = ""
        for v, sitios in por_v.items():                                   # la `i` de otro bucle no cuenta, aunque se llame igual
            cambios = [s for s in p.asigna.get(v, []) if any(f[0] == s.linea if s.que == "llama" else b[0] <= s.linea <= b[1] for b, f in sitios)]
            for s in cambios:
                h = _lowbit(v, s.op, s.texto)
                if h and s.que == "asigna" and not any(s.vuelta[0] <= n <= s.vuelta[1] for n in lineas_v[v]):
                    continue                                              # print(a[pos]), y luego «while pos <= n: bit[pos] -= 1; pos += pos & -pos»: el Fenwick es bit
                if h == "lowbit":
                    duda = f"{v} {s.op} {s.texto}"
                elif h:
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
                    par = any(q.op == "+=" and re.fullmatch(r"[A-Za-z_]\w*(\.size\(\))?|len\(\w+\)", q.texto) for _, f in sitios for q in p.cambios(v, f)) or next((a.indices[0] for a in accesos if a.indices and re.fullmatch(rf"\(?{re.escape(v)}\^1\)?|\(?1\^{re.escape(v)}\)?|\(?2\*{re.escape(v)}(\+1)?\)?|\(?{re.escape(v)}<<1(\|1)?\)?", a.indices[0])), None)
                    if par:
                        p.apunta(clave, "hijos1", f"{v} {s.op} {s.texto}")
        if duda and "lowbit1" not in p.usos[clave].hechos:
            p.apunta(clave, "lowbit0", duda)
        for w, hs in dobles.items():
            if 1 in hs and (0 in hs or 2 in hs):
                p.apunta(clave, "hijos0" if 2 in hs and 0 not in hs else "hijos1", hs[1])
                if not any(s.que == "asigna" or s.que == "metodo" and s.nombre in ("swap", "heapq") for s in p.sobre[clave]):
                    p.apunta(clave, "por_niveles", hs[1])                 # nadie lo calcula: es un árbol binario, escrito por niveles
                # Hasta dónde llega, si no ocupa la lista entera: hijo < n, 2*i <= tam
                for hijo in [*(h[1:-1] if h[0] == "[" else re.match(r"\w+", h).group() for h in hs.values()), *sorted(hijos[w])]:
                    if hijo == w:                                         # construye(2*i, …): la i de «i < n» ya no es la de un hijo
                        continue
                    suyas = {a.funcion for a in accesos}
                    n, m = next(((n, m) for n, li in enumerate(p.lineas, 1) if any(f[0] <= n <= f[1] for f in suyas) for m in [re.search(rf"(?<![\w.\[+*-]){re.escape(hijo)}(?:\+1)?(<=?)([A-Za-z_][\w.]*)(?![\w.(\[-])", li)] if m), (0, None))
                    if m:
                        suya = next((f for f in sorted(suyas) if f[0] <= n <= f[1] and p.cambios(m.group(2), f)), None)      # la n de amontona(a, n, i) solo vale ahí dentro
                        p.usos[clave].datos["vivo"] = {"desde": None, "hasta": m.group(2), "incluido": m.group(1) == "<=", **({"lineas": list(suya)} if suya and suya[0] else {})}
                        break


def _nuevo(p: _Programa, s: Suceso) -> bool:
    """¿Lo que se asigna es un nodo recién hecho? ++n, t.size(), nodo(), o int v = nodo(); … = v"""
    crea = r"(?:\w+=)*(?:\+\+[\w.]+|[\w.]+\+\+|(\(int\))?\(?(int\()?[\w.]+\.size\(\)\)?(?:-1)?|len\([\w.]+\)(?:-1)?|\w+\([^()]*\))"
    if s.dentro:
        return False
    if re.fullmatch(crea, s.texto):
        return True
    return bool(NOMBRE.fullmatch(s.texto)) and (p.es_contador(s.texto) or any(
        q.que == "asigna" and q.op == "=" and not q.dentro and re.fullmatch(crea, q.texto) and not re.match(r"(abs|min|max|stoi|int|ord)\(", q.texto) for q in p.cambios(s.texto, s.acceso.funcion)))


def _por_enlaces(p: _Programa, u: str, funcion: Rango, hondo: bool = True) -> Optional[str]:
    """¿Se mueve `u` por un enlace, p = enlace[p] o p = t[p].enlace? Así se llega a todos los estados de un autómata de sufijos. Vale también si lo
    mueve una función, p = cabe(p, i), y es ella la que sube por el enlace."""
    if not NOMBRE.fullmatch(u):
        return None
    cambios = p.cambios(u, funcion)
    directo = next((f"{u} = {s.texto}" for s in cambios if s.op == "=" and re.fullmatch(rf"[\w.]+\[{re.escape(u)}\](\.\w+)?", s.texto)), None)
    if directo or not hondo:
        return directo
    llamadas = {s.linea for s in cambios if s.que == "asigna" and re.fullmatch(r"\w+\(.*\)", s.texto)}
    return next((r for ss in p.asigna.values() for q in ss if q.que == "llama" and q.desde in llamadas
                 for f in {a.funcion for xs in p.accesos.values() for a in xs if a.funcion[0] == q.linea} for r in [_por_enlaces(p, q.nombre, f, False)] if r), None)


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
            sube = _por_enlaces(p, m.group(3), s.acceso.funcion) if m and s.acceso else None
            if sube:
                baja.setdefault(m.group(2), sube)
            m = hijo.fullmatch(s.destino)
            if m and s.acceso and _nuevo(p, s):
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
            if s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 2:
                m = re.fullmatch(rf"(?:[\w.]+\.)?{corto}\[(\w+(?:-1)?)\]\[(\w+(?:-1)?)\]", s.texto)      # m = up[v][k-1]; up[v][k] = up[m][k-1]
                medio = next((x for x in m.groups() if "-" not in x and x not in s.acceso.indices), None) if m and "-1]" in s.texto else None
                if re.search(rf"\b{corto}\[[\w.>\-]*\b{corto}\[", s.texto) or medio and any(q.op == "=" and re.match(rf"(?:[\w.]+\.)?{corto}\[", q.texto) for q in p.cambios(medio, s.acceso.funcion)):
                    p.apunta(clave, "salto_binario", f"[{s.acceso.indices[0]}][{s.acceso.indices[1]}] = {s.texto}")
        for v, ss in p.asigna.items():
            for s in ss:
                if s.op == "=" and any(a.clave == clave and len(a.indices) == 2 and v in nombres(a.indices[0]) for a in s.dentro) and s.texto.endswith("]"):
                    p.apunta(clave, "salta2", f"{v} = {s.texto}")
        u = p.usos[clave].hechos
        leidas = {n for n, ss in p.asigna.items() for s in ss if s.op == "=" and any(a.clave == clave and len(a.indices) == 2 for a in s.dentro) and s.texto.endswith("]")}      # q = X[p][c], y q también es un estado
        leidas |= {n for n, ss in p.asigna.items() for s in ss if s.texto in leidas or "(" in s.texto and nombres(s.texto) & leidas}      # p = cabe(ultimo)
        estados = {n for n in leidas for w in p.accesos.values() for a in w if a.indices and a.indices[0] == n}
        for s in sobre if estados and "salto_binario" not in u else ():
            sube = _por_enlaces(p, s.acceso.indices[0], s.acceso.funcion) if s.que == "asigna" and len(s.acceso.indices) == 2 and _nuevo(p, s) else None
            if sube:
                p.apunta(clave, "salta2", sube)
        if "salta2" in u and "salto_binario" not in u:
            for s in sobre:
                if s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 2 and _nuevo(p, s):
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
                    p.apunta(clave, "fila_mengua" if a.indices else "mengua", m)
                elif m in ("erase", "remove", "discard") and a.indices and s.texto:
                    p.apunta(clave, "fila_borra", f"[{a.indices[0]}].{m}({s.texto})")
                elif m == "swap":
                    p.apunta(clave, "intercambia", f"swap([{a.indices[0]}])")
                    if any(q is not s and q.que == "metodo" and q.nombre == "swap" and q.texto == s.texto and q.linea == s.linea for q in sobre):
                        p.apunta(clave, "entre_si", f"swap([{a.indices[0]}], …)")
                elif m == "iota":
                    p.apunta(clave, "identidad", "iota")
                elif m == "sort":
                    p.apunta(clave, "ordena", "sort")
                elif m == "revuelve":
                    p.apunta(clave, "revuelve", s.texto)


def _en_orden(p: _Programa) -> None:
    """insort(X, v): la lista hace de conjunto ordenado, como un set de C++."""
    for m in re.finditer(r"\binsort(?:_left|_right)?\((?:\w+\.)?(\w+),", "\n".join(p.lineas)):
        for clave in [k for k in p.usos if k.split(".")[-1] == m.group(1)]:
            p.apunta(clave, "en_orden", m.group())


def _por_un_lado(p: _Programa) -> None:
    """Una lista en la que solo se toca el final es una pila: append, pop() y X[-1]. Si se mete por detrás y se saca por delante, una cola."""
    for clave, sobre in p.sobre.items():
        corto = re.escape(clave.split(".")[-1])
        ultimos, metodos = re.compile(rf"-[12]|(?:len\({corto}\)|(?:\(int\))?(?:\w+\.)?{corto}\.size\(\))-[12]"), [s for s in sobre if s.que == "metodo" and not s.acceso.indices]
        mete, saca = [s for s in metodos if s.nombre in ("append", "push_back", "emplace_back")], [s for s in metodos if s.nombre in ("pop", "pop_back")]
        delante = [s for s in metodos if s.nombre == "pop" and s.texto == "0" or s.nombre == "erase" and re.fullmatch(rf"(?:\w+\.)?{corto}\.begin\(\)", s.texto)]
        sueltos = [i for a in p.accesos[clave] for i in a.indices[:1]]
        if not mete or any(s.que == "recorre" and not s.acceso.indices for s in sobre) or any(s.nombre not in _POR_UN_LADO for s in metodos):
            continue
        if re.search(rf"(?<![\w)\]])\*{corto}(?!\w)|(?<!\blen)\((?:[^()]*,)?{corto}[,)]", "\n".join(p.lineas)):
            continue                                                      # print(*camino), todos.append(camino), map(str, camino): se mira entera, es una lista de cosas
        if delante and all(s in delante for s in saca) and all(i == "0" or ultimos.fullmatch(i) for i in sueltos):
            p.apunta(clave, "sale_por_delante", f"{delante[0].nombre}({delante[0].texto})")
        elif saca and not delante and all(s.texto in ("", "-1") for s in saca) and all(map(ultimos.fullmatch, sueltos)):
            p.apunta(clave, "solo_el_final", f"{mete[0].nombre}, {saca[0].nombre}")


_POR_UN_LADO = {"append", "push_back", "emplace_back", "pop", "pop_back", "back", "front", "empty", "size", "clear", "erase", "reserve", "extend"}


def _por_filas(p: _Programa) -> None:
    """for fila in X: … fila[j] …: las filas se miran una a una, sin decir cuál es cada una. Es una tabla, o una lista de listas; de vértices no va."""
    for clave, sobre in p.sobre.items():
        for s in sobre:
            if s.que != "recorre" or s.acceso.indices or len(s.nombres) != 1:
                continue
            f, dentro = s.nombres[0], lambda n: s.linea <= n <= (s.hasta or s.linea)      # noqa: B023,E731
            casilla = next((a for a in p.accesos.get(f, []) if a.indices and dentro(a.linea) and nombres(a.indices[0])), None)
            if casilla:
                p.apunta(clave, "por_filas", f"for {f} : {f}[{casilla.indices[0]}]")
            elif any(q.que == "recorre" and not q.acceso.indices and dentro(q.linea) for q in p.sobre.get(f, [])):
                p.apunta(clave, "filas_enteras", f"for {f}, y luego sus elementos")


def _ordena_a_mano(p: _Programa) -> None:
    """Compara elementos de X entre sí y los cambia de sitio: es un algoritmo de ordenación, sea el que sea."""
    for clave, sobre in p.sobre.items():
        mueve = "intercambia" in p.usos[clave].hechos or any(s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 1 and len(s.dentro) == 1 and s.dentro[0].clave == clave
                                                             and s.texto.endswith("]") and s.dentro[0].indices[0] != s.acceso.indices[0] for s in sobre)
        if not mueve:
            continue
        corto = re.escape(clave.split(".")[-1])
        suyo = re.compile(rf"([\w.]+(\.|->))?{corto}\[[^\]]*\]")
        for s in sobre:
            if s.que == "compara" and len(s.acceso.indices) == 1 and s.op in ("<", ">", "<=", ">=") and (
                    suyo.fullmatch(s.texto) or NOMBRE.fullmatch(s.texto) and any(a.op == "=" and suyo.fullmatch(a.texto) for a in p.asigna.get(s.texto, []))):
                p.apunta(clave, "ordena_a_mano", f"[{s.acceso.indices[0]}] {s.op} {s.texto}")


def _sin_condicion(t: str) -> str:
    """X[a > b ? g : h]: la fila es g o h; a y b solo deciden."""
    return re.sub(r"[^?]*\?|\bif\b.*?\belse\b", " ", t)


def _con_que_se_llama(p: _Programa, clave: str, n: str) -> List[Suceso]:
    """dfs(v) → la u de dfs(u) recibe v: las llamadas a la función en la que `n` elige la fila de X. El parámetro de otra, aunque se llame igual, no es ese."""
    suyas = {a.funcion[0] for a in p.accesos[clave] if a.indices and n in nombres(_sin_condicion(a.indices[0]))}
    return [s for s in p.asigna.get(n, []) if s.que == "llama" and s.linea in suyas]


def _parece_vertice(p: _Programa, clave: str, v: str, rangos: Set[Rango]) -> bool:
    """¿Se usa `v` como los que eligen fila en X? nivel[v] y nivel[u], dfs(v)…"""
    idx = {n for a in p.accesos[clave] if a.indices for n in nombres(_sin_condicion(a.indices[0]))}
    if any(re.fullmatch(rf"\(?{re.escape(v)}\)?", s.texto) for n in idx for s in _con_que_se_llama(p, clave, n)):
        return True
    saca = {m.group(1) for n in idx for s in p.asigna.get(n, []) for m in [re.match(r"\(?(\w+)\.(?:front|top|back|popleft|pop)\(", s.texto)] if m}      # u = q.front() … q.push(v)
    if any(c.split(".")[-1] in saca and any(s.que == "metodo" and s.texto and v in nombres(re.sub(r"[{}()]", " ", s.texto)) for s in ss) for c, ss in p.sobre.items()):
        return True
    return any(otra != clave and v in w.indices and _pisan(w.indices[v], rangos) and set(w.indices) & idx for otra, w in p.usos.items())


def _de_la_arista(p: _Programa, clave: str, u: Uso) -> None:
    """En cada fila de X hay vecinos, o aristas: (a quién, peso), (peso, a quién) o un struct. Qué parte es el vértice lo dice para qué se
    usa: d[v] si también hay d[u], dfs(v), q.push({…, v}). Esa es la que se sigue en el dibujo, se llame v, e.to, p.second, *it o X[u][i][1]."""
    casilla = rf"[\w.>\-]*(?<!\w){re.escape(clave.split('.')[-1])}{_INDICE}(?:{_INDICE}|\.(?:back|front|top|pop)\(\))"      # X[u][i]
    enteras: Dict[str, Set[Rango]] = defaultdict(set)                     # los nombres que reciben la arista entera, y en qué líneas
    sueltas: Dict[Tuple[str, Any], Set[Rango]] = defaultdict(set)         # y los que reciben una parte: ("v", 1)
    for s in p.sobre[clave]:
        if s.que == "recorre" and s.acceso.indices:
            for k, n in enumerate(s.nombres) if len(s.nombres) > 1 else ():
                sueltas[n, k].add(s.acceso.bucle)
            if len(s.nombres) < 2 and s.nombre:                           # en un iterador, «*it»
                enteras[s.nombre].add(s.acceso.bucle)

    def parte(t: str, linea: int) -> Optional[Tuple[Any, Set[Rango]]]:
        """e.second → 1, e.to → "to", e → "", y None si no es de una arista. Y en qué líneas."""
        t = _GET.sub(r"\2[\1]", _sin_parentesis(t))
        en = lambda rs: any(a <= linea <= b for a, b in rs)               # noqa: E731
        aqui = [e for e, rs in enteras.items() if en(rs)]
        m = re.fullmatch(rf"\(?({casilla}{''.join('|' + re.escape(e) for e in aqui)}{''.join('|' + e[1:] + '(?=[.])' for e in aqui if e[0] == '*')})\)?(?:\.(\w+)|\[(\d)\])?", t)
        if m:
            k = m.group(2) or m.group(3) or ""
            return {"first": 0, "second": 1}.get(k, int(k) if k.isdigit() else k), enteras.get(m.group(1)) or enteras.get("*" + m.group(1)) or {a.bucle for a in p.accesos[clave] if a.linea == linea}
        return next(((k, rs) for (n, k), rs in sueltas.items() if n == t and en(rs)), None)

    for _ in range(2):                                                    # e = X[u][i], y luego v = e.second
        for v, ss in p.asigna.items():
            for s in ss:
                k, donde = s.que == "asigna" and s.op == "=" and parte(s.texto, s.linea) or (None, set())
                if k == "" and len(s.nombres) > 1:                        # auto [peso, v] = e
                    k = s.nombres.index(v)
                if k == "":
                    enteras[v] |= donde
                elif k is not None:
                    sueltas[v, k] |= donde

    idx = {n for a in p.accesos[clave] if a.indices for n in nombres(_sin_condicion(a.indices[0]))}
    votos: Dict[Any, Set[Tuple[int, str]]] = defaultdict(set)             # parte → por qué parece el vértice, y cuánto
    escrito: Dict[Any, Dict[str, Set[Rango]]] = defaultdict(lambda: defaultdict(set))      # y cómo se la llama ahí

    def vota(t: str, linea: int, cuanto: int, quien: str) -> None:
        k, donde = parte(t, linea) or (None, set())
        if k is not None:
            votos[k].add((cuanto, quien))
            escrito[k][_sin_parentesis(t)] |= donde
    for otra, accesos in p.accesos.items():
        if otra != clave and any(nombres(a.indices[0]) & idx for a in accesos if a.indices):
            for a in accesos:
                if a.indices:
                    vota(a.indices[0], a.linea, 3, otra)
    for n in idx:
        for s in _con_que_se_llama(p, clave, n):
            vota(s.texto, s.desde, 2, n)
    for q, sobre in p.sobre.items():
        if idx & _salen(p, q):
            for s in sobre:
                if s.que == "metodo" and not s.acceso.indices and (s.nombre in _METE or s.texto.startswith("heappush,")) or s.que == "asigna" and "++" in "".join(s.acceso.indices[:1]):
                    for t in _partes(s.texto.removeprefix("heappush,")).values():
                        vota(t, s.linea, 1, q)
    if not votos:
        return
    k = max(votos, key=lambda x: (max(votos[x])[0], len(votos[x]), x in (0, "")))
    if k not in (0, ""):
        u.datos["campo"] = k
        for n, otra in sueltas:                                           # en for (auto [peso, v] : X[u]), el que se sigue es v
            if otra != k and (n, k) not in sueltas:
                u.recorre.pop(n, None)
    # res[q[1]] = pre[i] - pre[q[0]]: lo que hay en la fila son consultas, y la otra parte es su número
    apuntadas = {x[0] for s in p.sucesos if s.que == "asigna" and s.acceso and len(s.acceso.indices) == 1 for x in [parte(s.acceso.indices[0], s.linea)] if x}
    suelto = next((t for t in escrito[k] if not NOMBRE.fullmatch(t)), None)
    if suelto and "fila_crece" in u.hechos and max(votos[k])[0] > 1 and (not apuntadas or k in apuntadas):
        p.apunta(clave, "recorre_fila", suelto)
        p.apunta(clave, "vecinos", suelto)
    if "recorre_fila" in u.hechos:
        for t, donde in escrito[k].items():
            u.recorre.setdefault(t, set()).update(donde)
        for n in idx if suelto else ():
            u.recorre.setdefault(n, set()).update(a.bucle for a in p.accesos[clave] if a.indices and n in nombres(a.indices[0]))


def _a_medio_recorrer(p: _Programa) -> List[Tuple[str, Set[str], str, Rango]]:
    """Filas que se guardan a medias, para seguir luego por donde iban: pila.append((v, iter(g[v]))), y más tarde u, it = pila[-1] y for w in it; o una
    por vértice, its = [iter(x) for x in g]. En C++, {v, g[v].begin()} y w = *it++. → [(g, los que eligen la fila, w, en qué líneas)]"""
    res = []
    for clave in p.usos:
        corto = rf"(?:[\w.]+\.)?{re.escape(clave.split('.')[-1])}"
        fila = re.compile(rf"iter\({corto}\[([^\[\]]+)\]\)|{corto}\[([^\[\]]+)\]\.c?begin\(\)")
        tras: Dict[Tuple[str, Tuple[str, ...]], List[Tuple[Set[str], Rango]]] = defaultdict(list)      # iterador (y con qué índice, si hay uno por vértice) → qué vértice es, y dónde vale
        for n, ss in p.asigna.items():
            for s in ss:
                m = fila.fullmatch(s.texto)
                if m:
                    tras[n, ()].append((nombres(m.group(1) or m.group(2)), s.dentro[0].bucle if s.dentro else s.funcion))
        for cont, sobre in p.sobre.items():
            suyo = re.escape(cont.split(".")[-1])
            for s in sobre:
                if s.que == "asigna" and len(s.acceso.indices) == 1 and fila.fullmatch(s.texto):                  # it[u] = g[u].begin()
                    tras[cont, ("",)].append((set(), s.acceso.funcion))
                partes = _partes(s.texto) if s.que == "metodo" and fila.search(s.texto) else {}
                k = next((d for d, t in partes.items() if fila.fullmatch(t)), None)
                if k is None or len(k) > 1:
                    continue
                m = fila.fullmatch(partes[k])
                for n, ss in p.asigna.items():
                    for x in ss:
                        if re.fullmatch(rf"(?:[\w.]+\.)?{suyo}(?:\[-1\]|\.(?:pop|popleft|top|back|front)\(\))", x.texto) and (x.nombres.index(n) if n in x.nombres else -1) == (k[0] if k else -1):
                            es = {x.nombres[d[0]] for d, t in partes.items() if d != k and len(d) == 1 and d[0] < len(x.nombres) and t == (m.group(1) or m.group(2))}
                            tras[n, ()].append((es, x.dentro[0].bucle if x.dentro else x.funcion))
        for n, ss in p.asigna.items():
            if any(re.fullmatch(rf"\[iter\((\w+)\)for\1in{corto}\]|list\(map\(iter,{corto}\)\)|\[iter\({corto}\[(\w+)\]\)for\2in.*\]", s.texto) for s in ss):
                tras[n, ("",)].append((set(), (0, 10**9)))
        for (it, uno), sitios in tras.items():
            for es, donde in sitios:
                for s in p.sobre.get(it, []):
                    if s.que == "recorre" and len(s.acceso.indices) == len(uno) and donde[0] <= s.linea <= donde[1]:
                        res.append((clave, es | {n for i in s.acceso.indices for n in nombres(i)}, s.nombre, s.acceso.bucle))
                sigue = re.compile(rf"next\({re.escape(it)}{'' if not uno else _INDICE}(?:,[^()]*)?\)|\*\(?{re.escape(it)}{'' if not uno else _INDICE}(?:\+\+)?\)?")
                for n, ss in p.asigna.items():
                    res += [(clave, es | {x for a in s.dentro if uno for i in a.indices for x in nombres(i)}, n, s.dentro[0].bucle if s.dentro else donde) for s in ss if sigue.fullmatch(s.texto) and donde[0] <= s.linea <= donde[1]]
    return res


def _grafos(p: _Programa) -> None:
    """vector<vector<int>> puede ser un grafo o consultas agrupadas: ¿es lo de X[u] de la misma clase que u?"""
    eligen: Dict[str, Set[str]] = defaultdict(set)                        # estructura → nombres que eligen la fila, no lo que hay en ella
    for clave, sobre in p.sobre.items():
        for s in sobre:
            if s.que == "recorre" and s.acceso.indices:
                eligen[clave] |= nombres(s.acceso.indices[0])
    for clave, es, v, bucle in _a_medio_recorrer(p):
        p.apunta(clave, "recorre_fila", f"{v} de {clave}[…]")
        eligen[clave] |= es
        for n in es | {v}:
            p.usos[clave].recorre.setdefault(n, set()).add(bucle)
    for clave, u in p.usos.items():
        en_campo = re.escape(clave.split("[].")[1]) if "[]." in clave else ""      # x.ady[i], con x = red[u]
        # El vecino puede llegar en dos pasos: e = X[u][i] o for e in X[u], y luego v = e.first.
        for v, ss in p.asigna.items():
            for s in ss:
                if s.op == "=" and "fila_crece" in u.hechos and (re.fullmatch(rf"\(?[\w.>\-]*\[[^\[\]]*\]({_INDICE}|\.(back|front|top|pop)\(\)){_PRIMERO}\)?|\*[\w.]*\[[^\[\]]*\]\.c?r?begin\(\)|next\(iter\([\w.]*\[[^\[\]]*\]\)\)", s.texto) or en_campo and re.fullmatch(rf"\(?[^()]*\.{en_campo}{_INDICE}{_PRIMERO}\)?", s.texto)):
                    for a in s.dentro:
                        if a.clave == clave and len(a.indices) == (2 if en_campo or s.texto.count("[") > 1 else 1):
                            p.apunta(clave, "recorre_fila", f"{v} = {s.texto}")
                            eligen[clave] |= nombres(a.indices[0])
                            for n in {v} | nombres(a.indices[0]):
                                u.recorre.setdefault(n, set()).add(a.bucle)
        for v, ss in p.asigna.items():
            for e, rangos in list(u.recorre.items()):
                if any(s.op == "=" and re.fullmatch(rf"\(?{re.escape(e)}\)?{_PRIMERO[:-1]}", s.texto) and any(r[0] <= s.linea <= r[1] for r in rangos) for s in ss):
                    u.recorre.setdefault(v, set()).update(rangos)
        # O la fila guarda números de arista: for i in X[u], y luego v = aristas[i].v
        for e in list(u.recorre) if "recorre_fila" in u.hechos else []:
            for lista, w in p.usos.items():
                if lista == clave or e not in w.indices or not _pisan(w.indices[e], u.recorre.get(e, ())):
                    continue
                suyo, campo = rf"\(?{re.escape(lista.split('.')[-1])}\[{re.escape(e)}\]", None
                for v, ss in p.asigna.items():
                    for s in ss:                                          # auto [v, cap] = aristas[i];  int v = aristas[i].v
                        m = re.fullmatch(suyo + r"(?:\.(\w+))?\)?", s.texto) if s.que == "asigna" and s.op == "=" else None
                        k = m and (m.group(1) or (s.nombres.index(v) if v in s.nombres else None))
                        if k is not None and _parece_vertice(p, clave, v, u.recorre[e]):
                            u.recorre.setdefault(v, set()).update(u.recorre[e])
                            campo = k
                for t in [t for k, x in p.accesos.items() if k != lista for a in x for t in a.indices] + [s.texto for ss in p.asigna.values() for s in ss if s.que == "llama"]:
                    m = re.fullmatch(suyo + r"\.(\w+)", t)               # nivel[aristas[i].v];  dfs(aristas[i].v). Pero no nodo[nodo[u].enlace]: eso va de un nodo a otro
                    if m and campo is None:
                        campo = m.group(1)
                        u.recorre.setdefault(t, set()).update(u.recorre[e])
                if campo is not None:
                    p.apunta(clave, "vecinos", f"{lista}[{e}].{campo}")
                    p.apunta(lista, "de_un_grafo", f"[{e}], con {e} en {clave}")
                    u.recorre.pop(e, None)                                # la arista no es un vértice
                    u.datos.update(aristas_en=lista, campo={"first": 0, "second": 1}.get(campo, campo))
        if "aristas_en" not in u.datos and u.hechos.keys() & {"recorre_fila", "fila_crece"}:
            _de_la_arista(p, clave, u)

    empuja: Dict[str, Set[str]] = defaultdict(set)                        # contenedor → nombres que se le meten
    for clave, sobre in p.sobre.items():
        for s in sobre:
            if s.que == "metodo" and not s.acceso.indices and s.texto or s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 1 and "++" in s.acceso.indices[0]:
                empuja[clave] |= nombres(re.sub(r"[{}()]", " ", s.texto))
    for clave, u in p.usos.items():
        filas = [(a.indices[0], s) for s in p.sobre[clave] for a in [s.acceso] if s.que == "metodo" and len(a.indices) == 1 and "fila_crece" in u.hechos and s.texto]
        for i, s in filas:                                                # X[a].push_back(b) y X[b].push_back(a)
            for j, t in filas:
                if i != j and re.match(rf"[{{(]*{re.escape(j)}(\b|$)", s.texto) and re.match(rf"[{{(]*{re.escape(i)}(\b|$)", t.texto):
                    p.apunta(clave, "vecinos", f"[{i}].{s.nombre}({s.texto})")
        fila = re.compile(rf"\(?{re.escape(clave.split('.')[-1])}\[((?:[^\[\]]|\[[^\[\]]*\])*)\](?:\[[^\[\]]*\]|\.(?:back|front|top|pop|popleft)\(\)){_PRIMERO}\)?")
        for cont, sobre in p.sobre.items():                               # u = pila.back(); … pila.push_back(X[u].back()): lo de X[u] acaba siendo u
            for s in sobre if cont != clave and u.hechos.keys() & {"fila_crece", "fila_mengua"} else ():
                m = fila.fullmatch(s.texto) if s.que == "metodo" and s.nombre in _METE else None
                suyos = nombres(m.group(1)) & _salen(p, cont) if m else set()
                if m and re.search(rf"(?<![\w.]){re.escape(cont.split('.')[-1])}(?!\w)", m.group(1)):      # o X[pila[-1]], sin más
                    suyos = {m.group(1)}
                if suyos:
                    p.apunta(clave, "vecinos", f"{cont.split('.')[-1]}.{s.nombre}({s.texto})")
                    for n in suyos:
                        u.recorre.setdefault(n, set()).add(s.acceso.bucle)
        if "recorre_fila" not in u.hechos:
            continue
        idx = {n for a in p.accesos[clave] if a.indices for n in nombres(_sin_condicion(a.indices[0]))}
        rec = set(u.recorre) - eligen[clave] or set(u.recorre)
        prueba = u.hechos["recorre_fila"]
        por_v = lambda ts: any(re.fullmatch(rf"\(?{re.escape(v)}\)?{_PRIMERO}", t) for t in ts for v in rec)      # noqa: E731
        ajena, variable = False, any(s.que == "recorre" and s.acceso.indices and nombres(s.acceso.indices[0]) for s in p.sobre[clave])
        if rec & idx or por_v(s.texto for n in idx for s in _con_que_se_llama(p, clave, n)):
            p.apunta(clave, "vecinos", prueba)
            continue
        partes = {n: {s.acceso.bucle} for s in p.sobre[clave] if s.que == "recorre" and s.acceso.indices for n in s.nombres}      # (l, id) de una consulta
        # for ((b, k) : consultas[i]) res[k] = pre[b] - pre[i]: lo que hay son consultas, con su número
        resuelve = {n for n, r in partes.items() if n not in eligen[clave] and any(s.que == "asigna" and s.acceso and s.acceso.indices == [n] and _pisan([s.acceso.bucle], r) for s in p.sucesos)}
        for otra, w in p.usos.items():
            suyos = {n for n in set(w.indices) & rec if otra != clave and _pisan(w.indices[n], u.recorre[n])}
            if suyos:
                if set(w.indices) & idx and not (resuelve and not suyos & resuelve):
                    p.apunta(clave, "vecinos", prueba)
                ajena = True
            ajena |= otra != clave and any(n in partes and _pisan(w.indices[n], partes[n]) for n in w.indices)
        for cont, metidos in empuja.items():                              # q.push(v) … u = q.front()
            if cont != clave and metidos & rec and (idx & _salen(p, cont) or any(re.search(rf"\b{re.escape(cont.split('.')[-1])}\[", s.texto) for n in idx for s in p.asigna.get(n, []))):
                p.apunta(clave, "vecinos", prueba)
        if "vecinos" in u.hechos:
            continue
        for s in p.sucesos:                                               # pareja[v] = u: los dos lados de un grafo bipartito
            if s.que == "asigna" and s.op == "=" and s.acceso and len(s.acceso.indices) == 1 and s.acceso.indices[0] in rec and s.texto in idx and _pisan([s.acceso.bucle], u.recorre[s.acceso.indices[0]]):
                p.apunta(clave, "bipartito", f"{s.destino} = {s.texto}")
                u.datos.setdefault("pareja", s.acceso.clave)
        contadas = all(i.isdigit() for i, _ in filas)                     # rondas[0].push_back(…), rondas[1].push_back(…): dos listas, no los vecinos de 0 y de 1
        if "bipartito" not in u.hechos and (ajena and variable or filas and contadas or _solo_compara(p, clave)):
            p.apunta(clave, "filas_ajenas", prueba)


def _de_principio_a_fin(p: _Programa) -> None:
    """En void dfs(int u), u es el vértice en el que se está mientras dure la llamada, no solo en el bucle que mira sus vecinos."""
    for clave, u in p.usos.items():
        if not u.hechos.keys() & {"vecinos", "bipartito", "matriz"}:
            continue
        senalan = u.indices if "matriz" in u.hechos else u.recorre
        for a in p.accesos[clave]:
            for n in nombres(a.indices[0]) if a.indices else ():
                if n in senalan and any(s.que == "llama" and s.linea == a.funcion[0] for s in p.asigna.get(n, [])) and not any(s.que == "asigna" for s in p.cambios(n, a.funcion)):
                    senalan[n].add(a.funcion)


def _solo_compara(p: _Programa, clave: str) -> bool:
    """for (auto [t, d] : X[u]) if (t == yo) … : si lo que hay en las filas solo se compara, y nadie va a t ni la usa de índice, no son vecinos."""
    vueltas = [s for s in p.sobre[clave] if s.que == "recorre" and s.acceso.indices and s.nombres and s.acceso.linea and s.hasta]
    for s in vueltas:
        n, cuerpo = re.escape(s.nombres[0]), re.sub(r"^.*?\bfor\b.*?(?:\]\)|\]:)", "", "\n".join(p.lineas[s.acceso.linea - 1:s.hasta]), count=1)
        if not re.search(rf"(?<![\w.]){n}[!=]=|[!=]={n}(?!\w)", cuerpo) or re.search(rf"\[[^\]]*(?<![\w.]){n}(?!\w)|[(,{{]{n}[),}}+-]", cuerpo):
            return False
    return bool(vueltas)


def _camino(resto: str) -> Optional[List[Any]]:
    """'.second.first' → [1, 0];  '[2]' → [2];  '.u' → ['u']: cómo se llega a un dato dentro de un elemento."""
    partes = re.findall(r"\.(\w+)|\[(\d)\]", resto)
    if not partes or "".join(f".{a}" if a else f"[{b}]" for a, b in partes) != resto:
        return None
    return [{"first": 0, "second": 1}.get(a, a) if a else int(b) for a, b in partes]


def _elementos(p: _Programa, clave: str) -> Iterable[Tuple[Rango, Any]]:
    """Cada bucle que pasa por los elementos de X, con una función que dice qué parte del elemento es una expresión:
    en «for (auto [w, a, b] : X)», b → [2]; en «for (auto& e : X)», e.v → ["v"]; con «X[i].second», → [1]."""
    corto, vueltas = re.escape(clave.split(".")[-1]), []                  # (nombres del elemento, líneas)
    for s in p.sobre[clave]:
        if s.que == "recorre" and not s.acceso.indices:
            vueltas.append((s.nombres, s.acceso.bucle))
    for ss in p.asigna.values():                                          # auto [a, b, w] = X[i];  auto e = X[i]
        for s in ss:
            if s.que == "asigna" and re.fullmatch(rf"(\w+\.)?{corto}\[\w+\]", s.texto) and s.dentro:
                vueltas.append((s.nombres or [s.nombre], s.dentro[0].bucle))
    vueltas += [([f"{clave.split('.')[-1]}[{a.indices[0]}]"], a.bucle) for a in p.accesos[clave] if len(a.indices) == 1 and NOMBRE.fullmatch(a.indices[0])]      # X[i].u, sin más
    for quienes, bucle in vueltas:
        donde: Dict[str, List[Any]] = {n: [i] for i, n in enumerate(quienes)} if len(quienes) > 1 else {}
        e = quienes[0] if len(quienes) == 1 else None

        def camino(t: str, donde=donde, e=e) -> Optional[List[Any]]:
            t = re.sub(r"get<(\d)>\((\w+(?:\[\w+\])?)\)", r"\2[\1]", t)
            if t in donde:
                return donde[t]
            return _camino(t[len(e):]) if e and t.startswith(e) else None

        for n, ss in list(p.asigna.items()) if e else []:                 # int a = e.u, b = e.v;
            for s in ss:
                c = camino(s.texto) if s.que == "asigna" and s.op == "=" and bucle[0] <= s.linea <= bucle[1] else None
                if c:
                    donde.setdefault(n, c)
        yield bucle, camino


def _aristas(p: _Programa) -> None:
    """for (auto [a, b, w] : X) con a y b en el mismo papel: dist[a] y dist[b], une(a, b), find(a) != find(b)…"""
    llamadas: Dict[Tuple[int, str], List[Tuple[str, Rango]]] = defaultdict(list)       # (función, parámetro) → con qué se llama
    hasta = {a.funcion[0]: a.funcion[1] for w in p.accesos.values() for a in w}
    for s in p.sucesos:
        if s.que == "llama":
            llamadas[s.linea, s.nombre].append((s.texto, (s.desde, s.desde)))
            hasta[s.funcion[0]] = s.funcion[1]

    def van_igual(f: int, x: str, y: str) -> bool:
        """En la función que empieza en f, ¿se usan x e y para lo mismo? g[x].push_back(y), h[x] < h[y], raiz(x) != raiz(y)…"""
        dentro = lambda r: _pisan([r], [(f, hasta.get(f, f))])      # noqa: E731
        return any({x, y} <= {n for a in w if a.indices and dentro((a.linea, a.linea)) for n in nombres(a.indices[0])} for w in p.accesos.values()) or \
            any({x, y} <= {t for t, r in ts if dentro(r)} for ts in llamadas.values()) or \
            any(s.que == "metodo" and s.acceso.indices and dentro((s.linea or s.acceso.linea,) * 2) and {x, y} <= nombres(s.acceso.indices[0]) | nombres(s.texto) for s in p.sucesos)

    def senala(f: int, x: str, ya: Tuple[Tuple[int, str], ...] = ()) -> bool:
        """En la función que empieza en f, ¿se usa x para señalar una casilla de algo? raiz(x) mira padre[x]; numero(y) solo cuenta cuántas no pasan de y."""
        dentro = lambda r: _pisan([r], [(f, hasta.get(f, f))])      # noqa: E731
        return any(x in nombres(i) for w in p.accesos.values() for a in w if dentro((a.linea or a.funcion[0],) * 2) for i in a.indices) or \
            any((g, y) not in ya and any(x in nombres(t) and dentro(r) for t, r in ts) and senala(g, y, (*ya, (f, x))) for (g, y), ts in llamadas.items())
    bajan = {q[0] for ss in _saltos(p).values() for _, q, que, _ in ss if que == "llama"}      # recorre(t[u].izq), recorre(t[u].der): es un árbol
    for clave in [k for k in p.sobre if k not in bajan]:
        for bucle, camino in _elementos(p, clave):
            papeles = [[a.indices[0] for a in w if a.indices and _pisan([a.bucle], [bucle])] for k, w in p.accesos.items() if k != clave] + \
                [[t for t, r in ts if _pisan([r], [bucle])] for (f, x), ts in llamadas.items() if senala(f, x)]
            juntos = defaultdict(list)                                    # une(a, b): dos vértices en una misma llamada
            for (f, x), ts in llamadas.items():
                for t, r in ts:
                    if _pisan([r], [bucle]) and camino(t):
                        juntos[f, r].append((x, t))
            for grupo in papeles + [[t for _, t in ts] for (f, _), ts in juntos.items() if len(ts) == 2 and van_igual(f, ts[0][0], ts[1][0])]:
                hay = {str(camino(t)): t for t in grupo if camino(t)}
                if len(hay) != 2:
                    continue
                a, b = sorted(hay.values(), key=lambda t: str(camino(t)))
                va = lambda x, y: any(s.acceso.indices[:1] == [y] and any(d.clave == s.acceso.clave and d.indices[:1] == [x] for d in s.dentro)      # noqa: E731
                                      for s in p.sucesos if s.que == "asigna" and s.acceso and len(s.acceso.indices) == 1)
                otros = any(s.que == "asigna" and s.op == "=" and not s.acceso and bucle[0] <= s.linea <= bucle[1] and not camino(s.texto) for n in (a, b) for s in p.asigna.get(n, []))
                ida, vuelta = (False, False) if otros else (va(a, b), va(b, a))      # dist[b] = dist[a] + w: va de a a b. Con a = raiz(a), ya no son ellos
                if vuelta and not ida:
                    a, b = b, a
                p.apunta(clave, "aristas", f"{a} y {b}")
                p.usos[clave].datos.setdefault("aristas", {"campos": [camino(a), camino(b)], "nombres": [a, b], "dirigida": ida != vuelta})
                for n in (a, b):
                    p.usos[clave].recorre.setdefault(n, set()).add(bucle)
                break


def _flujos(p: _Programa) -> None:
    """Una red de flujo: qué campo de la arista dice cuánto cabe aún. e[i].queda -= x y e[i^1].queda += x, g[e.to][e.rev].cap += x o e.rev.cap += x.
    En Python la arista puede ser una lista, [v, queda, vuelta], y entonces es un número: e[i][1] -= x y e[i^1][1] += x, o g[v][vuelta][1] += x."""
    todo = "\n".join(p.lineas)
    otra = {"+": "-", "-": "+"}
    con_puntero = next((m for m in re.finditer(r"(?<![\w.])(\w+)\.(\w+)\.(\w+) ?(\+=|-=|\+\+|--)", todo) if re.search(rf"(?<![\w.]){m.group(1)}\.{m.group(3)} ?\{otra[m.group(4)[0]]}[+=-]", todo)), None)
    for clave, u in p.usos.items():
        corto = re.escape(clave.split(".")[-1])
        campo, sube, vuelta = "", False, ""
        if con_puntero and "vecinos" in u.hechos and any(re.search(rf"(?<![\w.]){re.escape(x)}\.{con_puntero.group(3)}(?!\w)", todo) for x in u.recorre):
            campo, sube = con_puntero.group(3), con_puntero.group(4)[0] == "+"
        else:
            cual = r"(?:\.(?P<c>\w+)|\[(?P<n>\d)\])(?P<op>\+=|-=|\+\+|--)"
            m = re.search(rf"(?<!\w){corto}\[\(?[\w.\[\]]+\)?\^1\]{cual}", todo) or \
                re.search(rf"(?<!\w){corto}\[(?P<e>\w+)(?:\.\w+|\[\d\])\]\[(?P=e)(?:\.(?P<r>\w+)|\[(?P<k>\d)\])\]{cual}", todo)
            if m:
                g = m.groupdict()
                campo, vuelta, sube = g["c"] or g["n"], g.get("r") or g.get("k") or "", g["op"][0] == "+"
            else:                                                          # v, cap, vuelta = g[u][i]; … g[u][i][1] -= x; g[v][vuelta][1] += x
                van = re.findall(rf"(?<!\w){corto}\[[^\[\]]+\]\[([^\[\]]+)\]\[(\d)\](\+=|-=)", todo)
                m = next(((i, k) for i, k, op in van if op == "+=" and any(k == q and o == "-=" for _, q, o in van)), None)
                if m:
                    campo, sube = m[1], True
                    vuelta = next((str(s.nombres.index(m[0])) for s in p.asigna.get(m[0], []) if m[0] in s.nombres and s.que == "asigna"), "") or \
                        next((str(s.nombres.index(m[0])) for s in p.sobre[clave] if s.que == "recorre" and m[0] in s.nombres), "")
        if not campo:
            continue
        numero = lambda x: int(x) if x.isdigit() else x                    # noqa: E731
        datos: Dict[str, Any] = {"capacidad": numero(campo)}
        if not sube:                                                       # la vuelta baja: lo que se guarda es el flujo que pasa, y lo que cabe es otro campo
            otro = re.search(rf"\.(\w+)(?:-|>=?|==|!=)[\w.\[\]]*\.{campo}(?!\w)|\.{campo}(?:<=?|==|!=)[\w.\[\]]*\.(\w+)", todo)
            if not otro or campo.isdigit():
                continue
            datos = {"capacidad": otro.group(1) or otro.group(2), "flujo": campo}
        suya = re.search(rf"(?<!\w){corto}\[(\w+)\.\w+\]\[\1\.(\w+)\]\.{campo}(?!\w)", todo)
        if suya or vuelta:                                                 # g[e.to][e.inversa]: dónde está la otra, que no es ni un peso ni un coste
            datos["vuelta"] = suya.group(2) if suya else numero(vuelta)
        for w in p.usos.values():
            if w is u or w.datos.get("aristas_en") == clave:
                w.datos.update(datos)


def _intervalos(p: _Programa) -> None:
    """if (l >= fin) fin = r;  → cada elemento va de l a r"""
    for clave in list(p.sobre):
        for bucle, camino in _elementos(p, clave):
            codigo = "\n".join(p.lineas[bucle[0] - 1:bucle[1]])
            for n, ss in p.asigna.items():
                fin = next((t for s in ss if s.que == "asigna" and s.op == "=" and bucle[0] <= s.linea <= bucle[1] and not s.acceso
                            for t in [re.sub(rf"^max\({n},(.+)\)$|^max\((.+),{n}\)$", r"\1\2", s.texto)] if camino(t)), None)
                acaba = fin and camino(fin)
                for m in re.finditer(rf"(?<![\w.\[\]*/%+-])([\w.\[\]]+)[<>]=?{n}(?![\w.\[(*/%+-])|(?<![\w.*/%+-]){n}[<>]=?([\w.\[\]]+)(?![\w.\[(*/%+-])", codigo) if acaba else ():      # de «x - h > fin», h no es donde empieza nada
                    ini = m.group(1) or m.group(2)
                    empieza = camino(ini)
                    if empieza and empieza != acaba:
                        p.apunta(clave, "intervalos", m.group())
                        p.usos[clave].datos.setdefault("tramo", {"campos": [empieza, acaba], "nombres": [ini, fin], "raya": n})
                        p.usos[clave].recorre.setdefault(ini, set()).add(bucle)
            # O se unen los que se pisan: if (l <= Y.back().second) Y.back().second = max(Y.back().second, r)
            ultimo = r"\w+(?:\[-1\]\[1\]|\.back\(\)(?:\.\w+|\[1\]))"
            for m in re.finditer(rf"(?:([\w.\[\]]+)[<>]=?)?(?<![\w.])({ultimo})(?:[<>]=?([\w.\[\]]+))?", codigo):
                ini, q = m.group(1) or m.group(3), re.escape(m.group(2))
                alarga = re.search(rf"{q}=(?:max\({q},([^,()]+)\)|max\(([^,()]+),{q}\)|([\w.\[\]]+))", codigo)
                fin = alarga and next(filter(None, alarga.groups()))
                empieza, acaba = ini and camino(ini), fin and camino(fin)
                otra = re.match(r"\w+", m.group(2)).group()
                if empieza and acaba and empieza != acaba and otra in p.usos:
                    p.apunta(clave, "intervalos", m.group())
                    p.apunta(otra, "intervalos", alarga.group())
                    p.usos[clave].datos.setdefault("tramo", {"campos": [empieza, acaba], "nombres": [ini, fin], "raya": m.group(2)})
                    p.usos[clave].recorre.setdefault(ini, set()).add(bucle)
                    p.usos[otra].datos.setdefault("tramo", {"campos": [[0], [1]] if re.search(r"(second|\[1\])$", m.group(2)) else [empieza, acaba]})


_X = r"[A-Za-z_]\w*(?:\[[^\[\]]*\]|\([^()]*\))?"           # x, s[i], f(i)
_DE = r"(?:[A-Za-z_]\w*(?:\[[^\[\]]*\]|\.back\(\)|\.front\(\))?)"          # de quién son los campos: r, X[i], X.back()
_RECTA = re.compile(rf"(?<![\w.\])*/%-])(?:(?P<de>{_DE})(?P<k>\.\w+|\[\d\])\*(?P<x>{_X})\+(?P=de)(?P<b>\.\w+|\[\d\])|(?P<k2>[A-Za-z_]\w*)\*(?P<x2>{_X})\+(?P<b2>[A-Za-z_]\w*))(?![\w.\[(*/%])")


def rectas(codigo: str) -> List[Tuple[str, str, str, str]]:
    """Dónde se hace k * x + b: (de quién son k y b, k, b, x). Sin dueño, k y b son campos del objeto en cuyo método se está, o dos nombres sueltos."""
    res = []
    for m in _RECTA.finditer(codigo):
        de, k, x, b = (m["de"], m["k"].strip(".[]"), m["x"], m["b"].strip(".[]")) if m["de"] else ("", m["k2"], m["x2"], m["b2"])
        if k != b:
            res.append((de, k, b, x))
    return res


def rectas_de(codigo: str, campos: Iterable[str]) -> Optional[Dict[str, Any]]:
    """Si un struct con estos campos se usa como una recta: qué campos son k y b, y dónde se la evalúa."""
    hay = set(campos)
    for _, k, b, x in rectas(_junto(codigo).replace("this->", "").replace("self.", "").replace("->", ".")):
        for u, v in ((k, x), (x, k)):                                     # m * x + b, o x * m + b
            if {u, b} <= hay and v not in hay and u != b:
                return {"campos": [u, b], "x": v}
    return None


def _rectas(p: _Programa) -> None:
    """Rectas guardadas en un par: hull[i].first * x + hull[i].second, o auto [m, b] = hull[i]; … m * x + b. Las de un struct se ven en rectas_de()."""
    for de, k, b, x in rectas("\n".join(p.lineas)):
        corto, van = re.match(r"\w*", de).group(), []                      # (lista, campos)
        orden = {"first": 0, "second": 1, "0": 0, "1": 1}
        if de and k in orden and b in orden:
            claves = {c for c in p.usos if c.split(".")[-1] == corto} | {a.clave for s in p.asigna.get(corto, []) for a in s.dentro if s.que == "llama" or s.op == "="} | \
                {c for c, ss in p.sobre.items() if any(s.que == "recorre" and s.nombres == [corto] and not s.acceso.indices for s in ss)}
            van = [(c, [orden[k], orden[b]], x) for c in claves]
        for u, v in ((k, x), (x, k)) if not de else ():
            for s in p.asigna.get(u, []):
                if u in s.nombres and b in s.nombres and u != b:          # m, b = hull[i];  o m, b = recta, con recta lo que se le pasa a la función
                    van += [(a.clave, [s.nombres.index(u), s.nombres.index(b)], v) for a in s.dentro or [a for q in p.asigna.get(s.texto, []) if q.que == "llama" or q.op == "=" for a in q.dentro]]
        for clave, campos, donde in van:
            p.apunta(clave, "rectas", f"{de}{k}*{x}+{b}")
            p.usos[clave].datos.setdefault("rectas", {"campos": campos, "x": donde})


# ── Geometría: hacia qué lado se gira ─────────────────────────────────────────
_PUNTO = r"[A-Za-z_]\w*(?:\[(?:[^\[\]]|\[[^\[\]]*\])*\]|\.(?!(?:x|y|X|Y|first|second|real|imag)\b)[A-Za-z_]\w*(?:\(\))?)*?"       # a, p[i], h.back(), p[(i+1)%n]
_EJE = r"(?:\.(?:x|y|X|Y|first|second)\b|\[[01]\]|\.(?:real|imag)\(\)|\.(?:real|imag)\b)"
_RESTA = rf"\(({_PUNTO})({_EJE})-({_PUNTO})({_EJE})\)"
_YA = r"(?:\([\w ]+\)|1(?:LL|ll|\.0?)\*)?"                               # (long long), 1LL *
_SIGNO = r"\)?(?:-|[<>]=?|[!=]=)\(?"                                    # a * b - c * d, o a * b < c * d
_CRUZ = re.compile(rf"{_YA}{_RESTA}\*{_YA}{_RESTA}{_SIGNO}{_YA}{_RESTA}\*{_YA}{_RESTA}")
_CRUZ_SUELTA = re.compile(rf"{_YA}\((\w+)-(\w+)\)\*{_YA}\((\w+)-(\w+)\){_SIGNO}{_YA}\((\w+)-(\w+)\)\*{_YA}\((\w+)-(\w+)\)")
_CRUZ_DOS = re.compile(rf"(?<![\w.])(\w+)({_EJE})\*(\w+)({_EJE})-(\w+)({_EJE})\*(\w+)({_EJE})|(?<![\w.])()([xyXY])\*(\w+)({_EJE})-()([xyXY])\*(\w+)({_EJE})|conj\((\w+)\)\*(\w+)\)(?:\.imag\(\))?")
_VECTOR = rf"\(?({_PUNTO})-({_PUNTO})\)?"
_CRUZ_CONJ = re.compile(rf"conj\(({_PUNTO})-({_PUNTO})\)\*\(({_PUNTO})-({_PUNTO})\)")


def _es_y(eje: str) -> bool:
    return eje.lstrip(".").lower().startswith(("y", "second", "imag", "[1"))


Vectores = List[List[str]]         # de dónde a dónde va cada uno de los dos: [["a", "b"], ["a", "c"]]


def _de_la_base(u: List[str], v: List[str], orden: Callable[[str], Any]) -> Vectores:
    """Primero, el que hace de recta: el de a a b si el otro sale de b; y si los dos salen de a, el que va al que se nombra antes."""
    return [v, u] if v[1] == u[0] or u[0] == v[0] and orden(v[1]) < orden(u[1]) else [u, v]


def _cabeza(lineas: List[str], n: int, nombre: str) -> Optional["re.Match[str]"]:
    """La función en la que está esa línea, si `nombre` es uno de sus parámetros y empieza ahí mismo o poco antes: su nombre y sus parámetros."""
    for q in range(n, max(-1, n - 4), -1):
        m = re.search(r"(\w+|operator[*^%/])\(((?:[^()]|\(\))*)\)(?:const)?(?:\{|:|$|->)", lineas[q])
        if m and m.group(1) not in ("if", "while", "for", "return") and re.search(rf"(?<!\w){re.escape(nombre)}(?!\w)", m.group(2)):
            return m
    return None


def giros(codigo: str) -> Dict[str, List[Vectores]]:
    """El producto vectorial de b - a y c - a dice a qué lado de la recta de a a b queda c. En qué líneas se hace, y con qué puntos:
    {"12": [[["a", "b"], ["a", "c"]]]}. Con x1, y1, x2… sueltas, cada punto es "(x1,y1)"."""
    lineas = re.sub(r"\bself\.(?=\w)", "", _junto(codigo).replace("this->", "").replace("->", ".")).split("\n")
    res: Dict[str, List[Vectores]] = defaultdict(list)
    for n, li in enumerate(lineas):
        if li[-1:] in tuple("-+*<>=(,") and n + 1 < len(lineas):            # sigue en la línea de abajo
            li += lineas[n + 1]
        for m in _CRUZ.finditer(li):                                       # (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
            g = m.groups()
            f = [(g[i], g[i + 2], _es_y(g[i + 1])) for i in range(0, 16, 4) if _es_y(g[i + 1]) == _es_y(g[i + 3])]
            if len(f) == 4 and f[0][2] != f[1][2] and f[2][2] != f[3][2] and f[0][:2] != f[1][:2] and {f[0][:2], f[1][:2]} == {f[2][:2], f[3][:2]}:
                de = _cabeza(lineas, n, f[0][0])
                res[str(n + 1)].append(_de_la_base([f[0][1], f[0][0]], [f[1][1], f[1][0]], lambda t: de.group(2).find(t) if de else 0))
        for m in _CRUZ_CONJ.finditer(li):                                  # (conj(b - a) * (c - a)).imag(), con complejos
            res[str(n + 1)].append(_de_la_base([m[2], m[1]], [m[4], m[3]], lambda t: 0))
        for m in _CRUZ_SUELTA.finditer(li):                                # (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
            g = m.groups()
            otra = lambda t: re.sub(r"[xyXY]", lambda q: {"x": "y", "y": "x", "X": "Y", "Y": "X"}[q.group()], t, count=1)      # noqa: E731
            pares = [(g[i], g[i + 1]) for i in range(0, 8, 2)]
            if all(re.search("[xyXY]", t) for t in g) and tuple(map(otra, pares[0])) in pares[2:] and tuple(map(otra, pares[1])) in pares[2:] and pares[0] != tuple(map(otra, pares[1])):
                junta = lambda t: f"({t},{otra(t)})" if re.search("[xyXY]", t).group() in "xX" else f"({otra(t)},{t})"      # noqa: E731
                res[str(n + 1)].append(_de_la_base(*([junta(a), junta(b)] for b, a in pares[:2]), str))
    # Y los que lo hacen con vectores: cruz(b - a, c - a), (b - a).cruz(c - a), a.cruz(b, c) o (b - a) ^ (c - a)
    for n, li in enumerate(lineas):
        m = _CRUZ_DOS.search(li)
        if not m:
            continue
        g = [x for x in m.groups() if x is not None]
        if len(g) == 8 and not (g[0] == g[4] and g[2] == g[6] and _es_y(g[1]) != _es_y(g[3]) and _es_y(g[5]) != _es_y(g[7]) and _es_y(g[1]) != _es_y(g[5])
                                or g[0] == g[6] and g[2] == g[4] and _es_y(g[1]) == _es_y(g[5]) != _es_y(g[7])):
            continue
        a, b = (g[0], g[2]) if len(g) == 8 else g
        cabeza = _cabeza(lineas, n, b)
        if not cabeza:
            continue
        f, suelta = cabeza.group(1), a and re.search(rf"(?<!\w){a}(?!\w)", cabeza.group(2))
        corto = re.escape(f[8:] if f.startswith("operator") else f)
        if f.startswith("operator"):
            patrones = [(rf"\(({_PUNTO})-({_PUNTO})\){corto}\(({_PUNTO})-({_PUNTO})\)", (1, 0, 3, 2))]
        elif suelta:
            patrones = [(rf"(?<![\w.]){corto}\({_VECTOR},{_VECTOR}\)", (1, 0, 3, 2))]
        else:
            patrones = [(rf"\(({_PUNTO})-({_PUNTO})\)\.{corto}\({_VECTOR}\)", (1, 0, 3, 2)), (rf"(?<![\w.)])({_PUNTO})\.{corto}\(({_PUNTO}),({_PUNTO})\)", (0, 1, 0, 2))]
        for k, otra_linea in enumerate(lineas, 1):
            for patron, orden in patrones:
                for q in re.finditer(patron, otra_linea):
                    v = [q.groups()[i] for i in orden]
                    if "*" not in q.group() or f.startswith("operator"):
                        v = _de_la_base(v[:2], v[2:], lambda t: 0)
                        if v not in res[str(k)]:
                            res[str(k)].append(v)
    return {k: v for k, v in res.items() if v}


def _matrices(p: _Programa) -> None:
    """X[u][v] es una matriz de adyacencia si v acaba haciendo de u: dfs(v), q.push(v), t = v…; o si se rellena con X[a][b] y X[b][a]."""
    empuja: Dict[str, Set[str]] = defaultdict(set)
    for clave, sobre in p.sobre.items():
        for s in sobre:
            if s.que == "metodo" and not s.acceso.indices and s.nombre not in ("sort", "iota"):
                empuja[clave.split(".")[-1]] |= {s.texto.split(",")[-1].strip("(){}")}
    for clave, u in p.usos.items():
        mias = [s for s in p.sobre[clave] if s.que == "asigna" and len(s.acceso.indices) == 2]
        if any(a.clave == clave and a.indices != s.acceso.indices and a.indices[::-1] != s.acceso.indices and len(a.indices) == 2 and s.op == "=" for s in mias for a in s.dentro):
            continue                                                      # se calcula a partir de sí misma: es una tabla de DP
        if any(re.search(r"[-+]", i) for a in p.accesos[clave] if len(a.indices) == 2 for i in a.indices if not re.fullmatch(r"\w+-1", i)):
            continue                                                      # X[i+1][j]: un mapa
        puestas = {tuple(s.acceso.indices) for s in mias if all(NOMBRE.fullmatch(i) for i in s.acceso.indices) and s.acceso.indices[0] != s.acceso.indices[1]}
        simetrica = next((x for x in puestas if x[::-1] in puestas), None)
        if simetrica and any(a.clave != clave and a.indices[:1] == [i] for a in (x for w in p.accesos.values() for x in w) for par in u.pares for i in par):
            p.apunta(clave, "matriz", f"[{simetrica[0]}][{simetrica[1]}] y [{simetrica[1]}][{simetrica[0]}]")
            u.datos["simetrica"] = True
        for (i, j), rangos in u.pares.items():
            llega = any(s.que == "llama" and s.texto == j and s.desde and any(r[0] <= s.desde <= r[1] for r in rangos) for s in p.asigna.get(i, [])) and \
                not any(s.que == "llama" and s.texto == j and any(r[0] <= s.desde <= r[1] for r in rangos) for s in p.asigna.get(j, []))
            def sale_de(v: str) -> bool:                                  # v = q.front(), y j es de lo que se mete en q
                return any(s.que == "asigna" and any(j in metidos and re.search(rf"\b{re.escape(c)}(\.|\[|\b.*pop)", s.texto) for c, metidos in empuja.items()) for s in p.asigna.get(v, []))
            sale = sale_de(i) and not sale_de(j)                          # si salen los dos, son las coordenadas de una casilla
            # Dijkstra o Prim sin cola: t = j, el más cercano, y luego d[j] = min(d[j], d[t] + X[t][j])
            relaja = any(s.op == "=" and s.texto == j for s in p.asigna.get(i, [])) and any(s.que == "asigna" and s.acceso and s.acceso.indices == [j] and any(a.clave == clave and a.indices == [i, j] for a in s.dentro) for s in p.sucesos)
            if llega or sale or relaja:
                p.apunta(clave, "matriz", f"[{i}][{j}]")


# ── Una estructura repartida en varias listas ─────────────────────────────────
_PIEZA = re.compile(r"\(?(?:[\w.]+\.)?(\w+)\[([A-Za-z_]\w*)\]((?:\[\w+\]|\.\w+)*)\)?")
Pieza = Tuple[str, str]                                                    # (estructura, cómo se sigue): ("ls", ""), ("ch", "[0]"), ("arista", ".sig")


def _pieza(t: str, dentro: Iterable[Acceso]) -> Optional[Tuple[str, str, str, Acceso]]:
    """'arista[i].sig' → ('arista', 'i', '.sig', su acceso)"""
    m = _PIEZA.fullmatch(t)
    a = m and next((a for a in dentro if a.clave.split(".")[-1] == m.group(1) and a.indices[:1] == [m.group(2)]), None)
    return (a.clave, m.group(2), m.group(3), a) if a else None


def _ruta(resto: str) -> List[Any]:
    """'.s[0]' → ['s', 0]"""
    return [a if a else int(b) if b.isdigit() else b for a, b in re.findall(r"\.(\w+)|\[(\w+)\]", resto)]


Sitio = Tuple[Rango, str]                                                  # en esa función, esa variable: (3, 16), "p"


def _piezas_de(p: _Programa, sitios: Set[Sitio], bucle: Optional[Rango] = None) -> List[Pieza]:
    """Todo lo que se mira en la posición que dicen esas variables: ("val", ""), ("arista", ".peso")…"""
    res: Dict[Pieza, None] = {}
    for clave, accesos in p.accesos.items():
        for a in accesos:
            if not a.indices or (a.funcion, a.indices[0]) not in sitios or bucle and a.bucle != bucle:
                continue
            resto, desde, hasta = "".join(f"[{i}]" for i in a.indices[1:]), *(bucle or a.funcion)
            de_struct = rf"(?<!\w){re.escape(clave.split('.')[-1])}\[{re.escape(a.indices[0])}\]\.(\w+)(?![\w(])"
            campos = [] if resto else [m.group(1) for li in p.lineas[desde - 1:hasta] for m in re.finditer(de_struct, li)]
            res.update({(clave, r): None for r in [f".{c}" for c in campos] or [resto]})
    return list(res)


_IZQUIERDA, _DERECHA = re.compile(r"l|i(?!d)", re.I), re.compile(r"r|d", re.I)


def _saltos(p: _Programa) -> Dict[Rango, List[Tuple[str, Pieza, str, Acceso]]]:
    """Cada u = izq[u], o recorre(izq[u]) dentro de recorre: función → (variable, pieza, asigna o llama, el acceso)."""
    res: Dict[Rango, List[Tuple[str, Pieza, str, Acceso]]] = defaultdict(list)
    for s in p.sucesos:
        if s.que not in ("asigna", "llama") or s.op != "=" or not s.nombre:
            continue
        van = [_pieza(s.texto, s.dentro)]
        if s.que == "llama" and NOMBRE.fullmatch(s.texto):                  # int a = izq[u], b = der[u]; recorre(a); recorre(b);
            van = [q for x in p.asigna.get(s.texto, []) if x.op == "=" and x.dentro for q in [_pieza(x.texto, x.dentro)] if q and q[1] == s.nombre]
        for q in van:
            if q and (q[1] == s.nombre if s.que == "asigna" else s.linea == q[3].funcion[0]):
                res[q[3].funcion].append((q[1], (q[0], q[2]), s.que, q[3]))
    return res


def _repartidas(p: _Programa) -> None:
    """Un árbol en dos listas (izq[u] y der[u], o hijo[u][0] y hijo[u][1]); el grafo de head, nxt y to; una lista enlazada en ne."""
    saltos: Dict[Rango, List[Tuple[str, Pieza, str, Acceso]]] = defaultdict(list)
    todos = _saltos(p)
    for f, ss in todos.items():
        for v, q, que, a in ss:
            suyos = p.usos[q[0]].hechos
            # Un trie también baja por hijo[u][c], pero no va por los dos lados: el 0 y el 1
            los_dos = {x[1][-3:] for tt in todos.values() for _, x, _, _ in tt if x[0] == q[0]} >= {"[0]", "[1]"} and any(s.que == "compara" and s.acceso.clave == q[0] or s.que == "campo" and s.acceso.clave == q[0] for s in p.sucesos)
            if not suyos.keys() & {"busca_raiz", "salto_binario"} and ("crea_nodo" not in suyos or los_dos):
                saltos[f].append((v, q, que, a))
    _arbol_repartido(p, saltos)
    _lista_repartida(p, saltos)


_AZAR = re.compile(r"(?<![\w.])(?:std::)?(?:rand|random|randint|randrange|getrandbits|[lm]rand48)\(|\brandom\.")


def _lo_que_menos_dice(p: _Programa, q: Pieza) -> Tuple[bool, bool, bool]:
    """De lo que hay en un nodo, va primero lo que es suyo. Detrás, los avisos que solo se ponen y se quitan, lo que se calcula con
    lo de sus hijos (tamaños, sumas) y, al final, lo que sale al azar: la prioridad de un treap no dice nada a quien lo mira."""
    generan = {n for li in p.lineas for n in re.findall(r"\b(?:mt19937(?:_64)?|default_random_engine|minstd_rand0?)(?: |&)*(\w+)", li)}
    textos, corto = [t for _, t in _guardado(p, q)], re.escape(q[0].split(".")[-1])
    campo = re.escape(q[1])
    return (any(_AZAR.search(t) or any(re.search(rf"(?<![\w.]){n}\(", t) for n in generan) for t in textos),
            any(re.search(rf"(?<!\w){corto}\[(?:[^\[\]]|\[[^\[\]]*\])*\]{campo}(?!\w)", t) for t in textos if not re.fullmatch(rf"(?:[\w.]+\.)?{corto}\[\w+\]{campo}", t)),
            bool(textos) and all(re.fullmatch(r"-?\d+|true|false|True|False|None|nullptr", t) for t in textos))


def _guardado(p: _Programa, q: Pieza) -> Set[Tuple[str, str]]:
    """Lo que se escribe en esa pieza: izq[p] = u → ('p', 'u'). Y si las listas crecen, con i = len(valor), sig.append(u) → ('i', 'u')."""
    res = {(s.acceso.indices[0], s.texto) for s in p.sobre[q[0]] if s.op == "=" and s.acceso.indices and (
        s.que == "asigna" and "".join(f"[{i}]" for i in s.acceso.indices[1:]) == q[1] or s.que == "campo" and s.destino.endswith("]" + q[1]))}
    for s in p.sobre[q[0]] if not q[1] else ():
        if s.que == "metodo" and s.nombre in ("append", "push_back") and not s.acceso.indices:
            f = s.acceso.funcion
            res |= {(n, s.texto) for n, xs in p.asigna.items() for x in xs if x.que == "asigna" and x.op == "=" and f[0] <= x.linea <= f[1] and re.fullmatch(r"len\([\w.]+\)|[\w.]+\.size\(\)", x.texto)}
    return res


def _son_dos_lados(p: _Programa, ss: List[Tuple[str, Pieza, str, Acceso]], una: Pieza, otra: Pieza) -> bool:
    """¿Son los dos hijos de un nodo? Se baja por uno o por el otro en el mismo sitio, y nunca se guarda lo mismo en los dos:
    padre[v] = u y salto[v] = u llevan los dos hacia arriba, y en el histograma más[i] = j, a cada lado."""
    if una[0] != otra[0]:
        juntos: Dict[Tuple[str, Any], Set[Pieza]] = defaultdict(set)
        for v, q, que, a in ss:
            juntos[v, a.bucle if que == "asigna" else None].add(q)
        def rehace(q: Pieza) -> bool:                                      # der[a] = junta(der[a], b)
            return any(re.search(rf"\w\(.*(?<!\w){re.escape(q[0].split('.')[-1])}\[{re.escape(i)}\]{re.escape(q[1])}(?!\w)", t) for i, t in _guardado(p, q))
        if bool(una[1]) != bool(otra[1]) or {una, otra} not in juntos.values() and not (rehace(una) and rehace(otra)):
            return False
    fija = lambda v: not NOMBRE.fullmatch(v) or all(re.fullmatch(r"-?\d+|None|nullptr|NULL", s.texto) for s in p.asigna.get(v, []))      # noqa: E731    # NIL
    def cambia(v: str) -> bool:                                            # int h = pon(…); t[p].izq = h;  y en el else, otra h
        donde = [s.linea for s in p.sobre[una[0]] if s.texto == v and s.que in ("asigna", "campo")]
        return una[0] == otra[0] and any(min(donde) < s.linea <= max(donde) for s in p.asigna.get(v, []) if s.que == "asigna")
    return all(fija(v) or cambia(v) for _, v in _guardado(p, una) & _guardado(p, otra))


def _es_un_lado(p: _Programa, clave: str, resto: str) -> bool:
    """En hijo[u][c], ¿la c es 0 o 1? Lo es si en otro sitio pone hijo[u][0] y hijo[u][1], o hijo[u][c^1]."""
    corto, c = re.escape((resto.split("[")[0].strip(".") or clave.split(".")[-1])), re.escape(resto[resto.index("[") + 1:-1])
    otros = {x for li in p.lineas for x in re.findall(rf"(?<!\w){corto}(?:\[[^\[\]]*\])?\[([^\[\]]*)\]", li)}
    return {"0", "1"} <= otros or any(re.fullmatch(r"\(?\w+\)?\^1|1\^\(?\w+\)?|!\w+|1-\w+|not \w+", x) for x in otros) or any(re.search(rf"(?<!\w){c}(<2|<=1)(?!\w)|for {c} in(\(0,1\)| range\(2\))", li) for li in p.lineas)


def _arbol_repartido(p: _Programa, saltos: Dict[Rango, List[Tuple[str, Pieza, str, Acceso]]]) -> None:
    for f, ss in list(saltos.items()):
        piezas = list(dict.fromkeys(q for _, q, _, _ in ss))
        if len(piezas) == 1:                                               # montículo izquierdista: solo baja por un lado, pero cambia un hijo por otro
            for s in p.sucesos:
                q = _pieza(s.texto, [a for k, w in p.accesos.items() if k.split(".")[-1] == s.texto.split("[")[0].split(".")[-1] for a in w if a.funcion == f]) if s.que == "metodo" and s.nombre == "swap" and s.acceso.funcion == f else None
                cambia = [(s.acceso.clave, "".join(f"[{i}]" for i in s.acceso.indices[1:])), (q[0], q[2])] if q and q[1] == s.acceso.indices[0] else []
                if piezas[0] in cambia and cambia[0] != cambia[1]:
                    piezas = cambia
                    ss = saltos[f] = ss + [(q[1], x, "asigna", q[3]) for x in cambia]
                    break
        suelta = next((q for q in piezas if re.fullmatch(r"(\.\w+)?\[[A-Za-z_]\w*\]", q[1])), None)      # u = hijo[u][c]
        if suelta and _es_un_lado(p, *suelta):
            hijos = [(suelta[0], suelta[1][:suelta[1].index("[")] + f"[{k}]") for k in (0, 1)]
        elif not suelta and len(piezas) == 2 and _son_dos_lados(p, ss, *piezas):
            hijos = piezas
        else:
            continue
        if any(not r and "dos_indices" in p.usos[k].hechos or re.search(r"\[[A-Za-z_]", r) for k, r in hijos):
            continue
        nombre = [r.strip(".") or k.split(".")[-1] for k, r in hijos]
        if not suelta and (_DERECHA.match(nombre[0]) and _IZQUIERDA.match(nombre[1]) or hijos[0][1].endswith("[1]")):
            hijos.reverse()
        # Las variables que dicen un nodo: las que bajan por él, y las que lo reciben en las funciones a las que se les pasa
        sitios = {(f, v) for f, tt in saltos.items() for v, q, _, _ in tt if q in hijos or q == suelta}
        sitios |= {(a.funcion, a.indices[0]) for k in {k for k, _ in hijos} for a in p.accesos[k] if a.indices and NOMBRE.fullmatch(a.indices[0])}
        empieza = {a.funcion[0]: a.funcion for w in p.accesos.values() for a in w}
        for _ in range(3):
            for s in p.sucesos:
                if s.que == "llama" and s.linea in empieza and any(s.texto == v and f[0] <= s.desde <= f[1] for f, v in list(sitios)):
                    sitios.add((empieza[s.linea], s.nombre))
                elif s.que == "asigna" and s.nombre and s.op == "=" and NOMBRE.fullmatch(s.texto):      # p = u
                    sitios |= {(f, x) for f, v in sitios if v in (s.nombre, s.texto) and f[0] <= s.linea <= f[1] for x in (s.nombre, s.texto)}
        vuelve = _de_vuelta(p, sitios, [q for q in _piezas_de(p, sitios) if q not in hijos and q != suelta])
        de_hijos = {(k, "." + str(_ruta(r)[0])) for k, r in hijos if r and isinstance(_ruta(r)[0], str)}      # el s de tr[u].s[0]
        fuera = {(s.funcion, s.texto) for s in p.sucesos if s.que == "llama" and s.linea in empieza and (empieza[s.linea], s.nombre) in sitios and NOMBRE.fullmatch(s.texto)}      # raiz = junta(raiz, i): esa i también
        valen = [q for q in _piezas_de(p, sitios | fuera) if q not in hijos and q != suelta and q not in de_hijos and (q[0] not in {k for k, _ in hijos} or q[1][:1] == ".") and "[" not in q[1]]
        miradas = {s.acceso.clave for s in p.sucesos if s.que == "compara" and (s.acceso.funcion, s.acceso.indices[0]) in sitios}
        senalan: Dict[str, Set[Rango]] = defaultdict(set)
        recibidas = {s.nombre for s in p.sucesos if s.que == "llama"}
        for f, v in sitios:                                                # la raíz, que usan varias funciones y no recibe ninguna, es una global
            senalan[v].add(f if v in recibidas or len({g for g, w in sitios if w == v}) < 2 else (0, 10**9))
        for s in p.sucesos:                                                # inserta(raiz, …), desde fuera
            m = re.fullmatch(r"([A-Za-z_][\w.]*)(\[[^\[\]]*\])?", s.texto) if s.que == "llama" and s.linea in empieza and (empieza[s.linea], s.nombre) in sitios else None
            if m and m.group(1) not in {k.split(".")[-1] for k, _ in hijos} and not any(f[0] <= s.desde <= f[1] for f, _ in sitios):
                senalan[m.group(1)].add(s.funcion if m.group(1) in {v for _, v in sitios} else (0, 10**9))
        p.usos[hijos[0][0]].datos.setdefault("junta", {
            "que": "arbol", "hijos": [[k, _ruta(r)] for k, r in hijos], "valores": [[k, _ruta(r)] for k, r in sorted(valen, key=lambda q: (*_lo_que_menos_dice(p, q), q[0] not in miradas)) if (k, r) not in vuelve],
            "vuelve": [[k, _ruta(r)] for k, r in vuelve],
            "nombres": {n: [list(r) for r in sorted(rs)] for n, rs in sorted(senalan.items())}})
        return


def _de_vuelta(p: _Programa, sitios: Set[Sitio], piezas: List[Pieza]) -> List[Pieza]:
    """Las que también llevan a otro nodo, pero hacia atrás: padre[u], ant[i]. Lo que hay en ellas se usa como una posición más."""
    res = []
    for q in piezas:
        texto = {f"{q[0].split('.')[-1]}[{v}]{q[1]}" for _, v in sitios}
        if any(s.que == "asigna" and s.op == "=" and s.texto in texto and any(v == s.nombre and f[0] <= s.linea <= f[1] for f, v in sitios) for ss in p.asigna.values() for s in ss):
            res.append(q)
    return res


def _sitios(p: _Programa, clave: str) -> Set[Sitio]:
    """Las variables que se usan tal cual como posición en esa lista: la i de sig[i]."""
    return {(a.funcion, a.indices[0]) for a in p.accesos[clave] if a.indices and NOMBRE.fullmatch(a.indices[0])}


def _mete_detras(p: _Programa, sigue: Pieza) -> bool:
    """sig[i] = sig[k]; sig[k] = i: poner uno detrás de otro solo se hace en una lista enlazada."""
    hay, corto = _guardado(p, sigue), re.escape(sigue[0].split(".")[-1])
    return any(m and any(j == m.group(1) and x.strip("+") == i.strip("+") for j, x in hay) for i, t in hay for m in [re.fullmatch(rf"(?:[\w.]+\.)?{corto}\[(\w+)\]{re.escape(sigue[1])}", t)])


def _de_vuelta_a(p: _Programa, sigue: Pieza, piezas: List[Pieza]) -> List[Pieza]:
    """La que lleva al de antes: ant[sig[k]] = i, o sig[ant[k]] = sig[k]."""
    corto = re.escape(sigue[0].split(".")[-1])
    return [q for q in piezas if any(re.fullmatch(rf"(?:[\w.]+\.)?{corto}\[\w+\]{re.escape(sigue[1])}", i) for i, _ in _guardado(p, q))
            or any(re.fullmatch(rf"(?:[\w.]+\.)?{re.escape(q[0].split('.')[-1])}\[\w+\]{re.escape(q[1])}", i) for i, _ in _guardado(p, sigue))]


def _lista_repartida(p: _Programa, saltos: Dict[Rango, List[Tuple[str, Pieza, str, Acceso]]]) -> None:
    for f, ss in saltos.items():
        for i, sigue, que, salta in ss:
            if que != "asigna" or "dos_indices" in p.usos[sigue[0]].hechos or sigue[1] and not re.fullmatch(r"\.\w+", sigue[1]):
                continue
            empieza = [s for s in p.asigna.get(i, []) if s.que == "asigna" and s.op == "=" and f[0] <= s.linea <= f[1] and s.texto != f"{sigue[0].split('.')[-1]}[{i}]{sigue[1]}"]
            for s in empieza:
                m = re.fullmatch(r"(?:[\w.]+\.)?(\w+)(\[.+\])?", s.texto)
                cabeza = next((a for a in s.dentro if m.group(2) and a.clave.split(".")[-1] == m.group(1) and len(a.indices) == 1 and s.texto.endswith(f"[{a.indices[0]}]")), None) if m else None
                if not m or m.group(1).isdigit() or m.group(2) and cabeza is None:
                    continue
                if cabeza and cabeza.clave == sigue[0]:                    # for (i = sig[0]; i; i = sig[i]): el 0 hace de principio y de final
                    if cabeza.indices[0].isdigit() and _mete_detras(p, sigue):
                        todas = [q for q in _piezas_de(p, {(g, v) for g, w in _sitios(p, sigue[0]) for v in [w]}) if q != sigue and "[" not in q[1] and (q[1] or not sigue[1] or q[0] != sigue[0])]
                        vuelve = _de_vuelta_a(p, sigue, todas)
                        p.usos[sigue[0]].datos.setdefault("junta", {
                            "que": "lista", "primero": int(cabeza.indices[0]), "sigue": [sigue[0], _ruta(sigue[1])], "valores": [[k, _ruta(r)] for k, r in todas if (k, r) not in vuelve],
                            "vuelve": [[k, _ruta(r)] for k, r in vuelve], "nombres": {v: [list(g)] for g, v in sorted(_sitios(p, sigue[0]))}})
                        return
                    continue
                corto = m.group(1)
                engancha = rf"(?:^|[{{(,])(?:[\w.]+\.)?{re.escape(corto)}" + (r"\[" if cabeza else r"(?:$|[}),])")
                enlaza = [x for x in p.sobre[sigue[0]] if x.que in ("asigna", "campo", "metodo") and re.search(engancha, x.texto)]      # nxt[++n] = head[u]
                if not cabeza:                                             # y luego head = n. En padre[v] = u, la u sigue siendo la que era
                    enlaza = [x for x in enlaza if not x.acceso.indices or any(y.que == "asigna" and nombres(y.texto) & nombres(x.acceso.indices[0]) for y in p.asigna.get(corto, []))]
                if not enlaza:
                    continue
                todas = [q for q in _piezas_de(p, {(f, i)}, salta.bucle) if q != sigue and "[" not in q[1] and (q[1] or not sigue[1] or q[0] != sigue[0])]
                texto = lambda q: f"{q[0].split('.')[-1]}[{i}]{q[1]}"      # noqa: E731
                u = nombres(cabeza.indices[0]) if cabeza else set()
                vuelve = [] if cabeza else _de_vuelta(p, {(g, v) for g, tt in saltos.items() for v, _, _, _ in tt}, todas)
                destino, recibe = _destino(p, cabeza, [(q, texto(q)) for q in todas], u, f) if cabeza else (None, set())
                datos = {"que": "grafo" if destino else "lista", "cabeza": cabeza.clave if cabeza else s.texto, "sigue": [sigue[0], _ruta(sigue[1])],
                         "valores": [[k, _ruta(r)] for k, r in todas if (k, r) != destino and (k, r) not in vuelve], "vuelve": [[k, _ruta(r)] for k, r in vuelve]}
                donde = p.usos[cabeza.clave if cabeza else sigue[0]]
                if destino:
                    datos["destino"] = [destino[0], _ruta(destino[1])]
                    for n in u | recibe:
                        donde.recorre.setdefault(n, set()).add(cabeza.bucle)
                    p.apunta(cabeza.clave, "estrella", f"{i} = {s.texto}")
                    residuo = [q for q in todas if any(re.search(r"\^1$", a.indices[0]) for a in p.accesos[q[0]] if a.indices)]      # f[i] -= x, f[i^1] += x: lo que aún cabe
                    if residuo:
                        datos["residuo"] = [residuo[0][0], _ruta(residuo[0][1])]
                else:
                    datos["nombres"] = {i: [list(f)], cabeza.clave if cabeza else s.texto: [[0, 10**9]]}
                donde.datos.setdefault("junta", datos)
                return


def _destino(p: _Programa, cabeza: Acceso, piezas: List[Tuple[Pieza, str]], u: Set[str], f: Rango) -> Tuple[Optional[Pieza], Set[str]]:
    """De lo que se mira en cada arista, qué dice a qué vértice lleva: lo que se usa como u. Y con qué nombres."""
    entra = {s.acceso.clave: re.sub(r"[{}()]", " ", s.texto) for s in p.sucesos if s.que == "metodo" and not s.acceso.indices and s.texto}
    for q, t in piezas:
        recibe = {n for n, ss in p.asigna.items() for s in ss if s.que == "asigna" and s.op == "=" and s.texto == t and f[0] <= s.linea <= f[1]}
        for v in recibe | {t}:
            llama = any(s.que == "llama" and s.texto == v and f[0] <= s.desde <= f[1] for n in u for s in p.asigna.get(n, []))
            indexa = any(clave != q[0] and any(a.indices[:1] == [v] and a.funcion == f for a in accesos) and any(a.indices[:1] and nombres(a.indices[0]) & u for a in accesos) for clave, accesos in p.accesos.items())
            encola = any(re.search(rf"(?<!\w){re.escape(v)}(?![\w\[.])", x) and _salen(p, c) & u for c, x in entra.items())
            if llama or indexa or encola:
                return q, recibe or {t}
    return None, set()


def _pregunta_si_visto(lineas: List[str], corto: str, x: str, v: str) -> Optional[Tuple[int, int, Any]]:
    """La primera línea que mira si ya se ha llegado a `v`: (seguridad, línea, cómo se sabe que aún no). `x` es su casilla en la lista `corto`:
    `if (!vis[v])`, `dist[v] == -1`, `v in vistos`, `d + w < dist[v]`…"""
    for i, li in enumerate(lineas):
        nulo = re.search(rf"{x}(?:==|!=|is (?:not )?)(-1|0|[Ff]alse|None|nullptr)\b", li)
        if re.search(rf"(?<!for )(?<![\w.]){v} ?(?:not )?in {corto}(?![\w.\[])|{corto}\.(?:count|contains|find)\({v}\)", li):
            return 3, i, "fuera"
        if nulo or re.search(rf"(?:!|\bnot |&&|\|\||\band |\bor |\bif ?\(?|\bwhile ?\(?){x}(?!(?:in|is|not)\b|[.\[+*/%<>=!-])", li):      # en Python, visto[v]and…: el espacio ya no está
            return 3, i, -1 if nulo and nulo.group(1) == "-1" else 0
        if re.search(rf"{x}(?:<0|>=0|>-1)\b", li):
            return 3, i, None
        if re.search(rf"[<>]=?{x}|{x}[<>]", li):                          # dist[u] + w < dist[v]
            return 1, i, None
    return None


def _apunta_en(p: _Programa, f: Rango, lista: str) -> bool:
    """¿Escribe esa función algo en la lista? vis[u] = true, vis.set(u)… o marca(u), si es la otra la que lo hace."""
    if "[]." in lista:                                                    # red[u].vista = true
        return any(re.search(rf"\.{re.escape(lista.split('[].')[1])}(?:=(?!=)|\+\+|[-+|]=)", li) for li in p.lineas[max(0, f[0] - 1):f[1]])
    x = rf"(?<![\w.]){re.escape(lista.split('.')[-1])}"
    escribe = re.compile(rf"{x}(?:\[[^\]]*\])+(?:=(?!=)|[-+|^&*]=|\+\+|--)|(?:\+\+|--){x}\[|{x}\.(?:set|flip|insert|emplace|add|append|push\w*)\(|{x}\|=")
    tramos = [f] + [g for g in {a.funcion for a in p.accesos[lista]} if any(s.que == "llama" and s.funcion == f and s.linea == g[0] for s in p.sucesos)]
    return any(escribe.search(li) for a, b in tramos for li in p.lineas[max(0, a - 1):b])


def _de_si_o_no(p: _Programa, lista: str) -> bool:
    """fuera[c] = true, o fuera.insert(c): dice quién ya no cuenta. pesado[u] = v guarda otra cosa."""
    pone = [s.texto for s in p.sobre[lista] if s.que == "asigna" and s.op == "=" and s.acceso.indices]
    return set(pone) <= {"0", "1", "true", "false", "True", "False"} and (bool({"1", "true", "True"} & set(pone)) or any(s.que == "metodo" and s.nombre in ("insert", "add", "emplace") for s in p.sobre[lista]))


def _cada_bucle(p: _Programa, clave: str, v: str, f: Rango, entre: Callable[..., List[Tuple[Tuple[int, bool, int], Dict[str, Any]]]]) -> List[Dict[str, Any]]:
    """Dos BFS seguidos en main, cada uno con su lista; o uno desde cada lado, y entonces lo visitado es lo de los dos (`tambien`). En `quiza`, las
    que en ese bucle solo se miran: si son parámetros, puede ser la del otro lado. [] si en todos los bucles de la función es lo mismo."""
    res, miran, fuera = [], [], []
    for r, bucle in sorted({((s.linea, s.hasta), s.acceso.bucle) for s in p.sobre[clave] if s.que == "recorre" and s.hasta and f[0] <= s.linea <= f[1]}):
        cuerpo, suya, otras = p.lineas[max(0, r[0] - 1):r[1]], None, []
        for k, x in entre(f, *r):
            corto = rf"(?<![\w.]){re.escape(x['lista'].split('.')[-1])}"
            if k[0] < 3:
                continue
            if not any(re.search(rf"{corto}\[{v}\]=(?!=)|{corto}\.(?:add|insert|emplace|set)\({v}\b", li) for li in cuerpo):
                otras.append(x)
            elif not suya:
                suya = x
        if suya:
            res.append({**suya, "lineas": list(r)})
            miran.append({x["lista"] for x in otras if x["vacio"] == suya["vacio"]})
            fuera.append(bucle)
    for x, otras in zip(res, miran):
        tambien = {y["lista"] for y, suyas in zip(res, miran) if y["lista"] in otras and x["lista"] in suyas}
        quiza = otras - {y["lista"] for y in res}
        x.update({k: sorted(q) for k, q in (("tambien", tambien), ("quiza", quiza)) if q})
    aparte = all(a["lista"] == b["lista"] or x[1] < y[0] for (a, x), (b, y) in zip(zip(res, fuera), zip(res[1:], fuera[1:])))
    for i, x in enumerate(res):                           # el while entero; y desde que acaba el de antes, que ahí empieza lo suyo: q.push(n - 1)
        x["lineas"] = list(fuera[i]) if aparte else x["lineas"]
        if i and x["lista"] != res[i - 1]["lista"]:
            x["lineas"][0] = res[i - 1]["lineas"][1] + 1
    return res if len({x["lista"] for x in res}) > 1 or any("quiza" in x for x in res) else []


def _vistos(p: _Programa) -> None:
    """En qué lista apunta el programa a qué vértices ha llegado (vis[v], dist[v] == -1, v in vistos) y, si la hay, de qué
    grupo es cada uno (comp[u] = k, color[v] = 3 - color[u]). Se llamen como se llamen."""
    grafos = {"vecinos", "matriz", "aristas", "estrella"}
    recursivas = {s.funcion for s in p.sucesos if s.que == "llama" and s.linea == s.funcion[0]}
    for clave, u in p.usos.items():
        verts = set(u.recorre) | {n for par in u.pares for n in par if "matriz" in u.hechos}
        if not verts or not u.hechos.keys() & grafos:
            continue
        v = "(?:" + "|".join(sorted(map(re.escape, verts))) + ")"
        dentro = sorted({s.acceso.funcion for s in p.sobre[clave] if s.que == "recorre"} or {a.funcion for a in p.accesos[clave]})      # las funciones que miran los vecinos
        mejor: Dict[Rango, Tuple[Tuple[int, bool, int], Dict[str, Any]]] = {}      # de cada una, ((seguridad, si lo apunta ella, lo pronto que sale), dónde lo mira)
        miradas: Dict[str, Tuple[str, str]] = {}
        for otra, w in p.usos.items():
            if otra == clave or w.hechos.keys() & {*grafos, "dos_indices", "fila_crece", "recorre_fila"}:
                continue
            corto = rf"(?<![\w.]){re.escape(otra.split('.')[-1])}"
            x = rf"{corto}\[{v}\]"
            cuenta = any(re.search(rf"(\+\+|--){x}|{x}(\+\+|--|[-+]=)", li) for li in p.lineas)      # el grado de cada vértice no es una marca
            if not cuenta and otra not in ("self", "this"):
                miradas[otra] = corto, x
            for s in p.sobre[otra] if not w.hechos.keys() & {"busca_raiz", "raiz_negativa", "salta"} else []:
                k = s.texto
                if s.que != "asigna" or s.op != "=" or len(s.acceso.indices) != 1:
                    continue
                otro_color = re.fullmatch(rf"(?:[13]?-|!|not ){corto}\[\w+\]|{corto}\[\w+\]\^1|1\^{corto}\[\w+\]", k)
                llega = [a.texto for a in p.asigna.get(k, []) if a.que == "llama"]
                # k es un parámetro que a los vecinos se les pasa tal cual (o cambiado de color), o un contador de grupos, que no es un reloj
                sigue = any(re.fullmatch(rf"{k}|[13]-{k}|!{k}|not {k}|{k}\^1", a.texto) for a in p.asigna.get(k, []) if a.que == "llama" and a.funcion[0] == a.linea) if NOMBRE.fullmatch(k) else False
                reloj = p.es_contador(k) and any(z.que == "asigna" and z.acceso and (k in (z.texto.strip("+"),) and (z.texto != k or z.acceso.clave != otra)) for z in p.sucesos)
                if otro_color or NOMBRE.fullmatch(k) and k not in verts and (sigue or p.es_contador(k) and not llega and not reloj):
                    u.datos.setdefault("grupo", otra)
        def entre(f: Rango, a: int, b: int) -> List[Tuple[Tuple[int, bool, int], Dict[str, Any]]]:
            """Las listas en las que se mira, entre esas líneas de f, si ya se ha llegado a un vértice. Delante, la que más lo parece."""
            hay = [(q, _pregunta_si_visto(p.lineas[max(0, a - 1):b], corto, x, v)) for q, (corto, x) in miradas.items()]
            return sorted([((h[0], _apunta_en(p, f, q), -h[1]), {"lista": q, "vacio": h[2]}) for q, h in hay if h], key=lambda x: x[0], reverse=True)

        base = clave.split("[].")[0] if "[]." in clave else None          # if (!red[v].vista): está en otro campo de lo mismo
        if base:
            de_v = [n for n, ss in p.asigna.items() if any(s.op == "=" and re.fullmatch(rf"[&*]?{re.escape(base)}\[{v}\]", s.texto) for s in ss)]      # x = red[v]
            otros = "".join(rf"|(?<![\w.]){x}\b" for x in de_v)
            suyo = rf"(?:(?<![\w.]){re.escape(base)}\[{v}\]{otros})\."
            for q in sorted({m.group(1) for li in p.lineas for m in re.finditer(rf"{suyo}(\w+)", li)} - {clave.split("[].")[1]}):
                miradas[f"{base}[].{q}"] = r"(?!)", rf"{suyo}{q}\b"
        for f in dentro:                                                  # if v in otro: un parámetro del que no se usa nada más
            for q in {m.group(1) for li in p.lineas[max(0, f[0] - 1):f[1]] for m in re.finditer(rf"(?<!for )(?<![\w.]){v} (?:not )?in ([A-Za-z_]\w*)(?![\w.\[(])", li)} - p.usos.keys():
                miradas[q] = rf"(?<![\w.]){q}", rf"(?<![\w.]){q}\[{v}\]"
        partes: Dict[Rango, List[Dict[str, Any]]] = {}
        for f in dentro:
            todas = [x for x in entre(f, *f) if x[1]["lista"] in p.usos or "[]." in x[1]["lista"]]
            if todas:
                mejor[f], partes[f] = todas[0], _cada_bucle(p, clave, v, f, entre)
        p.miran[clave] = {f: None if _apunta_en(p, f, x["lista"]) else x if _de_si_o_no(p, x["lista"]) else {} for f, (_, x) in mejor.items()}
        if mejor:
            u.datos["visto"] = max(mejor.values(), key=lambda x: x[0])[1]
            if len({x["lista"] for _, x in mejor.values()}) > 1 or any(partes.values()):          # un DFS que mira vis[v] y un BFS que mira dist[v]: cada uno, lo suyo
                u.datos["vistos"] = [y for f, (_, x) in mejor.items() for y in partes[f] or [{**x, "lineas": list(f)}]]
        elif not recursivas & set(dentro):                                # no lo apunta en ninguna, pero los va dejando en orden: orden.push_back(u), al sacar la u de la cola
            filas = {n for a in p.accesos[clave] if a.indices and any(f[0] <= a.funcion[0] <= f[1] for f in dentro) for n in nombres(a.indices[0])}
            for otra, w in p.usos.items():
                mete = [s for s in p.sobre[otra] if s.que == "metodo" and s.nombre in ("push_back", "emplace_back", "append") and not s.acceso.indices]
                de_ahi = rf"(?<![\w.]){re.escape(otra.split('.')[-1])}\b"
                if otra != clave and mete and all(s.texto in filas for s in mete) and not any(re.search(de_ahi, s.texto) for x in {s.texto for s in mete} for s in p.asigna.get(x, [])):
                    u.datos["visto"] = {"lista": otra, "vacio": "fuera"}
                    break


def _llaman(p: _Programa) -> None:
    """dfs(u) mira g[u] y llama a dfs(v): cada llamada es de un sitio de g. Con eso se ve en el propio dibujo cuáles están a medias y cuáles han
    acabado. El sitio se apunta con los parámetros de la función: ["u"]; en una tabla, ["f", "c"]; en un sudoku, ["k/9", "k%9"]."""
    params: Dict[Rango, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))      # de cada función que se llama a sí misma, con qué se llama
    for s in p.sucesos:
        if s.que == "llama" and s.linea == s.funcion[0]:
            params[s.funcion][s.nombre].add(s.texto)

    def con_params(e: str, f: Rango) -> Optional[str]:
        """La misma cuenta, si solo depende de los parámetros: u, k/9, o la f de int f = k / 9."""
        if NOMBRE.fullmatch(e) and e not in params[f]:
            ss = [s for s in p.cambios(e, f) if s.que == "asigna"]
            e = ss[0].texto if len(ss) == 1 and ss[0].op == "=" else ""
        usa = set(re.findall(r"(?<![\w.])[A-Za-z_]\w*", e))
        return e if usa and usa <= params[f].keys() else None

    def al_lado(e: str, f: Rango) -> Optional[str]:
        """De x-1 o x+dx[i], x: la función está en la casilla de donde se mira a los lados."""
        m = re.match(r"([A-Za-z_]\w*)[+-]", e)
        return m.group(1) if m and m.group(1) in params[f] else e if e in params[f] else None

    for clave, u in p.usos.items():
        res = []
        for f, suyos in sorted(params.items()):
            votos: Dict[Tuple[str, ...], int] = defaultdict(int)
            for a in p.accesos[clave]:
                es = tuple(a.indices[:2])
                if a.funcion != f or not es or len(set(es)) < len(es):
                    continue
                de, lado = tuple(con_params(e, f) for e in es), tuple(al_lado(e, f) for e in es) if len(es) > 1 else ()
                if lado and all(lado) and len(set(lado)) > 1:              # g[y-1][x] y g[y+1][x]: está en (y, x)
                    votos[lado] += 2
                elif all(de):                                              # g[u], dp[i][w], t[k/9][k%9]
                    votos[de] += 2
                else:                                                      # solo mira g[nf][nc], y luego llama a dfs(nf, nc)
                    suyo = [next((q for q, ts in suyos.items() if e in ts and nombres(e)), None) for e in es]
                    if all(suyo) and len(set(suyo)) == len(suyo):
                        votos[tuple(suyo)] += 1
            if votos:
                es = max(votos, key=lambda e: (len(e), votos[e], -sum(map(len, e))))
                fuera = p.miran.get(clave, {f: None}).get(f, {})
                res.append({"lineas": list(f), "en": list(es), **({"sola": True} if fuera is not None else {}), **({"fuera": fuera} if fuera else {})})
        if res:
            u.datos["llaman"] = res


_METE = {"append", "appendleft", "push", "push_back", "push_front", "emplace", "emplace_back", "emplace_front", "add", "insert", "put"}
_SACA = {"popleft", "pop", "get", "pop_front", "pop_back", "erase"}      # s.erase(s.begin()): un set también puede hacer de cola de prioridad
_JUNTA = re.compile(r"(?:(?:std::)?(?:make_pair|make_tuple|mp|mt|tuple|pair(?:<[\w:, ]*>)?|[a-z]{2,3}|[A-Z]\w*))?(?=[({\[])")


def _partes(t: str, donde: Tuple[int, ...] = ()) -> Dict[Tuple[int, ...], str]:
    """'(d,(r,c))' → {(0,): 'd', (1, 0): 'r', (1, 1): 'c'}. También {d,{r,c}}, make_pair(d,c) o lo que recibe un emplace: d,r,c."""
    m, prof, ini, trozos = _JUNTA.match(t), 0, 0, []
    dentro = t
    if m and t[-1:] in ")}]":
        for i in range(m.end(), len(t)):
            prof += (t[i] in "([{") - (t[i] in ")]}")
            if prof == 0:
                dentro = t[m.end() + 1:-1] if i == len(t) - 1 else t
                break
    prof = 0
    for i, ch in enumerate(dentro + ","):
        prof += (ch in "([{") - (ch in ")]}")
        if ch == "," and prof <= 0:
            trozos.append(dentro[ini:i])
            ini = i + 1
    if len(trozos) == 1:
        return {donde: dentro}
    return {k: x for n, trozo in enumerate(trozos) for k, x in _partes(trozo, (*donde, n)).items()}


def _mete_a_mano(p: _Programa, q: str) -> List[Suceso]:
    """q[fin++] = v, y ord.push_back(v) mientras se lee ord[i]: lo que entra en una cola que no es de la librería."""
    lee = any(a.indices and NOMBRE.search(a.indices[0]) for a in p.accesos[q]) or any(s.que == "recorre" and not s.acceso.indices and s.hasta for s in p.sobre[q])
    return [s for s in p.sobre[q] if s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 1 and re.search(r"\+\+", s.acceso.indices[0])
            or lee and s.que == "metodo" and not s.acceso.indices and s.nombre in ("push_back", "emplace_back", "append")]


def _salen(p: _Programa, q: str) -> Set[str]:
    """En qué nombres se deja lo que se saca de q: u = q.front(); t = q.top() y luego u = t.second; d, u = heappop(q). O, si se recorre mientras
    crece o está hecha a mano, for u in q; u = q[ini++]."""
    corto = rf"(?<![\w.]){re.escape(q.split('.')[-1])}"
    a_mano = "|" + corto + r"\[" if _mete_a_mano(p, q) else ""
    de = re.compile(rf"{corto}\.(?:front|top|back|popleft|pop|get|begin|rbegin)\(|{corto}\[-?[01]\]|heappop\({corto}\){a_mano}")
    uno = {n for n, ss in p.asigna.items() if any(de.search(s.texto) for s in ss)} | {n for s in p.sobre[q] if s.que == "recorre" and not s.acceso.indices for n in (s.nombres or [s.nombre])}
    return uno | {n for n, ss in p.asigna.items() for s in ss for m in [re.match(r"(\w+)(?:->|[.\[]|$)", s.texto)] if m and m.group(1) in uno}


def _esperan(p: _Programa) -> None:
    """Qué sitios guarda una cola, una pila o un conjunto, por lo que se mete: q.push({nf, nc}) guarda casillas de g si en esa función se mira
    g[nf][nc], y heappush(pq, (d, v)), vértices. Si de ahí se van sacando, están esperando; y si no, son los visitados."""
    mete: List[Tuple[str, bool, Dict[Tuple[int, ...], str], Suceso]] = []
    salen: Dict[str, Set[str]] = {}                       # en qué nombres se deja lo que se saca: u = q.front()
    for q, sobre in p.sobre.items():
        metodos, corto = [s for s in sobre if s.que == "metodo"], rf"(?<![\w.]){re.escape(q.split('.')[-1])}"
        # Se saca hasta vaciarla: while (!q.empty()), en la misma función. Una lista de la que se quita el último al volver atrás es un camino.
        vacia = re.compile(rf"\bwhile\b.*(?:{corto}\.(?:empty|size|qsize)\(|\b(?:len|size|empty)\({corto}\)|(?<=while |..and |...or ){corto}(?::| and| or|$))|\bfor\([^;]*;[^;]*{corto}\.(?:empty|size)\("
                           rf"|\bfor \w+ in range\(len\({corto}\)\)|\bfor\([^;]*{corto}\.size\(")      # o una tanda entera
        saca = any((s.nombre in _SACA or s.texto.startswith("heappop")) and any(map(vacia.search, p.lineas[max(0, s.acceso.funcion[0] - 1):s.acceso.funcion[1]])) for s in metodos)
        if not saca and next((s.nombre in ("remove", "discard", "erase") for s in metodos if s.nombre in ("add", "insert", "emplace", "remove", "discard", "erase")), False):
            continue                                                   # lo primero que se hace es quitar: son los que quedan libres, no los vistos
        mete += [(q, saca, _partes(s.texto.removeprefix("heappush,")), s) for s in metodos if not s.acceso.indices and (s.nombre in _METE or s.texto.startswith("heappush,"))]
        if saca:
            salen[q] = _salen(p, q)
        elif "vivo" in p.usos[q].datos:                    # una cola o una pila hechas a mano: q[fin++] = v, y u = q[ini++]
            mete = [x for x in mete if x[0] != q] + [(q, True, _partes(s.texto), s) for s in _mete_a_mano(p, q)]
            salen[q] = _salen(p, q)

    def casillas(clave: str, escritas: bool = False) -> Set[Tuple[str, str, Rango]]:
        van = p.accesos[clave] if not escritas else [s.acceso for s in p.sobre[clave] if s.que == "asigna" and not re.search(r"input\(|split\(|stdin", s.texto)]
        return {(*a.indices[:2], a.funcion) for a in van if len(a.indices) > 1 and all(map(NOMBRE.search, a.indices[:2]))}

    rejillas = {k: casillas(k) for k, u in p.usos.items() if "dos_indices" in u.hechos and not u.hechos.keys() & {"vecinos", "matriz", "bipartito", "salto_binario", "crea_nodo"}}
    for clave, suyas in rejillas.items():
        u, mejor, escritas = p.usos[clave], (0, 0), casillas(clave, True)      # donde se escribe al pasar no hace falta decir lo visitado: ya se ve
        for q, saca, partes, s in mete:
            sitio = next(((i, j) for i, a in partes.items() for j, b in partes.items() if i != j and (a, b, s.acceso.funcion) in suyas), None)
            if sitio and saca:
                u.datos.setdefault("esperan", {})[q] = [list(i) for i in sitio]
            elif sitio and s.nombre in ("add", "insert", "emplace") and (partes[sitio[0]], partes[sitio[1]], s.acceso.funcion) not in escritas:
                u.datos.setdefault("visto", {"lista": q, "vacio": "fuera", "donde": [list(i) for i in sitio]})
        for f, c, funcion in suyas - escritas:            # otra matriz del mismo tamaño, en la que se apunta a cuáles se ha llegado
            lineas = p.lineas[max(0, funcion[0] - 1):funcion[1]]
            for otra in rejillas if "visto" not in u.datos or mejor[0] else ():
                if otra == clave or (f, c, funcion) not in rejillas[otra]:
                    continue
                corto = rf"(?<![\w.]){re.escape(otra.split('.')[-1])}"
                hay = _pregunta_si_visto(lineas, corto, rf"{corto}\[{re.escape(f)}\]\[{re.escape(c)}\]", rf"[({{]{re.escape(f)},{re.escape(c)}[)}}]")
                pone = [s.texto for s in p.sobre[otra] if s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 2 and s.acceso.funcion == funcion]
                vacias = {0: ("0", "false", "False"), -1: ("-1",)}.get(hay[2], ()) if hay else ()
                if hay and any(x not in vacias for x in pone) and (not mejor[0] or (hay[0], -hay[1]) > mejor):      # si lo que se pone es el 0, es que se borra
                    mejor, u.datos["visto"] = (hay[0], -hay[1]), {"lista": otra, "vacio": hay[2]}
    for clave, u in p.usos.items():
        if u.hechos.keys() & {"vecinos", "aristas", "estrella"}:
            llegan = {n for s in p.sobre[clave] if s.que == "recorre" for n in (s.nombres or [s.nombre])} & set(u.recorre)
            for q, saca, partes, s in mete:
                van = [k for k, x in partes.items() if x in u.recorre]
                if saca and van and salen[q] & set(u.recorre):
                    u.datos.setdefault("esperan", {}).setdefault(q, [list(next((k for k in van if partes[k] in llegan), van[-1]))])


def _padres(p: _Programa) -> None:
    """u = X[u], con X leída de la entrada y sin ningún grafo en el programa: X es el propio árbol, como una lista de jefes.
    También si lo de cada uno se le pasa al de arriba, tam[X[i]] += tam[i], o se saca de él, hondo[i] = hondo[X[i]] + 1."""
    todo = "\n".join(p.lineas)
    for k in p.usos:
        x = rf"(?<![\w.]){re.escape(k.split('.')[-1])}"
        m = re.search(rf"(?<![\w.])(\w+)\[{x}\[(\w+)\]\](?:[-+|^&*]|<<)?=(?!=)[^;\n]*(?<![\w.])\1\[\2\]", todo) or re.search(rf"(?<![\w.])(\w+)\[(\w+)\]=(?!=)[^;\n]*(?<![\w.])\1\[{x}\[\2\]\]", todo)
        if m and m.group(1) != k.split(".")[-1]:                            # l[i] = l[l[i]] es ir dando saltos
            p.apunta(k, "al_padre", m.group()[:40])
    saltan = [k for k, u in p.usos.items() if u.hechos.keys() & {"salta", "al_padre"}]
    if len(saltan) != 1 or any(u.hechos.keys() & {"vecinos", "matriz", "bipartito", "aristas"} for u in p.usos.values()):
        return
    def leido(t: str) -> bool:
        de_entrada = r"input\(|stdin|split\("
        return bool(re.search(de_entrada, t) or NOMBRE.fullmatch(t) and all(s.op != "=" or re.search(de_entrada, s.texto) for s in p.asigna.get(t, [])) and
                    not any(re.search(rf"\bfor [^:;]*\b{t}\b[^:;]* in ", li) and not re.search(de_entrada, li) for li in p.lineas))

    if all(leido(s.texto) for s in p.sobre[saltan[0]] if s.que == "asigna" and s.op == "="):
        p.apunta(saltan[0], "leida", p.usos[saltan[0]].hechos.get("salta") or p.usos[saltan[0]].hechos["al_padre"])


def _avanza(linea: str, n: str) -> Optional[Tuple[int, bool, int]]:
    """¿Mueve esta línea a `n` una casilla? (hacia dónde, si da la vuelta al llegar al final, en qué letra de la línea)."""
    n = re.escape(n)
    m = re.search(rf"(?<![\w.])(?:{n}(?:\+\+|\+=1(?!\d)|=\(?{n}\+1\)?(%)?)|\+\+{n}(?![\w.]))", linea)
    if m:
        return 1, bool(m.group(1)), m.start()
    m = re.search(rf"(?<![\w.])(?:{n}(?:--|-=1(?!\d)|={n}-1(?![\d*]))|--{n}(?![\w.]))", linea)
    return (-1, False, m.start()) if m else None


def _a_mano(p: _Programa) -> None:
    """Una pila o una cola dentro de un array: lo que hay de verdad es solo lo que queda entre sus índices."""
    lineas = [li.replace("self.", "") for li in p.lineas]
    todo = "\n".join(lineas)
    sin_for = re.sub(r"for\([^;{]*;[^;{]*;[^){]*\)", lambda m: "for()" + "\n" * m.group().count("\n"), todo)      # la i de un for que va hacia atrás no saca nada
    mueve = lambda n, f, signo: [c for li in (lineas if signo > 0 else sin_for.split("\n"))[f[0] - 1:f[1]] for c in [_avanza(li, n)] if c and c[0] == signo]      # noqa: E731
    for clave, sobre in p.sobre.items():
        corto = clave.split(".")[-1]
        for s in sobre:
            m = re.fullmatch(r"(\+\+)?([\w.]+?)(\+\+)?", s.acceso.indices[0]) if s.que == "asigna" and s.op == "=" and len(s.acceso.indices) == 1 else None
            if not m or m.group(2).isdigit():
                continue
            fin, vuelta, junto = m.group(2), False, bool(m.group(1)) != bool(m.group(3))
            incluido = bool(m.group(1))                                    # X[++fin] = x, o X[fin++] = x
            if not junto:                                                  # fin += 1  y  X[fin] = x, en dos líneas
                if s.dentro or m.group(1):
                    continue
                aqui = lineas[s.linea - 1].find(f"{corto}[{fin}]=")
                pasos = [(k, c) for k in (s.linea - 1, s.linea, s.linea + 1) if s.acceso.funcion[0] <= k <= min(s.acceso.funcion[1], len(lineas)) for c in [_avanza(lineas[k - 1], fin)] if c and c[0] == 1]
                if not pasos or any(li.lstrip().startswith("for") and re.search(rf"(?<!\w){re.escape(fin)}(?!\w)", li) for li in lineas):
                    continue
                k, c = pasos[0]
                vuelta, incluido = c[1], k < s.linea or k == s.linea and c[2] < aqui
            f = re.escape(fin)
            leidos = {q.strip("+"): a for a in p.accesos[clave] for q in a.indices[:1] if re.fullmatch(r"\+*[A-Za-z_][\w.]*\+*", q) and q.strip("+") != fin and (not junto or _pisan([a.bucle], [s.acceso.bucle]))}      # se saca mientras se mete
            ini = next((q for q in sorted(leidos) for r in [re.escape(q)] for c in [mueve(q, leidos[q].funcion if not junto else (1, len(lineas)), 1)]
                        if c and any(x[1] for x in c) == vuelta and re.search(rf"(?<![\w.]){r}(<=?|!=|==){f}(?!\w)|(?<![\w.]){f}(>=?|!=|==){r}(?!\w)" if not vuelta else "", todo)), None)
            saca = junto and re.search(rf"(?<!\w)(--{f}|{f}--|{f}-=1)(?!\w)", sin_for) or any(a.funcion != (0, 10**9) and mueve(fin, a.funcion, -1) for a in p.accesos[clave] if a.indices and fin in a.indices[0])
            if vuelta and ini is None or not ini and not saca:
                continue
            p.apunta(clave, "cola_a_mano" if ini else "pila_a_mano", f"[{s.acceso.indices[0]}] = {s.texto}")
            vivo = {"desde": ini, "hasta": fin, "incluido": incluido}
            nace = {x.texto for x in p.asigna.get(fin, []) if x.op == "="}
            if not ini and incluido and (nace == {"0"} or not nace and "." not in clave):      # st[++top] con top = 0: la casilla 0 no se usa
                vivo["desde"] = "1"
            if vuelta:                                                     # una cola circular; si lleva la cuenta de cuántos hay, no hay duda entre llena y vacía
                mete, quita = s.acceso.funcion, leidos[ini].funcion
                cuenta = next((n for n in dict.fromkeys(NOMBRE.findall("\n".join(lineas[mete[0] - 1:mete[1]]))) if n not in (ini, fin) and mueve(n, mete, 1) and mueve(n, quita, -1)), None)
                vivo.update(vuelta=True, **({"cuantos": cuenta} if cuenta else {}))
            p.usos[clave].datos.setdefault("vivo", vivo)
        # Una lista que crece mientras se recorre: también es una cola. for u in X: … X.append(v)
        crece = [(s.acceso.de, s.linea) for s in sobre if s.que == "metodo" and not s.acceso.indices and s.nombre in ("push_back", "emplace_back", "append") and s.linea]
        for s in sobre if crece and "vivo" not in p.usos[clave].datos else ():
            if s.que == "recorre" and not s.acceso.indices and s.hasta and s.orden == ("0", 1) and any(de == s.acceso.de and s.linea < k <= s.hasta for de, k in crece):
                p.apunta(clave, "cola_a_mano", f"for {s.nombre} : {corto}")
                p.usos[clave].datos["vivo"] = {"bucle": s.linea}
                break
        for a in p.accesos[clave] if crece and "vivo" not in p.usos[clave].datos else ():      # while i < len(X): u = X[i]; i += 1; … X.append(v)
            m = re.fullmatch(r"([A-Za-z_]\w*)(\+\+)?", a.indices[0]) if len(a.indices) == 1 else None
            if not m or not any(de == a.de and a.bucle[0] <= k <= a.bucle[1] for de, k in crece) or a.bucle == a.funcion:      # con a.d[i] y r.d.push_back(x), son dos
                continue
            i, dentro, x = re.escape(m.group(1)), lineas[a.bucle[0] - 1:a.bucle[1]], re.escape(corto)
            if any(re.search(rf"(?<![\w.]){i}(?:<|!=)(?:\(int\)|int\()?(?:(?:len|sz|size)\({x}\)|{x}\.size\(\))", li) for li in dentro) and (m.group(2) or mueve(m.group(1), a.bucle, 1)):
                enseguida = m.group(2) or any((c := _avanza(li, m.group(1))) and c[0] == 1 for li in sin_for.split("\n")[a.bucle[0] - 1:a.bucle[1]])      # si avanza la cabecera del for, la i es la del que se está mirando
                p.apunta(clave, "cola_a_mano", f"[{a.indices[0]}]")
                p.usos[clave].datos["vivo"] = {"desde": m.group(1) if enseguida else m.group(1) + "+1", "hasta": None}
                break


_DESHACE = re.compile(r"-=|\^=|--|\.(?:erase|remove|discard|pop)\(|,-1\)|-1$")


def _ventanas(p: _Programa) -> None:
    """El tramo de X que se está mirando, si avanza: entra X[i] y sale X[i-k], o entra X[r] y sale X[l++], o se mide con r-l+1."""
    copia = {s.linea for s in p.sucesos if s.que == "asigna" and s.acceso and any(d.clave == s.acceso.clave for d in s.dentro)}      # dp[i] = dp[i-w]: no sale nada
    for clave, xs in p.accesos.items():
        corto, uno = re.escape(clave.split(".")[-1]), [a for a in xs if len(a.indices) == 1 and 0 < a.bucle[0] and a.linea]
        van = {(a.indices[0], a.bucle) for a in uno if NOMBRE.fullmatch(a.indices[0])}
        for a in uno:                                                     # de ancho fijo
            m, li = re.fullmatch(r"([A-Za-z_]\w*)([-+])([A-Za-z_]\w*)", a.indices[0]), p.lineas[a.linea - 1]
            if not m or (m.group(1), a.bucle) not in van or a.linea in copia:
                continue
            i, signo, k = m.groups()
            sale = re.escape(f"{corto}[{a.indices[0] if signo == '-' else i}]".replace("\\", ""))
            if signo == "-" and (_DESHACE.search(li) or re.search(rf"(?<![-+*/%&|^<>=!])=\*?{sale};?$", li)) or signo == "+" and re.search(rf"\+=.*-{sale}", li):
                p.usos[clave].datos.setdefault("ventana", {"desde": f"{i}-{k}+1" if signo == "-" else f"{i}+1", "hasta": i if signo == "-" else f"{i}+{k}", "lineas": list(a.bucle)})
        for r, (f, g) in van:                                             # de ancho variable
            cuerpo = p.lineas[f - 1:g]
            if not any((c := _avanza(li, r)) and c[0] == 1 or re.search(rf"for {r}(?:,\w+)? in (?:range|enumerate)", li) for li in cuerpo):
                continue
            mide = {m.group(1) for li in cuerpo for m in re.finditer(rf"(?<![\w.]){r}-([A-Za-z_]\w*)\+1(?![\w.])", li)}
            saca = {m.group(1) for li in cuerpo if _DESHACE.search(re.sub(r"for\([^)]*\)", "", li)) for m in re.finditer(rf"(?<!\w){corto}\[([A-Za-z_]\w*)(?:\+\+)?\]", li)}
            for n in sorted((mide | saca) - {r}):
                sube = [c[0] for li in cuerpo for c in [_avanza(li, n)] if c]
                salta = any(re.search(rf"(?<![\w.]){n}=(?:max\(|[^=;]*\+1)", li) for li in cuerpo)      # l = max(l, visto[x] + 1)
                nace = any(re.search(rf"for\([^;]*(?<!\w){n}=|for {n} in |[\w>] {n}(?:=|\()", li) for li in cuerpo)      # cada vuelta tiene la suya
                if (1 in sube or salta and n in mide) and -1 not in sube and not nace:
                    p.usos[clave].datos.setdefault("ventana", {"desde": n, "hasta": r, "lineas": [f, g]})


_N = r"([A-Za-z_]\w*)"
_MEDIO = [re.compile(x) for x in (rf"\(*{_N}\+{_N}(?:\+1)?\)*(?://?2|>>1)\)?", rf"\(?{_N}\+\(*{_N}-\1(?:\+1)?\)*(?://?2|>>1)\)*", rf"(?:std::)?midpoint\({_N},{_N}\)")]


def _medio(t: str) -> Optional[Tuple[str, str]]:
    """'lo+(hi-lo)/2' → ('lo', 'hi')"""
    m = next((m for patron in _MEDIO for m in [patron.fullmatch(t)] if m), None)
    return (m[1], m[2]) if m and m[1] != m[2] else None


def _trozos(p: _Programa) -> None:
    """En qué trozo de X se está trabajando: lo que queda por mirar en una búsqueda binaria, o lo que le toca a cada llamada si se parte en dos."""
    pone: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    def apunta(clave: str, desde: str, hasta: str, nombres_: Tuple[str, str], lineas: Rango) -> None:
        if not any(q["lineas"][0] <= lineas[1] and lineas[0] <= q["lineas"][1] for q in pone[clave]):
            pone[clave].append({"desde": desde, "hasta": hasta, "nombres": list(nombres_), "lineas": list(lineas)})
    for clave, accesos in p.accesos.items():
        for a in accesos:
            m = a.indices[0] if len(a.indices) == 1 else ""
            for s in p.cambios(m, a.funcion) if NOMBRE.fullmatch(m) else ():
                q = _medio(s.texto) if s.op == "=" and s.que == "asigna" else None
                if not q:
                    continue
                (lo, hi), F = q, a.funcion
                de = {n: [c for c in p.cambios(n, F) if c.op == "="] for n in q}
                sube, baja = ({c.texto for c in de[n] if m in nombres(c.texto)} for n in q)
                if not sube or not baja or sube & {f"{m}-1"} or baja & {f"{m}+1"}:
                    continue
                abre = m in sube and m in baja                            # while (hi - lo > 1): ninguno de los dos está dentro
                nace = [c.texto for c in de[hi] if m not in nombres(c.texto)]
                cierra = f"{m}-1" in baja or not abre and any(t.endswith("-1") for t in nace)
                suya = [k for k in range(max(1, F[0]), min(len(p.lineas), F[1]) + 1) if {lo, hi} & nombres(p.lineas[k - 1])]
                apunta(clave, f"{lo}+1" if abre else lo, hi if cierra else f"{hi}-1", q, (suya[0], suya[-1]) if suya else F)
    # f(l, r) que llama a f(l, m) y a f(m + 1, r), y lo que hagan por el camino otras a las que les da la l y la r, como mezcla(l, m, r)
    llama = [s for s in p.sucesos if s.que == "llama" and s.nombre]
    tramos: Dict[int, Tuple[str, str, bool]] = {}
    viene: Dict[int, Rango] = {}                          # de quién le llega el trozo a una de esas otras
    for f in {s.linea for s in llama if s.linea == s.funcion[0]}:
        van: Dict[str, List[str]] = defaultdict(list)
        for s in llama:
            if s.linea == f == s.funcion[0]:
                van[s.nombre].append(s.texto)
        for lo in van:
            for hi in van:
                pares = list(zip(van[lo], van[hi]))
                izq, der = [y for x, y in pares if x == lo and y != hi], [x for x, y in pares if y == hi and x != lo]
                corta = lambda t: bool(nombres(t) - van.keys()) or {lo, hi} <= nombres(t)      # noqa: E731 — por una m, no por otro parámetro, como en las torres de Hanoi
                if lo != hi and izq and der and all(map(corta, (*izq, *der))) and f not in tramos and not any(x == hi or y == lo for x, y in pares):
                    tramos[f] = (lo, hi, not set(izq) & set(der))
    for s in llama:                                                       # parte(a, l, r), desde f: con otros nombres, el mismo trozo
        t = tramos.get(s.funcion[0])
        if t and s.linea != s.funcion[0] and s.linea not in tramos and s.texto == t[0]:
            otro = next((q for q in llama if q.linea == s.linea and q.desde == s.desde and q.texto == t[1]), None)
            if otro:
                tramos[s.linea], viene[s.linea] = (s.nombre, otro.nombre, t[2]), s.funcion
    for clave, accesos in p.accesos.items() if tramos else ():
        for a in accesos:
            t = tramos.get(a.funcion[0])
            i = _SUBE.sub("", a.indices[0]) if len(a.indices) == 1 else ""
            sale = lambda x: bool(nombres(x) & {t[0], t[1]}) and not re.search(rf"-(?:{t[0]}|{t[1]})(?!\w)", x)      # noqa: E731 — de la l a la r. aux[i-l] va desde 0
            if t and i and (sale(i) or NOMBRE.fullmatch(i) and any(sale(c.texto) for c in p.cambios(i, a.funcion) if c.que == "asigna")):
                apunta(clave, t[0], t[1] if t[2] else f"{t[1]}-1", t[:2], a.funcion)
                de = viene.get(a.funcion[0])
                if de:
                    lo, hi, cierra = tramos[de[0]]
                    apunta(clave, lo, hi if cierra else f"{hi}-1", (lo, hi), de)
    for clave, qs in pone.items():
        if not p.usos[clave].hechos.keys() & {"hijos0", "hijos1", "busca_raiz", "lowbit0", "lowbit1"}:
            p.usos[clave].datos["trozos"] = qs


_CON_DECIMALES = ((re.compile(r"(?://?2(?:\.0*)?|\*0?\.50*)[lLfF]?(?=\)*$)"), "/2"), (re.compile(r"(?<![\w.)\]])0?\.50*[lLfF]?\*(\([^()]*\))"), r"\1/2"))      # (lo+hi)*0.5, 0.5*(lo+hi)
_TERCIO = re.compile(rf"\(*{_N}\+\(*{_N}-\1\)*//?3(?:\.0*)?\)*")


def _busquedas(p: _Programa) -> List[Dict[str, Any]]:
    """Las búsquedas binarias (o ternarias) en las que no se mira en ninguna lista, sino que se pregunta si vale la respuesta: entre qué dos se busca, con
    cuál o con cuáles se prueba, en qué líneas y dónde se guarda la mejor. {"lo": "lo", "hi": "hi", "mid": ["m"], "lineas": [3, 9]}"""
    res: List[Dict[str, Any]] = []

    def da(n: str, F: Rango) -> List[Suceso]:             # lo que recibe n en esa función, o al llamarse ella a sí misma
        return [s for s in p.asigna.get(n, []) if s.que == "asigna" and s.funcion == F or s.que == "llama" and s.linea == F[0] == s.funcion[0]]

    def sin_llamadas(i: str) -> str:                      # X[sube(v, m)] no es mirar en la lista en m
        otro = re.sub(r"[\w.]+\([^()]*\)", "0", i)
        return i if otro == i else sin_llamadas(otro)

    def apunta(x: Acceso) -> bool:                        # mejor[i+m] = max(mejor[i+m], 2*m+1): guarda lo que encuentra
        return bool(re.search(re.escape("".join(f"[{i}]" for i in x.indices)) + r"[-+|^&*/]?=(?!=)", re.sub(r"\s", "", p.lineas[x.linea - 1])))

    def busca(lo: str, hi: str, mid: List[str], F: Rango, hacen: List[Suceso], sueltos: Set[str], salto: str = "") -> None:
        a, b = min(s.desde or s.linea for s in hacen), max(s.desde or s.linea for s in hacen)
        fin = min(len(p.lineas), F[1])
        if any(x.linea and a <= x.linea <= b and not apunta(x) and any(sueltos & nombres(sin_llamadas(i)) for i in x.indices) for w in p.accesos.values() for x in w):
            return                                        # se busca en una lista: ya se ve en ella
        if any(x.que == "asigna" and x.op == "=" and x.funcion == F and a <= x.linea <= b and ((_doble(x.texto) or ("",))[0] == n or re.match(rf"{n}\.\w|\w+\[{n}\]\S", x.texto)) for n, xs in p.asigna.items() for x in xs):
            return                                        # p = 2 * p, o t = t->izq: se baja por un árbol, y se ve en él
        van = [k for k in range(max(1, F[0]), fin + 1) if sueltos & nombres(p.lineas[k - 1])]
        lineas = [min([a, *van]), max([b, *van])]
        if any(q["lineas"][0] <= lineas[1] and lineas[0] <= q["lineas"][1] and q["lo"] == lo for q in res):
            return
        guarda = next((n for n, ss in p.asigna.items() for s in ss if s.que == "asigna" and s.op == "=" and s.funcion == F and a <= s.linea <= b and s.texto in mid and n not in sueltos), None)
        res.append({"lo": lo, "hi": hi, "mid": mid, "lineas": lineas, **({"guarda": guarda} if guarda else {}), **({"salto": salto} if salto else {})})

    for m, ss in p.asigna.items():
        for s in ss:
            if s.que != "asigna":
                continue
            F, t = s.funcion, s.texto
            for patron, cambio in _CON_DECIMALES:
                t = patron.sub(cambio, t)
            q = _medio(t) if s.op == "=" else None
            tercio = _TERCIO.fullmatch(s.texto) if s.op == "=" else None
            if q:
                lo, hi = q
                sube, baja = ([x for x in da(n, F) if x.op == "=" and m in nombres(x.texto)] for n in q)
                if any(x.texto == f"{m}-1" for x in sube) or any(x.texto == f"{m}+1" for x in baja):      # (hi + lo) / 2
                    lo, hi, sube, baja = hi, lo, baja, sube
                if not sube or not baja or any(x.texto == f"{m}-1" for x in sube) or any(x.texto == f"{m}+1" for x in baja):
                    continue
                llamadas = {x.nombre: x.texto for x in p.sucesos if x.que == "llama" and x.linea == F[0] == x.funcion[0]}
                if any(n not in (lo, hi) and v != n for n, v in llamadas.items()):       # suma(2*v, l, m): se baja por un árbol, y se ve en él
                    continue
                if llamadas:                              # ordena(a, l, m); ordena(a, m, r): va por los dos lados, no por uno
                    quien = re.search(r"([A-Za-z_]\w*)\(", p.lineas[F[0] - 1])
                    cuerpo = "\n".join(p.lineas[F[0]:F[1]]) or p.lineas[F[0] - 1]
                    entre = re.split(rf"(?<!\w){re.escape(quien[1])}\(", cuerpo) if quien else []
                    if len(entre) < 3 or not all(re.search(r"\belse\b|:|\breturn\b|\bif\b", x) for x in entre[1:-1]):
                        continue
                busca(lo, hi, [m], F, [s, *sube, *baja], {lo, hi, m})
            elif tercio and tercio[1] != tercio[2]:
                lo, hi = tercio[1], tercio[2]
                otro = next((n for n, xs in p.asigna.items() for x in xs if n != m and x.que == "asigna" and x.op == "=" and x.funcion == F and "/3" in x.texto and nombres(x.texto) <= {lo, hi, m}), None)
                sube, baja = [x for x in da(lo, F) if m in nombres(x.texto)], [x for x in da(hi, F) if otro and otro in nombres(x.texto)]
                if sube and baja:
                    busca(lo, hi, [m, otro], F, [s, *sube, *baja], {lo, hi, m, otro})
            elif s.op in ("+=", "|=") and (salto := re.fullmatch(r"\(?1(?:ll|LL|L|ll?u|ULL)?<<([A-Za-z_]\w*)\)?|([A-Za-z_]\w*)", s.texto)):
                # for (b = n; b; b /= 2) while (vale(x + b)) x += b;   o con las potencias de dos
                b, i = salto[2], salto[1]
                parte = [x for x in p.asigna.get(b or i, []) if x.que == "asigna" and x.funcion == F]
                if b and not any(x.op in ("/=", "//=") and x.texto == "2" or x.op == ">>=" and x.texto == "1" or x.op == "=" and _mitad(b, x.op, x.texto) for x in parte):
                    continue
                paso = b or f"(1<<{i})"
                prueba = re.compile(rf"(?<![\w.]){re.escape(m)}[+|]\(?{re.escape(b) if b else rf'1(?:ll|LL|L|ll?u|ULL)?<<{i}'}\)?(?!\w)")
                antes = p.lineas[max(0, s.linea - 3):s.linea]
                if not b and not any(re.search(rf"--{i}\b|\b{i}--|range\([^)]*-1\)", li) for li in antes) or not any(re.search(r"\b(?:if|while)\b|\?", li) and prueba.search(li) for li in antes):
                    continue
                busca(m, f"{m}+2*{paso}", [f"{m}+{paso}"], F, [s, *(x for x in parte if x.op != "=" or x.linea >= s.linea - 3)], {m, b or i}, b or i)
                if res and res[-1]["lo"] == m and any(re.search(r"\bwhile\b", li) and prueba.search(li) for li in antes):
                    res[-1]["repite"] = True              # con el mismo salto se prueba más de una vez
    return res


def _cubetas(p: _Programa) -> None:
    """X[x % M].push_back(x), o con la cuenta hecha antes o en una función."""
    resto = {n for n, ss in p.asigna.items() for s in ss if s.op == "=" and "%" in s.texto}
    for clave, sobre in p.sobre.items():
        for s in sobre:
            i = s.acceso.indices[0] if len(s.acceso.indices) == 1 else ""
            if s.que in ("metodo", "recorre") and i and ("%" in i or re.fullmatch(r"(\w+[.:]*)?\w+\(.*\)", i) or i in resto):
                p.apunta(clave, "cubetas", f"[{i}]")


_PARTE = r"(?:[\w.]+|\([\w.+-]+\))"
_EN_FILAS = (re.compile(rf"(?P<f>{_PARTE})\*(?P<a>{_PARTE})\+(?P<c>[\w.+-]+|\([\w.+-]+\))"), re.compile(rf"(?P<c>{_PARTE})\+(?P<f>{_PARTE})\*(?P<a>{_PARTE})"))


_DOS = re.compile(r"(?:(?:make_)?pair(?:<[\w,]+>)?|p[il]{2}|ii|P|\w+(?=\{))?[({](.+)[)}]")      # minmax(a, b) no: eso es una arista


def pareja(t: str) -> Optional[Tuple[str, str]]:
    """'(i-1,f(a,b))' o 'make_pair(i-1,j)' → ('i-1', …), las dos partes de una clave. None si no son dos."""
    m = _DOS.fullmatch(t)
    prof, donde = 0, []
    for k, ch in enumerate(m[1]) if m else ():
        prof += (ch in "([{") - (ch in ")]}")
        if ch == "," and not prof:
            donde.append(k)
    return (m[1][:donde[0]], m[1][donde[0] + 1:]) if m and len(donde) == 1 else None


def _mallas(p: _Programa) -> None:
    """X[i*m + j]: `columnas` es la m, y `partes` dice de cada índice qué fila y qué columna son: {"i*m+j-1": ("i", "j-1")}.
    Y X[(i, j)], en un mapa, si la i y la j van de una en una: (u, v), con dos vértices, no es una casilla."""
    def anda(x: str, a: Acceso) -> bool:
        return bool(re.search(r"\w[+-]\w", x)) or any(s.op in ("++", "--", "+=", "-=") or re.search(r"\w[+-]\w", s.texto) for s in p.cambios(x, a.funcion)) or \
            any(re.search(rf"\bfor\b[\w ,()]*\b{x}\b[\w ,()]* in ?(?:range\(|\(\(|\[\(.*\w[+-]\w)", c) for c in p.lineas if NOMBRE.fullmatch(x))

    def ancho(x: str) -> bool:                            # lo que mide una fila: un número o una variable que no va cambiando en el bucle
        return x.isdigit() or re.fullmatch(r"[\w.]+", x) is not None and not any(s.que == "asigna" and (s.op != "=" or x in nombres(s.texto)) for s in p.asigna.get(x, []))
    for clave, accesos in p.accesos.items():
        claves = [(q, a) for a in accesos if len(a.indices) == 1 for q in [pareja(a.indices[0])] if q]
        if any(anda(x, a) for q, a in claves for x in q):
            p.apunta(clave, "malla", f"[({','.join(claves[0][0])})]")
            continue
        partes: Dict[str, Dict[str, Tuple[str, str]]] = defaultdict(dict)
        for a in (a for a in accesos if a.indices) if all(len(a.indices) < 2 for a in accesos) else ():
            t = _sin_parentesis(a.indices[0])
            m = next((m for patron in _EN_FILAS for m in [patron.fullmatch(t)] if m), None)
            for f, w in ((m["f"], m["a"]), (m["a"], m["f"])) if m else ():
                f, c = _sin_parentesis(f), _sin_parentesis(m["c"])
                if ancho(w) and nombres(f) and nombres(c) and w not in (*nombres(f), *nombres(c)) and not (w.isdigit() and int(w) < 3):
                    partes[w][a.indices[0]] = (f, c)
                    break
        if len(partes) == 1:                                              # siempre el mismo ancho
            (w, van), = partes.items()
            if any(all(re.fullmatch(r"[A-Za-z_]\w*([+-]\d)?", x) for x in q) for q in van.values()):
                p.apunta(clave, "malla", f"[{next(iter(van))}]")
                p.usos[clave].datos.update(columnas=w, partes=van)


def _desplazan(p: _Programa) -> None:
    """dx[d], o los (dx, dy) de «for (auto [dx, dy] : dirs)»: se le suman a una coordenada, y con lo que sale se va a otra casilla."""
    codigo, sitios = "\n".join(p.lineas), {n for w in p.accesos.values() for a in w for i in a.indices for n in nombres(i)}

    def mueve(x: str) -> bool:                            # nx = x + X[d], y luego m[nx][…]; o directamente m[x + X[d]][…]
        otro = r"[\w.]+(?:\[\d\])?"
        return any(m[1] != m[2] and m[1] in sitios for m in re.finditer(rf"(?<![\w.])(\w+)=(?:({otro})\+{x}|{x}\+({otro}))(?![\w.(*\[])", codigo)) or \
            re.search(rf"\[(?:{otro}\+{x}|{x}\+{otro})\]|[({{]{otro}\+(?:{x},{otro}\+[^,(){{}}]+|[^,(){{}}]+,{otro}\+{x})[)}}]", codigo) is not None      # q.push({x + dx[d], y + dy[d]})
    for clave, sobre in p.sobre.items():
        x = re.escape(clave.split(".")[-1])
        van = [s for s in sobre if s.que == "recorre" and not s.acceso.indices]
        if any(s.que in ("asigna", "metodo", "campo", "compara") for s in sobre):
            continue
        if van and all(any(mueve(rf"(?<![\w.]){re.escape(n)}(?:\[\d\]|\.\w+)?") for n in s.nombres) for s in van) or not van and mueve(rf"(?<![\w.]){x}\[[^\[\]]*\](?:\[[^\[\]]*\]|\.\w+)?"):
            p.apunta(clave, "desplaza", f"x + {clave.split('.')[-1]}[…]")
    van_con = {(a.indices[0], a.funcion) for clave, u in p.usos.items() if "desplaza" in u.hechos for a in p.accesos[clave] if a.indices}
    for clave, accesos in p.accesos.items() if van_con else ():           # camino += LETRA[d]: cómo se llama cada dirección
        if all(s.que in ("accede", "compara") for s in p.sobre[clave]) and all(len(a.indices) == 1 and (a.indices[0], a.funcion) in van_con for a in accesos):
            p.apunta(clave, "desplaza", f"{clave.split('.')[-1]}[{accesos[0].indices[0]}]")


# (b.x - a.x) * (c.y - a.y): producto vectorial o distancia
_COORDENADAS = re.compile(r"(?:\.x|\.first|\[0\])\*\(?[\w.\[\]()+%>-]*?(?:\.y|\.second|\[1\])-|\bx1\*y2-|\b(\w+)\*\1\+(\w+)\*\2\b|\bhypot\(|"
                           r"[-*]?\(?[\w.\[\]>-]*\.(?:x|first|real\(\))-[\w.\[\]>-]*\.(?:x|first|real\(\))\)?\*|\.(?:x|first)\*\(?[\w.\[\]]*\.(?:y|second)-[\w.\[\]]*\.(?:x|first)\*|\[0\]-[\w.\[\]]*\[0\]\)\*\([\w.\[\]]*\[1\]-|\bconj\(|"
                           r"(?<![\w.])(?:this->)?([xX])\*\w+\.([yY])-(?:this->)?\4\*\w+\.\3(?!\w)|"
                           r"\([\w.\[\]]+-[\w.\[\]]+\)\*\*2\+\([\w.\[\]]+-[\w.\[\]]+\)\*\*2|"                                        # (x - a)**2 + (y - b)**2
                           r"abs\([\w.\[\]]*(?:\.x|\.first|\[0\])-[\w.\[\]]*(?:\.x|\.first|\[0\])\)\+(?:std::)?abs\([\w.\[\]]*(?:\.y|\.second|\[1\])-")


_CRUZ_CAMPOS = re.compile(r"\([\w.\[\]]+\.(\w+)-[\w.\[\]]+\.\1\)\*\([\w.\[\]]+\.(?!\1\b)(\w+)-[\w.\[\]]+\.\2\)-\([\w.\[\]]+\.\2-[\w.\[\]]+\.\2\)\*\([\w.\[\]]+\.\1-[\w.\[\]]+\.\1\)")


def _producto_vectorial(p: _Programa) -> Optional[str]:
    """a*d - c*b, con (a, b) = p[i] y (c, d) = p[j]: son puntos, se llamen como se llamen las coordenadas. Con structs, (b.u - a.u) * (c.v - a.v) - (b.v - a.v) * (c.u - a.u)."""
    codigo = "\n".join(p.lineas)
    m = _CRUZ_CAMPOS.search(codigo)
    if m:
        return m.group()
    for a, b in sorted({tuple(s.nombres) for s in p.sucesos if len(s.nombres) == 2 and all(map(NOMBRE.fullmatch, s.nombres)) and
                        (s.que == "recorre" or s.que == "asigna" and any(not i.isdigit() for q in s.dentro for i in q.indices))}):      # a, b = m[0]; c, d = m[1]: eso es un determinante
        for m in re.finditer(rf"(?<![\w.*])(?:{a}\*(\w+)|(\w+)\*{a})-(?:{b}\*(\w+)|(\w+)\*{b})(?![\w.*(\[])", codigo):
            d, c = m.group(1) or m.group(2), m.group(3) or m.group(4)
            if re.search(rf"(?<!\w){c},{d}(?!\w)", codigo):               # c, d también son dos de una vez
                return m.group()
    return None


def _en_un_campo(p: _Programa) -> None:
    """struct Ciudad { vector<int> ady; bool vista; } red[N]: el grafo está en un campo de una lista. Se apunta también como si fuera una lista de
    listas, «red[].ady», con red[u].ady por fila u. Lo mismo si antes se le pone nombre: x = red[u]; for v in x.ady."""
    for clave in [k for k in p.sobre if "." in k]:
        campo, donde = clave.rsplit(".", 1)[-1], defaultdict(list)          # en cada línea, por orden, de qué fila es cada vez que sale
        for n, li in enumerate(p.lineas, 1):
            for m in re.finditer(rf"(?<![\w.])([A-Za-z_]\w*)({_INDICE})?\.{re.escape(campo)}\b", li):
                es = (m.group(1), m.group(2)[1:-1]) if m.group(2) else None
                for s in reversed(p.asigna.get(m.group(1), [])) if not es else ():
                    q = re.fullmatch(rf"[&*]?([A-Za-z_]\w*)({_INDICE})", s.texto) if s.op == "=" and s.linea <= n else None
                    if q:
                        es = q.group(1), q.group(2)[1:-1]
                        break
                donde[n].append(es)

        cuantas: Dict[Tuple[int, str], int] = defaultdict(int)

        def como(a: Acceso, linea: int, que: str) -> Optional[Acceso]:
            hay = donde.get(linea)
            if not hay:
                return None
            es = hay[min(cuantas[linea, que], len(hay) - 1)]
            cuantas[linea, que] += 1
            return replace(a, clave=f"{es[0]}[].{campo}", indices=[es[1], *a.indices]) if es and es[0] in p.usos else None

        for s in list(p.sobre[clave]):
            a = como(s.acceso, s.linea or s.acceso.linea, s.que)
            if a:
                p.usos.setdefault(a.clave, Uso())
                p.sobre[a.clave].append(replace(s, acceso=a))
                p.accesos[a.clave].append(a)
        for s in p.sucesos:
            s.dentro += [b for a in s.dentro if a.clave == clave for b in [como(a, s.linea or a.linea, "dentro")] if b]


def _pisan(a: Iterable[Rango], b: Iterable[Rango]) -> bool:
    return any(x[0] <= y[1] and y[0] <= x[1] for x in a for y in b)


def reunir(sucesos: List[Suceso], codigo: str = "") -> Dict[str, Uso]:
    """Sucesos (y el código, por si hay algo que solo se ve leyéndolo entero) → qué se sabe de cada estructura."""
    sin_fallar(_desenvuelve, sucesos, codigo)
    p = _Programa(sucesos, codigo)
    for detector in (_en_un_campo, _indices, _seguidos, _letras, _dsu, _arbol_en_lista, _dos_dimensiones, _trie_de_structs, _otros, _en_orden, _por_un_lado, _por_filas, _ordena_a_mano, _grafos, _aristas, _flujos, _intervalos, _rectas, _matrices, _de_principio_a_fin, _cubetas, _mallas, _desplazan, _repartidas, _a_mano, _vistos, _llaman, _esperan, _padres, _ventanas, _trozos):
        sin_fallar(detector, p)
    m = _COORDENADAS.search(_junto(codigo))
    cruz = m.group() if m else sin_fallar(_producto_vectorial, p)
    for u in p.usos.values() if cruz else ():
        u.hechos.setdefault("geometria", cruz[:40])
    # Lo que no es de ninguna estructura, sino del programa
    datos = {"ramas": {str(s.desde): s.nombres for s in sucesos if s.que == "rama"}, "giros": sin_fallar(giros, codigo, si_falla={}), "busquedas": sin_fallar(_busquedas, p, si_falla=[])}
    if any(datos.values()):
        p.usos[""] = Uso(datos={k: v for k, v in datos.items() if v})
    return p.usos
