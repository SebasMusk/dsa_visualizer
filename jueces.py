"""jueces.py — en muchos problemas valen varias respuestas: cualquier camino, cualquier orden que cumpla lo que se pide.

Aquí se mira si la de un programa es una de ellas, como hace el juez, y si no, se dice qué le pasa. Cada función se llama como
el problema (cses-1667 → cses_1667) y recibe tres Datos: la entrada `e`, lo que ha escrito el programa `o` y lo que escribe
una solución que está bien `b`, que es quien dice si se puede y cuánto mide la mejor.

    @juez
    def cses_1070(e, o, b):
        n = e.entero()
        if hay(o, b, "NO SOLUTION"):
            p = o.enteros(n)
            permutacion(p, n)
            for x, y in zip(p, p[1:]):
                exige(abs(x - y) > 1, f"{x} y {y} van seguidos")

Lo que sobre al final se mira solo. Lo usan «Comprobar», los casos del editor y contribuir.py.
"""
from __future__ import annotations

import re
from collections import Counter, deque
from itertools import accumulate, combinations
from math import gcd, log2
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

PRIMO = 10 ** 9 + 7
MUEVE = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
Pareja = Tuple[int, int]
JUECES: Dict[str, Callable[..., None]] = {}                  # {problema: la función que lo juzga}


def juez(f: Callable[..., None]) -> Callable[..., None]:
    JUECES[f.__name__.replace("_", "-")] = f
    return f


class Mal(Exception):
    """Qué le pasa a la respuesta, dicho para quien la ha escrito."""


class Datos:
    """Un texto, que se va leyendo dato a dato."""

    def __init__(self, texto: str) -> None:
        self.texto, self.trozos, self.i = texto, texto.split(), 0

    def quedan(self, n: int) -> range:
        """Que quede eso por leer. Se mira antes: si alguien escribe que son un billón, no hay que ponerse a contarlos."""
        exige(self.i + n <= len(self.trozos), "faltan datos: se acaba antes de tiempo")
        return range(n)

    def palabra(self) -> str:
        self.quedan(1)
        self.i += 1
        return self.trozos[self.i - 1]

    def entero(self) -> int:
        x = self.palabra()
        exige(re.fullmatch(r"[-+]?\d+", x), f"donde pone «{x[:20]}» tiene que ir un número")
        return int(x)

    def enteros(self, n: int) -> List[int]:
        return [self.entero() for _ in self.quedan(n)]

    def grupos(self, n: int, de: int = 2) -> List[Tuple[int, ...]]:
        """n grupos de `de` números: las aristas de un grafo, con su peso si son de tres."""
        self.quedan(n * max(de, 1))
        return [tuple(self.enteros(de)) for _ in range(n)]

    def palabras(self, n: int) -> List[str]:
        return [self.palabra() for _ in self.quedan(n)]

    def resto(self) -> List[int]:
        return self.enteros(len(self.trozos) - self.i)


# ── Lo que se repite de un problema a otro ────────────────────────────────────
def exige(si: Any, que: str) -> None:
    if not si:
        raise Mal(que)


def hay(o: Datos, b: Datos, no: str = "IMPOSSIBLE") -> bool:
    """¿Hay solución? Los dos tienen que decir lo mismo. `no`: lo que se escribe cuando no la hay."""
    suya, buena = o.trozos == no.split(), b.trozos == no.split()
    exige(buena or not suya, "sí que hay solución")
    exige(suya or not buena, f"no hay solución: hay que escribir {no}")
    if buena:
        o.i = len(o.trozos)
    return not buena


def dice_si(o: Datos, b: Datos) -> bool:
    """Los que empiezan por YES o NO."""
    suya, buena = o.palabra(), b.palabra()
    exige(suya in ("YES", "NO"), "tiene que empezar por YES o por NO")
    exige(suya == buena, "sí que se puede" if buena == "YES" else "no se puede: es NO")
    return suya == "YES"


def cuantos(o: Datos, b: Datos, que: str) -> int:
    k, buena = o.entero(), b.entero()
    exige(k == buena, f"{que}: {buena}, no {k}")
    return k


def permutacion(p: Sequence[int], n: int) -> None:
    veces = Counter(p)
    for x in range(1, n + 1):
        exige(veces[x], f"falta el {x}")
        exige(veces[x] == 1, f"el {x} sale {veces[x]} veces")
    exige(len(p) == n, f"tiene que haber {n} números, del 1 al {n}")


def ida_y_vuelta(aristas: Iterable[Sequence[int]]) -> Set[Pareja]:
    return {p for a, b, *_ in aristas for p in ((a, b), (b, a))}


def camino(c: Sequence[int], pasos: Any, desde: Optional[int] = None, hasta: Optional[int] = None) -> None:
    """Que de cada uno se pueda ir al siguiente. `pasos`: las parejas (a, b) en las que de a se va a b."""
    exige(c, "el camino está vacío")
    exige(desde is None or c[0] == desde, f"tiene que empezar en {desde}, no en {c[0]}")
    exige(hasta is None or c[-1] == hasta, f"tiene que acabar en {hasta}, no en {c[-1]}")
    for a, b in zip(c, c[1:]):
        exige((a, b) in pasos, f"no se puede ir de {a} a {b}")


def alcanza(pasos: Iterable[Pareja], desde: int) -> Dict[int, int]:
    """A cuántos pasos está cada uno de los que se alcanzan."""
    vecinos: Dict[int, List[int]] = {}
    for a, b in pasos:
        vecinos.setdefault(a, []).append(b)
    d, cola = {desde: 0}, deque([desde])
    while cola:
        u = cola.popleft()
        for v in vecinos.get(u, ()):
            if v not in d:
                d[v] = d[u] + 1
                cola.append(v)
    return d


def todos_llegan(pasos: Iterable[Pareja], n: int) -> None:
    """Que de cualquiera se pueda ir a cualquiera."""
    pasos = list(pasos)
    for sentido, dice in ((pasos, "de 1 no se llega a {}"), ([(b, a) for a, b in pasos], "de {} no se llega a 1")):
        llega = alcanza(sentido, 1)
        falta = next((x for x in range(1, n + 1) if x not in llega), 0)
        exige(not falta, dice.format(falta))


def mismas(aristas: Sequence[Pareja], suyas: Sequence[Pareja]) -> None:
    """Que sean las mismas aristas, en el orden y en el sentido que sea."""
    de, a = Counter(frozenset(x) for x in aristas), Counter(frozenset(x) for x in suyas)
    for quien, dice in ((de - a, "falta la {}"), (a - de, "sobra la {}")):
        exige(not quien, dice.format("-".join(map(str, sorted(next(iter(quien), ()))))))


def pasea(g: Sequence[str], desde: Pareja, letras: str) -> List[Pareja]:
    """Las casillas por las que pasa un camino escrito con U, D, L y R."""
    (f, c), res = desde, [desde]
    for i, x in enumerate(letras, 1):
        exige(x in MUEVE, f"«{x}» no es un movimiento: son U, D, L y R")
        f, c = f + MUEVE[x][0], c + MUEVE[x][1]
        exige(0 <= f < len(g) and 0 <= c < len(g[0]), f"en el movimiento {i} se sale del mapa")
        exige(g[f][c] != "#", f"en el movimiento {i} choca con un muro")
        res.append((f, c))
    return res


def busca(g: Sequence[str], letra: str) -> List[Pareja]:
    return [(f, c) for f, fila in enumerate(g) for c, x in enumerate(fila) if x == letra]


def a_cuanto(g: Sequence[str], desde: Sequence[Pareja]) -> Dict[Pareja, int]:
    """Lo que se tarda en llegar a cada casilla libre desde la más cercana de esas."""
    d, cola = {c: 0 for c in desde}, deque(desde)
    while cola:
        f, c = cola.popleft()
        for x, y in MUEVE.values():
            v = f + x, c + y
            if 0 <= v[0] < len(g) and 0 <= v[1] < len(g[0]) and g[v[0]][v[1]] != "#" and v not in d:
                d[v] = d[f, c] + 1
                cola.append(v)
    return d


def es_subsecuencia(s: Sequence[int], a: Sequence[int]) -> bool:
    it = iter(a)
    return all(x in it for x in s)


# ── Primeros pasos, ordenar, voraces ──────────────────────────────────────────
@juez
def cses_1070(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    if hay(o, b, "NO SOLUTION"):
        p = o.enteros(n)
        permutacion(p, n)
        for x, y in zip(p, p[1:]):
            exige(abs(x - y) > 1, f"{x} y {y} van seguidos")


@juez
def cses_1755(e: Datos, o: Datos, b: Datos) -> None:
    if hay(o, b, "NO SOLUTION"):
        s, r = e.palabra(), o.palabra()
        exige(sorted(r) == sorted(s), "no tiene las mismas letras")
        exige(r == r[::-1], "no se lee igual al revés")


@juez
def cses_1092(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    if dice_si(o, b):
        uno, otro = (o.enteros(o.entero()) for _ in range(2))
        permutacion(uno + otro, n)
        exige(sum(uno) == sum(otro), f"un grupo suma {sum(uno)} y el otro {sum(otro)}")


@juez
def cses_2205(e: Datos, o: Datos, b: Datos) -> None:
    n = min(e.entero(), 30)
    p = o.palabras(2 ** n)
    exige(all(re.fullmatch(f"[01]{{{n}}}", x) for x in p), f"cada uno tiene que tener {n} bits")
    exige(len(set(p)) == len(p), "hay alguno repetido")
    for x, y in zip(p, p[1:]):
        exige(sum(a != c for a, c in zip(x, y)) == 1, f"de {x} a {y} cambia más de un bit")


def _suman(e: Datos, o: Datos, b: Datos, k: int) -> None:
    """k posiciones distintas con números que suman x."""
    n, x = e.enteros(2)
    a = e.enteros(n)
    if hay(o, b):
        p = o.enteros(k)
        exige(all(1 <= i <= n for i in p), f"las posiciones van de 1 a {n}")
        exige(len(set(p)) == k, "se repite una posición")
        exige(sum(a[i - 1] for i in p) == x, f"suman {sum(a[i - 1] for i in p)}, no {x}")


@juez
def cses_1640(e: Datos, o: Datos, b: Datos) -> None:
    _suman(e, o, b, 2)


@juez
def cses_1641(e: Datos, o: Datos, b: Datos) -> None:
    _suman(e, o, b, 3)


@juez
def cses_1642(e: Datos, o: Datos, b: Datos) -> None:
    _suman(e, o, b, 4)


@juez
def lc_two_sum(e: Datos, o: Datos, b: Datos) -> None:
    *a, x = map(int, re.findall(r"-?\d+", e.texto))
    p, o.i = [int(i) for i in re.findall(r"-?\d+", o.texto)], len(o.trozos)
    exige(len(p) == 2 and p[0] != p[1] and all(0 <= i < len(a) for i in p), f"son dos posiciones distintas, de 0 a {len(a) - 1}")
    exige(a[p[0]] + a[p[1]] == x, f"{a[p[0]]} + {a[p[1]]} no es {x}")


@juez
def cses_1164(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    estan, k = e.grupos(n), cuantos(o, b, "habitaciones que hacen falta")
    h = o.enteros(n)
    exige(all(1 <= x <= k for x in h), f"las habitaciones van de 1 a {k}")
    for i, j in combinations(range(n), 2):
        juntos = max(estan[i][0], estan[j][0]) <= min(estan[i][1], estan[j][1])
        exige(h[i] != h[j] or not juntos, f"los clientes {i + 1} y {j + 1} coinciden en la habitación {h[i]}")


@juez
def busqueda_ternaria(e: Datos, o: Datos, b: Datos) -> None:
    casas, (x, lejos), mejor = e.enteros(e.entero()), o.enteros(2), b.enteros(2)[1]
    exige(max(abs(x - c) for c in casas) == lejos, f"desde {x}, la casa más lejana está a {max(abs(x - c) for c in casas)}")
    exige(lejos == mejor, f"se puede dejar a todas a {mejor} o menos")


@juez
def cses_1697(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    quiere = e.enteros(n)
    if hay(o, b):
        partidas = o.grupos(cuantos(o, b, "partidas"))
        juega = Counter(x for p in partidas for x in p)
        exige(all(x != y for x, y in partidas), "alguien juega contra sí mismo")
        exige(len({frozenset(p) for p in partidas}) == len(partidas), "hay una partida repetida")
        for i, k in enumerate(quiere, 1):
            exige(juega[i] == k, f"el {i} juega {juega[i]} partidas, y quiere {k}")


@juez
def cses_3361(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    p, q = e.enteros(n), e.enteros(n)

    def media(d: Datos) -> float:
        i, j = d.enteros(2)
        exige(1 <= i <= n and 1 <= j <= n, f"de cada lista se cogen entre 1 y {n} números")
        return (sum(p[:i]) + sum(q[:j])) / (i + j)

    suya, mejor = media(o), media(b)
    exige(suya >= mejor * (1 - 1e-6), f"la media es {suya:.6g}, y puede ser {mejor:.6g}")


@juez
def cses_2414(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    pide, a = Counter(e.enteros(n * (n - 1) // 2)), o.enteros(n)
    exige(min(a) > 0, "tienen que ser positivos")
    falta = pide - Counter(x + y for x, y in combinations(a, 2))
    exige(not falta, f"falta una pareja que sume {min(falta, default=0)}")


@juez
def cses_2432(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    filas, columnas = e.enteros(n), e.enteros(n)
    if hay(o, b, "-1"):
        g = o.palabras(n)
        exige(all(re.fullmatch("[X.]+", f) and len(f) == n for f in g), f"cada fila tiene que tener {n} casillas, X o .")
        for i in range(n):
            exige(g[i].count("X") == filas[i], f"en la fila {i + 1} hay {g[i].count('X')}, y tiene que haber {filas[i]}")
        for j in range(n):
            hay_ = sum(f[j] == "X" for f in g)
            exige(hay_ == columnas[j], f"en la columna {j + 1} hay {hay_}, y tiene que haber {columnas[j]}")


# ── Construir algo que cumpla unas condiciones ────────────────────────────────
@juez
def cses_2214(e: Datos, o: Datos, b: Datos) -> None:
    n, k = e.enteros(2)
    p = o.enteros(n)
    permutacion(p, n)
    hay_ = sum(x > y for x, y in combinations(p, 2))
    exige(hay_ == k, f"tiene {hay_} inversiones, no {k}")


@juez
def cses_2215(e: Datos, o: Datos, b: Datos) -> None:
    def largo(p: Sequence[int]) -> int:
        mejor = [1] * len(p)
        for j in range(len(p)):
            mejor[j] += max((mejor[i] for i in range(j) if p[i] < p[j]), default=0)
        return max(mejor)
    for n, k in e.grupos(e.entero()):
        suya, buena = (x.i < len(x.trozos) and x.trozos[x.i] == "IMPOSSIBLE" for x in (o, b))
        exige(suya == buena, f"con {n} y {k} " + ("no se puede" if buena else "sí se puede"))
        if buena:
            o.palabra(), b.palabra()
            continue
        p, _ = o.enteros(n), b.enteros(n)
        permutacion(p, n)
        m = max(largo(p), largo([-x for x in p]))
        exige(m == k, f"con {n} y {k}, la más larga mide {m}")


@juez
def cses_3422(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    p, q = e.enteros(n), e.enteros(n)
    if hay(o, b):
        r = o.enteros(n)
        permutacion(r, n)
        for i, (x, y, z) in enumerate(zip(p, q, r), 1):
            exige(z not in (x, y), f"en la posición {i} repite el {z}")


@juez
def cses_3423(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    p, q = o.enteros(n), o.enteros(n)
    permutacion(p, n)
    permutacion(q, n)
    for x, y in zip(p, q):
        exige(all((x + y) % d for d in range(2, int((x + y) ** .5) + 1)), f"{x} + {y} = {x + y}, que no es primo")


@juez
def cses_3424(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    if hay(o, b):
        g = [o.enteros(n) for _ in range(n)]
        veces = Counter(x for f in g for x in f)
        exige(all(veces[x] == n for x in range(1, n + 1)), f"cada número de 1 a {n} tiene que salir {n} veces")
        sumas = Counter([sum(f) for f in g] + [sum(c) for c in zip(*g)])
        exige(max(sumas.values()) == 1, f"hay más de una fila o columna que suma {max(sumas, key=sumas.get)}")


@juez
def cses_3399(e: Datos, o: Datos, b: Datos) -> None:
    for n, x, y in e.grupos(e.entero(), 3):
        if dice_si(o, b):
            p, q = o.enteros(n), o.enteros(n)
            b.enteros(2 * n)
            permutacion(p, n)
            permutacion(q, n)
            gana, pierde = sum(i > j for i, j in zip(p, q)), sum(i < j for i, j in zip(p, q))
            exige((gana, pierde) == (x, y), f"quedan {gana} a {pierde}, no {x} a {y}")


@juez
def cses_3311(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    g, r = e.palabras(n), o.palabras(n)
    exige(all(re.fullmatch(f"[ABCD]{{{m}}}", f) for f in r), f"cada fila son {m} letras, de la A a la D")
    for f in range(n):
        for c in range(m):
            aqui = f"en la fila {f + 1}, columna {c + 1}"
            exige(r[f][c] != g[f][c], f"{aqui}, no ha cambiado de color")
            exige((not f or r[f - 1][c] != r[f][c]) and (not c or r[f][c - 1] != r[f][c]), f"{aqui}, tiene el color de una vecina")


@juez
def cses_2423(e: Datos, o: Datos, b: Datos) -> None:
    for n, m in e.grupos(e.entero()):
        if not dice_si(o, b):
            continue
        g, _ = o.palabras(n), b.palabras(n)
        exige(all(len(f) == m for f in g), f"las filas tienen que medir {m}")
        vistas: Set[Pareja] = set()
        for desde in ((f, c) for f in range(n) for c in range(m)):
            if desde in vistas:
                continue
            pieza = [desde]
            for f, c in pieza:                               # las casillas vecinas con la misma letra
                pieza += [v for x, y in MUEVE.values() for v in [(f + x, c + y)] if 0 <= v[0] < n and 0 <= v[1] < m and g[v[0]][v[1]] == g[f][c] and v not in pieza]
            vistas.update(pieza)
            exige(len(pieza) == 3 and len({f for f, _ in pieza}) == len({c for _, c in pieza}) == 2, f"en la fila {desde[0] + 1}, columna {desde[1] + 1}, no hay una pieza en L")


@juez
def cses_2418(e: Datos, o: Datos, b: Datos) -> None:
    for n, m, f, c, hf, hc in e.grupos(e.entero(), 6):
        if dice_si(o, b):
            letras = o.palabra() if n * m > 1 else ""
            b.palabras(n * m > 1)
            exige(len(letras) == n * m - 1, f"son {len(letras)} movimientos, y hay que dar {n * m - 1}")
            por = pasea(["." * m] * n, (f - 1, c - 1), letras)
            exige(len(set(por)) == len(por), "pasa dos veces por la misma casilla")
            exige(por[-1] == (hf - 1, hc - 1), f"tiene que acabar en la fila {hf}, columna {hc}")


@juez
def cses_1689(e: Datos, o: Datos, b: Datos) -> None:
    c, f = e.enteros(2)
    n = len(b.texto.split("\n")[0].split())
    v = o.enteros(n * n)
    permutacion(v, n * n)
    donde = {x: divmod(i, n) for i, x in enumerate(v)}
    exige(donde[1] == (f - 1, c - 1), f"tiene que empezar en la fila {f}, columna {c}")
    for k in range(1, n * n):
        exige(sorted(abs(x - y) for x, y in zip(donde[k], donde[k + 1])) == [1, 2], f"de {k} a {k + 1} no hay un salto de caballo")


@juez
def sudoku_de_4_4(e: Datos, o: Datos, b: Datos) -> None:
    dado, r = e.enteros(16), o.enteros(16)
    exige(all(x in (0, y) for x, y in zip(dado, r)), "ha cambiado un número de los que ya estaban")
    for k in range(4):
        for que, suyas in (("la fila", r[4 * k:4 * k + 4]), ("la columna", r[k::4]), ("el cuadro", [r[4 * (k // 2 * 2 + i) + k % 2 * 2 + j] for i in (0, 1) for j in (0, 1)])):
            exige(sorted(suyas) == [1, 2, 3, 4], f"{que} {k + 1} no tiene el 1, el 2, el 3 y el 4")


# ── Grafos ────────────────────────────────────────────────────────────────────
@juez
def cses_1193(e: Datos, o: Datos, b: Datos) -> None:
    n, _ = e.enteros(2)
    g = e.palabras(n)
    if dice_si(o, b):
        k = cuantos(o, b, "pasos del camino más corto")
        letras = o.palabra()
        exige(len(letras) == k, f"dice {k} pasos y escribe {len(letras)}")
        exige(pasea(g, busca(g, "A")[0], letras)[-1] == busca(g, "B")[0], "no acaba en B")


@juez
def cses_1194(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    g = e.palabras(n)
    if dice_si(o, b):
        k = o.entero()
        letras = o.palabra() if k else ""
        exige(len(letras) == k, f"dice {k} pasos y escribe {len(letras)}")
        por, llegan = pasea(g, busca(g, "A")[0], letras), a_cuanto(g, busca(g, "M"))
        for t, x in enumerate(por):
            exige(t < llegan.get(x, t + 1), f"en el paso {t} le alcanza un monstruo")
        exige(por[-1][0] in (0, n - 1) or por[-1][1] in (0, m - 1), "no acaba en el borde")


@juez
def cses_1666(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = e.grupos(m)
    todos_llegan(ida_y_vuelta(E + o.grupos(cuantos(o, b, "carreteras que hacen falta"))), n)


@juez
def cses_1667(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = ida_y_vuelta(e.grupos(m))
    if hay(o, b):
        camino(o.enteros(cuantos(o, b, "ordenadores en el camino más corto")), E, 1, n)


@juez
def cses_1668(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = e.grupos(m)
    if hay(o, b):
        c = o.enteros(n)
        exige(set(c) <= {1, 2}, "los equipos son el 1 y el 2")
        for x, y in E:
            exige(c[x - 1] != c[y - 1], f"{x} y {y} son amigos y están en el mismo equipo")


def _vuelta(c: Sequence[int], pasos: Any) -> None:
    """Un ciclo que no repite ningún nodo, salvo el primero, que es también el último."""
    camino(c, pasos)
    exige(c[0] == c[-1], "tiene que acabar donde empieza")
    exige(len(set(c)) == len(c) - 1, "pasa dos veces por el mismo sitio")


@juez
def cses_1669(e: Datos, o: Datos, b: Datos) -> None:
    _, m = e.enteros(2)
    E = ida_y_vuelta(e.grupos(m))
    if hay(o, b):
        c = o.enteros(o.entero())
        _vuelta(c, E)
        exige(len(c) >= 4, "tiene que pasar por tres ciudades distintas, como poco")


@juez
def cses_1678(e: Datos, o: Datos, b: Datos) -> None:
    _, m = e.enteros(2)
    E = set(e.grupos(m))
    if hay(o, b):
        c = o.enteros(o.entero())
        exige(len(c) >= 3, "tiene que pasar por dos ciudades distintas, como poco")
        _vuelta(c, E)


@juez
def cses_1197(e: Datos, o: Datos, b: Datos) -> None:
    _, m = e.enteros(2)
    peso: Dict[Pareja, int] = {}
    for x, y, w in e.grupos(m, 3):
        peso[x, y] = min(w, peso.get((x, y), w))
    if dice_si(o, b):
        c = o.resto()
        camino(c, peso)
        exige(len(c) > 1 and c[0] == c[-1], "tiene que acabar donde empieza")
        exige(sum(peso[p] for p in zip(c, c[1:])) < 0, f"esa vuelta suma {sum(peso[p] for p in zip(c, c[1:]))}, que no es negativo")


@juez
def cses_1679(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = e.grupos(m)
    if hay(o, b):
        p = o.enteros(n)
        permutacion(p, n)
        for x, y in E:
            exige(p.index(x) < p.index(y), f"el {x} tiene que ir antes que el {y}")


@juez
def cses_1680(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = set(e.grupos(m))
    if hay(o, b):
        camino(o.enteros(cuantos(o, b, "ciudades en la ruta más larga")), E, 1, n)


@juez
def cses_1682(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = e.grupos(m)
    if not dice_si(o, b):
        x, y = o.enteros(2)
        exige(1 <= x <= n and 1 <= y <= n, f"las ciudades van de 1 a {n}")
        exige(y not in alcanza(E, x), f"de {x} sí se llega a {y}")


@juez
def cses_1683(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    k = cuantos(o, b, "reinos")
    suyo, bueno = o.enteros(n), b.enteros(n)
    exige(set(suyo) == set(range(1, k + 1)), f"los reinos se numeran de 1 a {k}")
    for i, j in combinations(range(n), 2):
        exige((suyo[i] == suyo[j]) == (bueno[i] == bueno[j]), f"los planetas {i + 1} y {j + 1} " + ("son del mismo reino" if bueno[i] == bueno[j] else "no son del mismo reino"))


@juez
def cses_1684(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    piden = [[(e.palabra(), e.entero()) for _ in range(2)] for _ in range(n)]
    if hay(o, b):
        lleva = o.palabras(m)
        exige(set(lleva) <= {"+", "-"}, "cada ingrediente lleva + o -")
        for i, p in enumerate(piden, 1):
            exige(any(lleva[x - 1] == s for s, x in p), f"al {i} no se le cumple ninguno de los dos deseos")


@juez
def cses_1691(e: Datos, o: Datos, b: Datos) -> None:
    _, m = e.enteros(2)
    E = e.grupos(m)
    if hay(o, b):
        c = o.enteros(m + 1)
        camino(c, ida_y_vuelta(E), 1, 1)
        mismas(E, list(zip(c, c[1:])))


@juez
def cses_1693(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = e.grupos(m)
    if hay(o, b):
        c = o.enteros(m + 1)
        camino(c, set(E), 1, n)
        exige(Counter(zip(c, c[1:])) == Counter(E), "hay algún teletransporte que no usa una sola vez")


@juez
def cses_1692(e: Datos, o: Datos, b: Datos) -> None:
    n = min(e.entero(), 30)
    s = o.palabra()
    exige(len(s) == 2 ** n + n - 1, f"la más corta mide {2 ** n + n - 1}, y esta {len(s)}")
    exige(len({s[i:i + n] for i in range(2 ** n)}) == 2 ** n, "hay alguna clave que no contiene")


@juez
def cses_1695(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = e.grupos(m)
    fuera = {frozenset(x) for x in o.grupos(cuantos(o, b, "calles que hay que cortar"))}
    exige(fuera <= {frozenset(x) for x in E}, "corta una calle que no existe")
    exige(n not in alcanza(ida_y_vuelta(x for x in E if frozenset(x) not in fuera), 1), f"todavía se puede ir de 1 a {n}")


@juez
def cses_1696(e: Datos, o: Datos, b: Datos) -> None:
    _, _, k = e.enteros(3)
    E, p = set(e.grupos(k)), o.grupos(cuantos(o, b, "parejas que se pueden hacer"))
    for x, y in p:
        exige((x, y) in E, f"{x} y {y} no quieren bailar juntos")
    exige(len({x for x, _ in p}) == len({y for _, y in p}) == len(p), "alguien está en dos parejas")


@juez
def cses_1709(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    g, quita = e.palabras(n), set(o.grupos(cuantos(o, b, "movimientos")))
    exige(all(t in (1, 2) and 1 <= x <= n for t, x in quita), "cada movimiento es un 1 y una fila, o un 2 y una columna")
    for f, c in busca(g, "o"):
        exige((1, f + 1) in quita or (2, c + 1) in quita, f"queda la moneda de la fila {f + 1}, columna {c + 1}")


@juez
def cses_3213(e: Datos, o: Datos, b: Datos) -> None:
    cabe, tiene, x, movida = {"A": e.entero(), "B": e.entero()}, {"A": 0, "B": 0}, e.entero(), 0
    if hay(o, b, "-1"):
        (n, total), mejor = o.enteros(2), b.enteros(2)[1]
        o.quedan(2 * n)
        for i in range(n):
            que, cual = o.palabras(2)
            exige(que in ("FILL", "EMPTY", "MOVE") and cual in cabe, f"«{que} {cual}» no es un movimiento")
            if que == "FILL":
                agua, tiene[cual] = cabe[cual] - tiene[cual], cabe[cual]
            elif que == "EMPTY":
                agua, tiene[cual] = tiene[cual], 0
            else:
                otra = "B" if cual == "A" else "A"
                exige(o.palabra() == otra, "se pasa de una jarra a la otra: MOVE A B o MOVE B A")
                agua = min(tiene[cual], cabe[otra] - tiene[otra])
                tiene[cual], tiene[otra] = tiene[cual] - agua, tiene[otra] + agua
            exige(agua, f"el movimiento {i + 1} no mueve nada")
            movida += agua
        exige(tiene["A"] == x, f"en A quedan {tiene['A']}, no {x}")
        exige(movida == total, f"en total se mueven {movida}, no {total}")
        exige(total == mejor, f"se puede moviendo solo {mejor}")


@juez
def cses_3294(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    pide = e.grupos(m, 3)
    if dice_si(o, b):
        pre = [0, *accumulate(o.enteros(n))]
        for i, j, s in pide:
            exige(pre[j] - pre[i - 1] == s, f"de {i} a {j} suman {pre[j] - pre[i - 1]}, no {s}")


def _rutas(e: Datos, o: Datos, k: int, n: int, E: Sequence[Pareja]) -> int:
    """k caminos de 1 a n, cada uno con su largo delante, que no repiten ninguna arista. Devuelve cuántas usan."""
    usa: Set[Pareja] = set()
    for _ in range(k):
        c = o.enteros(o.entero())
        camino(c, set(E), 1, n)
        for p in zip(c, c[1:]):
            exige(p not in usa, f"se usa dos veces el de {p[0]} a {p[1]}")
            usa.add(p)
    return len(usa)


@juez
def cses_1711(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    _rutas(e, o, cuantos(o, b, "rutas que caben"), n, e.grupos(m))


@juez
def cses_2130(e: Datos, o: Datos, b: Datos) -> None:
    n, m, k = e.enteros(3)
    if hay(o, b, "-1"):
        total = cuantos(o, b, "lo menos que se puede gastar")
        usa = _rutas(e, o, k, n, e.grupos(m))
        exige(usa == total, f"esas rutas gastan {usa}")


@juez
def cses_1685(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    todos_llegan(e.grupos(m) + o.grupos(cuantos(o, b, "vuelos que faltan")), n)


@juez
def cses_1756(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E, F = e.grupos(m), o.grupos(m)
    mismas(E, F)
    for x, y in F:
        exige(x not in alcanza(F, y), f"hay una vuelta que pasa por {x} y {y}")


@juez
def cses_2177(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = e.grupos(m)
    if hay(o, b):
        F = o.grupos(m)
        mismas(E, F)
        todos_llegan(F, n)


@juez
def cses_2179(e: Datos, o: Datos, b: Datos) -> None:
    _, m = e.enteros(2)
    E = e.grupos(m)
    if hay(o, b):
        F = o.grupos(m)
        mismas(E, F)
        for x, k in Counter(x for x, _ in F).items():
            exige(k % 2 == 0, f"de {x} salen {k}")


def _nodos(e: Datos, o: Datos, b: Datos) -> None:
    """Los mismos nodos, en el orden que sea, con cuántos son delante."""
    k = cuantos(o, b, "cuántas son")
    suyos, buenos = set(o.enteros(k)), set(b.enteros(k))
    exige(not buenos - suyos, f"falta {min(buenos - suyos, default=0)}")


@juez
def cses_2077(e: Datos, o: Datos, b: Datos) -> None:
    _nodos(e, o, b)


@juez
def cses_2076(e: Datos, o: Datos, b: Datos) -> None:
    k = cuantos(o, b, "carreteras imprescindibles")
    mismas(b.grupos(k), o.grupos(k))


@juez
def cses_3308(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E, k = e.grupos(m), cuantos(o, b, "colores que hacen falta")
    c = o.enteros(n)
    exige(all(1 <= x <= k for x in c), f"los colores van de 1 a {k}")
    for x, y in E:
        exige(c[x - 1] != c[y - 1], f"{x} y {y} están unidos y tienen el mismo color")


@juez
def cses_3358(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    E = set(e.grupos(m))
    if dice_si(o, b):
        dos = [o.enteros(o.entero()) for _ in range(2)]
        for c in dos:
            if c:
                camino(c, E)
        permutacion(dos[0] + dos[1], n)


@juez
def cf_20c(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    peso: Dict[Pareja, int] = {}
    for x, y, w in e.grupos(m, 3):
        peso[x, y] = peso[y, x] = min(w, peso.get((x, y), w))
    if hay(o, b, "-1"):
        mide = lambda c: sum(peso[p] for p in zip(c, c[1:]))      # noqa: E731
        c, mejor = o.resto(), b.resto()
        camino(c, peso, 1, n)
        exige(mide(c) == mide(mejor), f"mide {mide(c)}, y el más corto {mide(mejor)}")


@juez
def cf_377a(e: Datos, o: Datos, b: Datos) -> None:
    n, m, k = e.enteros(3)
    g, r = e.palabras(n), o.palabras(n)
    exige([f.replace("X", ".") for f in r] == g, "solo se puede cambiar algún punto por una X")
    exige(sum(f.count("X") for f in r) == k, f"hay que tapar {k}, y tapa {sum(f.count('X') for f in r)}")
    libres = busca(r, ".")
    exige(len(a_cuanto([f.replace("X", "#") for f in r], libres[:1])) == len(libres), "lo que queda libre está partido en trozos")


# ── Árboles ───────────────────────────────────────────────────────────────────
@juez
def cses_2079(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    E, c = e.grupos(n - 1), o.entero()
    exige(1 <= c <= n, f"los nodos van de 1 a {n}")
    quedan = ida_y_vuelta(x for x in E if c not in x)
    for x in (y for p in E if c in p for y in p if y != c):
        exige(len(alcanza(quedan, x)) <= n // 2, f"al quitar el {c} queda un trozo de {len(alcanza(quedan, x))}, más de la mitad")


@juez
def cses_1134(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    mismas(b.grupos(n - 1), o.grupos(n - 1))


@juez
def cses_1704(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    E = e.grupos(n - 1) + o.grupos(cuantos(o, b, "conexiones que hacen falta"))
    for i, (x, y) in enumerate(E):
        exige(y in alcanza(ida_y_vuelta(E[:i] + E[i + 1:]), x), f"si falla la de {x} a {y}, la red se parte")


@juez
def cses_1752(e: Datos, o: Datos, b: Datos) -> None:
    n, d = e.enteros(2)
    E = ida_y_vuelta(e.grupos(n - 1))
    s = o.enteros(cuantos(o, b, "oficinas que caben"))
    exige(len(set(s)) == len(s), "se repite una ciudad")
    for i, x in enumerate(s):
        lejos = alcanza(E, x)
        for y in s[i + 1:]:
            exige(lejos.get(y, 0) >= d, f"de {x} a {y} solo hay {lejos.get(y, 0)}")


@juez
def arbol_avl_rotaciones(e: Datos, o: Datos, b: Datos) -> None:
    van = sorted(set(e.enteros(e.entero())))
    exige(o.enteros(len(van)) == van, "no salen todos y en orden")
    alto = o.entero()
    exige(log2(len(van) + 1) <= alto + 1e-9 and alto <= 1.4405 * log2(len(van) + 2), f"un AVL con {len(van)} no puede medir {alto} de alto")


# ── Dinámica y cadenas ────────────────────────────────────────────────────────
@juez
def cses_3403(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    p, q, s = e.enteros(n), e.enteros(m), o.enteros(cuantos(o, b, "lo que mide la más larga"))
    exige(es_subsecuencia(s, p), "no está, en ese orden, en la primera lista")
    exige(es_subsecuencia(s, q), "no está, en ese orden, en la segunda lista")


@juez
def cses_3404(e: Datos, o: Datos, b: Datos) -> None:
    cses_3403(e, o, b)


@juez
def cses_1087(e: Datos, o: Datos, b: Datos) -> None:
    s, r, mejor = e.palabra(), o.palabra(), len(b.palabra())
    exige(not set(r) - set("ACGT"), "las letras son A, C, G y T")
    exige(not es_subsecuencia(r, s), "sí que aparece")
    exige(len(r) == mejor, f"hay una que mide {mejor}")


@juez
def cf_977f(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    a, p = e.enteros(n), o.enteros(cuantos(o, b, "lo que mide la más larga"))
    exige(all(1 <= i <= n for i in p) and all(i < j for i, j in zip(p, p[1:])), "las posiciones tienen que ir de menor a mayor")
    for i, j in zip(p, p[1:]):
        exige(a[j - 1] == a[i - 1] + 1, f"después de un {a[i - 1]} tiene que ir un {a[i - 1] + 1}, no un {a[j - 1]}")


@juez
def cses_1111(e: Datos, o: Datos, b: Datos) -> None:
    s, r, mejor = e.palabra(), o.palabra(), len(b.palabra())
    exige(r == r[::-1], "no se lee igual al revés")
    exige(r in s, "no es un trozo del texto")
    exige(len(r) == mejor, f"hay uno que mide {mejor}")


@juez
def cses_2106(e: Datos, o: Datos, b: Datos) -> None:
    s = e.palabra()
    if hay(o, b, "-1"):
        r, mejor = o.palabra(), len(b.palabra())
        exige(sum(s.startswith(r, i) for i in range(len(s))) > 1, "ese trozo no sale dos veces")
        exige(len(r) == mejor, f"hay uno que mide {mejor}")


@juez
def cses_3225(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    sa = e.enteros(n)
    if hay(o, b, "-1"):
        s = o.palabra()
        exige(re.fullmatch(f"[a-z]{{{n}}}", s), f"tienen que ser {n} letras minúsculas")
        suyo = [i + 1 for i in sorted(range(n), key=lambda i: s[i:])]
        exige(suyo == sa, f"sus sufijos se ordenan así: {' '.join(map(str, suyo))}")


# ── Adivinanzas: moverlo o repartirlo hasta que quede como se pide ────────────
@juez
def cses_2427(e: Datos, o: Datos, b: Datos) -> None:
    n, s = e.entero(), e.palabra()
    if hay(o, b, "-1"):
        k = o.entero()
        exige(0 <= k <= 1000, "no puede pasar de 1000 movimientos")
        for i, t in enumerate(o.palabras(k), 1):
            h, g = s.index(".."), t.find("..")
            exige(sorted(t) == sorted(s) and g >= 0, f"en el movimiento {i} no están las mismas letras, con los dos huecos juntos")
            como = list(s)
            como[h:h + 2] = s[g:g + 2]
            como[g:g + 2] = ".."
            exige(abs(h - g) > 1 and t == "".join(como), f"en el movimiento {i} no se lleva una pareja de letras a los huecos")
            s = t
        exige("BA" not in s.replace(".", ""), "al final queda alguna B delante de una A")


@juez
def cses_1698(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    x, k = e.enteros(n), cuantos(o, b, "las menos rondas posibles")
    for i in range(1, k + 1):
        parejas = o.grupos(o.entero())
        sitios = [s for p in parejas for s in p]
        exige(all(1 <= s <= n for s in sitios), f"los sitios van del 1 al {n}")
        exige(len(set(sitios)) == len(sitios), f"en la ronda {i}, un mismo sitio está en dos intercambios")
        for p, q in parejas:
            x[p - 1], x[q - 1] = x[q - 1], x[p - 1]
    exige(x == sorted(x), f"no queda ordenado: {' '.join(map(str, x[:12]))}")


@juez
def cses_2075(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    x, k = e.enteros(n), o.entero()
    exige(0 <= k <= n, f"no se puede dar la vuelta más de {n} veces")
    for p, q in o.grupos(k):
        exige(1 <= p <= q <= n, f"de {p} a {q} no hay ningún tramo")
        x[p - 1:q] = x[p - 1:q][::-1]
    exige(x == sorted(x), f"no queda ordenado: {' '.join(map(str, x[:12]))}")


@juez
def cses_2402(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    x = e.enteros(n)
    if hay(o, b):
        pilas: Dict[int, List[int]] = {1: [], 2: []}
        toca = 1                                             # el siguiente que tiene que salir
        for v, p in zip(x, o.enteros(n)):
            exige(p in pilas, "las pilas son la 1 y la 2")
            pilas[p].append(v)
            while any(q[-1:] == [toca] for q in pilas.values()):
                (pilas[1] if pilas[1][-1:] == [toca] else pilas[2]).pop()
                toca += 1
        for q in pilas.values():
            exige(toca not in q, f"el {toca} no puede salir cuando le toca: tiene encima el {q[-1:] and q[-1]}")


@juez
def cses_3159(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    quedan = Counter(e.enteros(n))
    if hay(o, b, "-1"):
        for p, q in o.grupos(n - 1):
            for v in (p, q):
                exige(quedan[v], f"en ese momento no hay ningún {v}")
                quedan[v] -= 1
            quedan[abs(p - q)] += 1
        exige(quedan[0], f"al final queda un {next(quedan.elements(), 0)}, no un 0")


@juez
def cses_3425(e: Datos, o: Datos, b: Datos) -> None:
    x = Counter(e.enteros(e.entero()))
    if hay(o, b):
        p, q = (o.enteros(o.entero()) for _ in range(2))
        exige(p and q, "los dos grupos tienen que tener algo")
        sobra = Counter(p) + Counter(q) - x
        exige(not sobra, f"el {next(iter(sobra), 0)} sale más veces de las que está")
        exige(sum(p) == sum(q), f"uno suma {sum(p)} y el otro {sum(q)}")


@juez
def cses_3312(e: Datos, o: Datos, b: Datos) -> None:
    n, m = e.enteros(2)
    g = e.palabras(n)
    if hay(o, b):
        r = o.palabras(n)
        exige(all(re.fullmatch(f"[ABC]{{{m}}}", f) for f in r), f"tienen que ser {n} filas de {m} letras: A, B o C")
        for i in range(n):
            for j in range(m):
                exige(r[i][j] != g[i][j], f"la de la fila {i + 1} y columna {j + 1} no ha cambiado")
                exige(r[i][j] not in (r[i][j - 1:j], r[i - 1][j] if i else ""), f"en la fila {i + 1} y columna {j + 1} hay la misma letra que al lado")


@juez
def cses_2131(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    filas, columnas, c = e.enteros(n), e.enteros(n), e.grupos(n, n)
    if hay(o, b, "-1"):
        total, r = cuantos(o, b, "lo máximo que se puede conseguir"), o.palabras(n)
        exige(all(re.fullmatch(f"[X.]{{{n}}}", f) for f in r), f"tienen que ser {n} filas de {n}: X o punto")
        for i in range(n):
            exige(r[i].count("X") == filas[i], f"en la fila {i + 1} hay que elegir {filas[i]}, no {r[i].count('X')}")
            hay_ = sum(f[i] == "X" for f in r)
            exige(hay_ == columnas[i], f"en la columna {i + 1} hay que elegir {columnas[i]}, no {hay_}")
        suman = sum(c[i][j] for i in range(n) for j in range(n) if r[i][j] == "X")
        exige(suman == total, f"las elegidas suman {suman}")


# ── Números y geometría ───────────────────────────────────────────────────────
@juez
def cses_2430(e: Datos, o: Datos, b: Datos) -> None:
    n, s, mejor = e.entero(), o.palabra(), len(b.palabra())
    exige(not set(s) - {"0", "1"}, "solo puede llevar ceros y unos")
    acaban = {"0": 0, "1": 0}                                # subsecuencias distintas, por su última letra
    for c in s:
        acaban[c] = sum(acaban.values()) + 1
    exige(sum(acaban.values()) == n, f"tiene {sum(acaban.values())} subsecuencias distintas, no {n}")
    exige(len(s) == mejor, f"hay una que mide {mejor}")


@juez
def euclides_extendido(e: Datos, o: Datos, b: Datos) -> None:
    (p, q), (d, x, y) = e.enteros(2), o.enteros(3)
    exige(d == gcd(p, q), f"el mcd es {gcd(p, q)}, no {d}")
    exige(p * x + q * y == d, f"{p} · {x} + {q} · {y} da {p * x + q * y}, no {d}")


def _sistema(e: Datos, o: Datos, b: Datos, modulo: int) -> None:
    n, m = e.enteros(2)
    A = e.grupos(n, m + 1)
    if hay(o, b, "-1"):
        x = o.enteros(m)
        exige(all(0 <= y < modulo for y in x), f"los valores van de 0 a {modulo - 1}")
        for i, f in enumerate(A, 1):
            exige((sum(p * q for p, q in zip(f, x)) - f[m]) % modulo == 0, f"no cumple la ecuación {i}")


@juez
def cses_3154(e: Datos, o: Datos, b: Datos) -> None:
    _sistema(e, o, b, PRIMO)


@juez
def sistemas_de_ecuaciones_eliminacion_de_gauss(e: Datos, o: Datos, b: Datos) -> None:
    _sistema(e, o, b, 7)


@juez
def cses_3355(e: Datos, o: Datos, b: Datos) -> None:
    for n in e.enteros(e.entero()):
        c = o.enteros(4)
        exige(sum(x * x for x in c) == n, f"{' + '.join(f'{x}²' for x in c)} = {sum(x * x for x in c)}, no {n}")


@juez
def cses_2195(e: Datos, o: Datos, b: Datos) -> None:
    k = cuantos(o, b, "puntos que toca la goma")
    suyos, buenos = set(o.grupos(k)), set(b.grupos(k))
    exige(not buenos - suyos, "falta el {} {}".format(*min(buenos - suyos, default=(0, 0))))


@juez
def cses_2129(e: Datos, o: Datos, b: Datos) -> None:
    n = e.entero()
    C, total = e.grupos(n, n), cuantos(o, b, "lo menos que puede costar")
    p = o.grupos(n)
    permutacion([x for x, _ in p], n)
    permutacion([y for _, y in p], n)
    exige(sum(C[x - 1][y - 1] for x, y in p) == total, f"ese reparto cuesta {sum(C[x - 1][y - 1] for x, y in p)}")


# ── El que se usa ─────────────────────────────────────────────────────────────
def pega(problema: str, entrada: str, salida: str, buena: str) -> Optional[str]:
    """Qué le pasa a la salida de un programa: "" si vale. None si ese problema no necesita juez: basta con comparar."""
    mira = JUECES.get(problema)
    if mira is None:
        return None
    o = Datos(salida)
    try:
        mira(Datos(entrada), o, Datos(buena))
        exige(o.i == len(o.trozos), f"sobra algo al final: «{' '.join(o.trozos[o.i:])[:30]}»")
    except Mal as m:
        return str(m)
    except (IndexError, KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError):      # una entrada o una respuesta que no tienen la forma que toca
        return "no tiene la forma que pide el enunciado"
    return ""
