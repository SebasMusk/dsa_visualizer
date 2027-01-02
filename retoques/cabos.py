"""retoques/cabos.py — la línea que falta, por los cabos sueltos que deja: una variable que se mira y a la que nadie da otro valor, o una que se calcula
y luego no se usa.

hora = 0, y en ningún sitio hora += dura. Se lee jefe, y nadie lo apunta en hijos[jefe]. Se rellena nuevo, y nunca pasa a ser dp. Dentro del bucle se saca de
la cola, y ahí no se mete nada. Hay una función, criba(), y nadie la llama… Lo que falta es una línea que una los dos cabos, y casi siempre está al final de un
bucle o al principio. Aquí se piensa cuáles podrían ser. Qué variables hay y dónde se puede poner una línea lo dicen cabos_cpp.py y cabos_python.py, que también
saben cómo se escribe cada cosa.
"""
from __future__ import annotations

import re
from typing import Dict, Iterator, List, NamedTuple, Sequence, Set, Tuple

ULTIMA = 3                                                                # la fase de lo que solo se prueba si con todo lo demás no sale
# Qué es cada variable
NUMERO, SI, LETRA, TEXTO = "número", "sí o no", "letra", "texto"
LISTA, SIES, TABLA, TABLA_SIES, VACIA = "lista", "lista de síes", "tabla", "tabla de síes", "lista vacía"      # una lista vacía es a la que se le van poniendo cosas
CUBOS, CUBOS_PARES, PARES = "lista de listas", "lista de listas de pares", "lista de pares"
COLA, COLA_PARES, CONJUNTO, MAPA, PUNTERO, OTRA = "cola", "cola de pares", "conjunto", "mapa", "puntero", "otra cosa"
LABERINTO, TEXTOS, FUNCION = "tabla de letras", "lista de textos", "función"


class Cosa(NamedTuple):
    """Una variable. `quieta`: se mira, y siempre vale lo del principio, o de ahí solo se le quita; o, mientras dura el bucle, lo que se le dio antes de entrar. `muerta`: se le da algún valor,
    y nadie lo mira. `fija`: empezó con una cuenta y no cambia, aunque está fuera del bucle. `sube`: solo se le suma, a ella o a sus casillas."""
    nombre: str
    que: str
    quieta: bool = False
    muerta: bool = False
    linea: int = 0
    tipo: str = ""                                                        # para saber si dos son de lo mismo
    empieza: str = ""                                                     # con qué, si es un número o algo así de corto. De un puntero, por dónde se sigue: «->next»
    fija: bool = False
    sube: bool = False
    campos: Tuple[str, ...] = ()                                          # los números que lleva dentro: «.first», «->valor»
    de_cada: bool = False                                                 # ¿los lleva cada una de sus casillas?
    en: int = 0                                                           # desde dónde existe
    vacio: int = 0                                                        # de una cola, el bucle en el que se saca y no se mete: en qué línea está
    const: bool = False                                                   # no se le puede dar otro valor, o es de las que no se cambian: MOD
    clavada: bool = False                                                 # la mira el while en el que se está, y ahí nadie la cambia
    relleno: str = ""                                                     # con qué se llenó al principio, si no es con ceros: -1, INF
    leida: bool = False                                                   # se lo da la entrada


class Sitio(NamedTuple):
    """Dónde se puede poner una línea: al final de un bloque o, si es un bucle, también al empezar cada vuelta. `mueven`: las variables de los bucles en los que está, el de dentro al final. `suyas`: a las que
    ese bloque da valor; `cerca`: a las que se lo dan los de fuera, sin salir del bucle. `recibe`: lo que recibe la función. `letras`: las que nombra el programa. `llama`: las funciones que no
    llama nadie, y cuántos números reciben. `vacias`: las colas del bucle que empieza justo ahí, si nadie les ha metido nada; `casillas`: en cuáles se acaba de escribir algo, y `metidas`: qué se acaba
    de meter en la cola. `signo`: «-», si en el montón las cosas entran en negativo. `restos`: con qué se hace % en el programa. `cambian`: las que
    cambian en algún sitio del bloque, aunque sea en otro bucle que tenga dentro. `si`: las que mira el if del que es ese bloque."""
    hay: Sequence[Cosa]
    mueven: Sequence[str]
    suyas: Sequence[str]
    recibe: Sequence[str] = ()
    letras: Sequence[str] = ()
    cerca: Sequence[str] = ()
    llama: Sequence[Tuple[str, int]] = ()
    vacias: Sequence[str] = ()
    casillas: Sequence[Tuple[str, ...]] = ()
    metidas: Sequence[Tuple[str, ...]] = ()
    signo: str = ""
    restos: Sequence[str] = ()
    cambian: Sequence[str] = ()
    si: Sequence[str] = ()


DE_VARIAS = {LISTA, SIES, TABLA, TABLA_SIES, COLA, COLA_PARES, CONJUNTO, MAPA}      # a un número que solo cambia fuera del bucle no le pasa nada raro
Camino = Tuple[int, ...]                                                  # la función, y los bucles, de fuera adentro: dónde empieza cada uno


class Uso:
    """Lo que se hace con una variable. `nace`: es un parámetro, o la de un for que recorre algo: ya viene con un valor. `lee`: alguien mira lo que vale. `hace`: qué se le hace: «pone», otro valor o algo
    más dentro; «sube» y «baja», sumarle y restarle; «quita», sacar algo; «mueve», cambiar de sitio lo que tiene. `cin`: se lo da la entrada. `hondo`: en cuántos bucles está. `cambia`: en qué función y
    dentro de qué bucles se le da algo; `cuenta`, si alguna vez es algo que se calcula, y `valen`, los números escritos que se le dan; `mira`, dónde se mira o se le quita, y `saca`, dónde se le quita."""

    def __init__(self, nace: bool, hondo: int) -> None:
        self.nace, self.lee, self.hace, self.cin, self.hondo = nace, False, set(), False, hondo      # type: bool, bool, Set[str], bool, int
        self.cambia, self.mira, self.saca, self.cuenta = set(), set(), set(), False      # type: Set[Camino], Set[Camino], Set[Camino], bool
        self.valen: Set[str] = set()
        self.nacio: Camino = ()                                           # si nació con algo dentro, dónde
        self.ultima = 0                                                   # dónde está lo último que se le da
        self.crece = False                                                # se le mete algo más, o se le da otro valor entero: con darle algo a una casilla que ya tenía, no

    def clavada(self, bucle: Camino) -> bool:
        """¿En ese bucle no le da nadie otro valor, ni le quita nada? Si es lo que mira el while para saber si sigue, no acaba nunca."""
        return not any(c[:len(bucle)] == bucle for c in self.cambia | self.saca)

    def quieta_dentro(self, aqui: Camino, cola: bool = False) -> int:
        """¿Solo se le dio algo antes de entrar en uno de los bucles en los que está eso, y dentro se mira? Cuál es. De una cola, da igual si se llenó en otro bucle; de una lista, si allí
        solo se le puso un número escrito: dist[i][j] = 0. Con lo demás no pasa nada raro: se calculó antes, y ahora se usa."""
        cambia = self.cambia or ({self.nacio} if cola and self.nacio else set())
        largo = max(map(len, cambia), default=0)
        if self.nace or self.cin or not largo:
            return 0
        for k in range(1, len(aqui)) if cola or not self.cuenta else [largo] if largo < len(aqui) and all(aqui[:len(c)] == c for c in cambia) else []:
            if any(m[:k + 1] == aqui[:k + 1] for m in self.mira) and not any(c[:k + 1] == aqui[:k + 1] for c in cambia):
                return aqui[k]
        return 0


Orden = Tuple[str, str, str]                                              # («=», «+=», «/=», «max», «min», «sigue», «mete», «saca», «gira», «resta» o «llama»; a quién; qué)


def _escoge(cosas: Sequence[Cosa], s: Sitio, *cuales: str) -> List[str]:
    """Las de esas clases, y primero las que nadie mira y las que se acaban de calcular o de leer. Las que valen siempre lo mismo, como n, al final."""
    van = [c for c in cosas if c.que in cuales]
    return [c.nombre for c in sorted(van, key=lambda c: (not c.muerta, c.nombre not in s.suyas, c.nombre not in s.mueven, c.nombre not in s.cerca, c.nombre not in s.cambian, c.nombre not in s.recibe))]


def _parejas(s: Sitio) -> List[Tuple[str, str]]:
    """De dos en dos, tal como vienen: (i, j), (nx, ny), (x, y)."""
    numeros = {*(c.nombre for c in s.hay if c.que == NUMERO), *s.mueven}
    return list(dict.fromkeys((a, b) for van in (s.mueven[-2:], s.suyas, s.cerca, s.recibe) for a, b in zip(van, van[1:]) if a != b and {a, b} <= numeros))


def _al_entrar(s: Sitio) -> Iterator[Orden]:
    """while (!q.empty()), y todavía no hay nada dentro."""
    van = list(dict.fromkeys([*s.casillas, *((x,) for x in s.recibe[:3]), ("1",), ("0",), *((x,) for x in _escoge(s.hay, s, NUMERO)[:4]), *_parejas(s)[:3]]))
    for q in s.vacias:
        c = next((c for c in s.hay if c.nombre == q), None)
        if c is not None and c.que == COLA_PARES:
            yield from (("mete", q, ", ".join(v)) for i in van for v in ([i] if len(i) == 2 else [("0", *i), (*i, "0")] if len(i) == 1 else []))
        elif c is not None:
            yield from (("mete", q, i[0]) for i in van if len(i) == 1)


def _lo_primero(s: Sitio) -> Iterator[Orden]:
    """q.push(s), y falta dist[s] = 0."""
    van = list(dict.fromkeys(y for x in s.metidas for y in ([x] if len(x) == 1 else [x, x[1:], x[:1]])))
    for c in s.hay:
        dos = c.que in (TABLA, TABLA_SIES)
        for i in van if c.que in (LISTA, SIES, TABLA, TABLA_SIES) and not c.const else ():
            if len(i) == 1 + dos and i not in s.casillas:
                yield from (("=", c.nombre + "".join(f"[{x}]" for x in i), w) for w in (["sí"] if c.que in (SIES, TABLA_SIES) else ["0", "1"]))


def _llamadas(s: Sitio) -> Iterator[Orden]:
    numeros = _escoge(s.hay, s, NUMERO)[:4]
    dentro = list(s.mueven)[::-1][:2]
    for f, n in s.llama:
        unos = list(dict.fromkeys([*dentro, *numeros, "1", "0"]))
        varios = {0: [""], 1: unos, 2: [*(f"{a}, {b}" for a, b in _parejas(s)[:4]), *(f"{a}, {b}" for a in dentro[:1] for b in numeros[:3] if a != b), "1, 0", "0, -1", "1, -1", "0, 1", "0, 0", *(f"{a}, {b}" for a in ("0", "1") for x in numeros for b in (x, f"{x} - 1")), *(f"{x}, 0" for x in unos[:3])],
                  3: ["1, 0, 0", "0, -1, 0", *(f"{a}, {b}" for a in ("1", "0") for x in numeros for b in (f"0, {x} - 1", f"1, {x}", f"0, {x}"))]}.get(n, [])
        yield from (("llama", f, x) for x in varios)


def ordenes(s: Sitio) -> Iterator[Tuple[int, int, Orden]]:
    """(cuánto promete, lo lejos que quedan sus variables, orden). Lo primero es 0 si une dos cabos sueltos, 1 si solo hay uno, y 2 si no es seguro que haya ninguno. Lo segundo,
    cuántas de las que nombra no son de ese bloque, ni parecidas a otra a la que ahí se le da algo: entra[u] = reloj, y falta sale[u] = reloj."""
    muertas, visto = {c.nombre for c in s.hay if c.muerta}, set()
    a_mano = {*s.suyas, *s.mueven, *s.recibe, *s.cerca}
    lineas = {c.linea for c in s.hay if c.nombre in s.suyas}
    hermanas = {c.nombre for c in s.hay if c.linea in lineas and c.nombre not in s.suyas}

    def lejos(o: Orden) -> int:
        return sum(c.nombre not in a_mano and c.nombre not in hermanas and _nombra(c.nombre, o[1] + " " + o[2]) for c in s.hay)
    yield from ((0, 0, o) for o in _llamadas(s))
    if s.vacias or s.metidas:
        yield from ((0, 0, o) for o in _al_entrar(s))
        yield from ((1, 0, o) for o in _lo_primero(s))
        return
    for r in s.hay:
        if r.const or r.nombre in s.mueven and not r.clavada or r.muerta and r.que in (NUMERO, LETRA, SI):
            continue
        if r.que == LABERINTO and r.quieta:                               # todas.push_back(actual)
            yield from ((1, 0, ("mete", r.nombre, c.nombre)) for c in s.hay if c.que == TEXTO)
        if r.que == LABERINTO:                                            # nadie lo cambia: a lo mejor había que ir marcando por dónde se pasa
            for i, j in _parejas(s) if r.fija else []:
                yield from ((1, 0, ("=", f"{r.nombre}[{i}][{j}]", x)) for x in dict.fromkeys([*s.letras[:4], "'#'", "'0'"]))      # la suya, o una que no sea ninguna
            continue
        listas = [c.nombre for c in s.hay if c.que in (LISTA, MAPA)][:4]
        if r.clavada and r.que == NUMERO:                                 # while (i < n) { …; i++; }, while (x != 1) { …; x = padre[x]; }
            yield from ((0, 0, (como, r.nombre, "1")) for como in ("+=", "-="))
            yield from ((0, 0, (como, r.nombre, f"{x}[{r.nombre}]")) for x in listas for como in ("=", "+="))
            yield from ((0, 0, (como, r.nombre, "2")) for como in ("/=", "*="))      # while (n > 0) { …; n /= 2; }
            yield from ((0, 0, (como, r.nombre, f"{r.nombre} & -{r.nombre}")) for como in ("-=", "+="))      # while (i > 0) { s += t[i]; i -= i & -i; }
        if r.clavada and r.que == PUNTERO:
            yield from ((0, 0, ("=", r.nombre, r.nombre + sigue)) for sigue in r.empieza.split())
        if r.clavada and r.que in (COLA, COLA_PARES):                     # while (!st.empty() && …) st.pop();
            yield 0, 0, ("saca", r.nombre, "")
        if r.que in (COLA, COLA_PARES) and r.nombre in s.si:              # if (q.front() <= i - k) q.pop();
            yield from ((1, 0, ("saca", r.nombre, por)) for por in ("", "delante"))
        if r.fija:
            yield from ((2, 0, ("=", r.nombre, x)) for x in [*s.mueven[::-1][:2], *[c.nombre for c in s.hay if c.que == NUMERO and c.nombre in s.suyas][:2]])      # if (…) fin = x;
            yield from ((2, 0, (como, r.nombre, "1")) for como in ("+=", "-="))
            yield from ((2, 0, (como, r.nombre, x)) for x in dict.fromkeys([*[c.nombre for c in s.hay if c.que == NUMERO and c.nombre in s.suyas][:2], *s.mueven[::-1][:1], *(f"{x}[{i}]" for x in listas[:1] for i in s.mueven[-1:])]) for como in ("max", "min"))      # int mejor = a[0];
            yield from ((2, 0, ("-=", r.nombre, x)) for x in dict.fromkeys([*s.mueven[::-1][:1], *[c.nombre for c in s.hay if c.que == NUMERO and c.nombre in s.suyas][:2]]))      # if (x <= falta) { …; falta -= x; }
            yield from ((2, 0, ("=", r.nombre, f"{r.nombre} * {w} % {m}")) for m in s.restos[:2] for w in [r.nombre, *[x for x in [*s.suyas, *s.cerca, *s.recibe] if any(c.nombre == x and c.que == NUMERO for c in s.hay)][:2]])      # a = a * a % m
            yield from ((2, 0, ("sigue", r.nombre, w)) for i in s.mueven[-1:] for w in [i, *(f"{x}[{i}]" for x in listas[:2])])      # actual = max(x, actual + x)
            yield from ((2, 1, ("=", r.nombre, f"{x}[{r.nombre}]")) for x in listas)      # x = padre[x], x -= dx[d]
            yield from ((2, 1, (como, r.nombre, f"{x}[{i}]")) for x in listas for i in [i for i in [*s.suyas, *s.mueven] if i != r.nombre and any(c.nombre == i and c.que == NUMERO for c in s.hay)][:2] for como in ("+=", "-="))
            continue
        if r.que == NUMERO and r.nombre in s.recibe:                      # for (int j = 0; …) if (k >> j & 1) u = salto[j][u];
            yield from ((2, 0, ("=", r.nombre, w)) for c in s.hay if c.que == TABLA for i in s.mueven[-1:] for w in (f"{c.nombre}[{i}][{r.nombre}]", f"{c.nombre}[{r.nombre}][{i}]"))
        if r.sube and r.que == NUMERO and s.mueven:                       # la ventana se mueve, y lo que se queda fuera sigue sumando: suma -= a[i], suma -= a[i - k]
            de = [c.nombre for c in s.hay if c.que in (LISTA, MAPA, VACIA) and not c.quieta][:2]
            yield from ((2, 0, ("-=", r.nombre, f"{x}[{i}]")) for x in de for i in dict.fromkeys(y for y in s.suyas if y != r.nombre and any(c.nombre == y and c.que == NUMERO for c in s.hay)))
            yield from ((2, 0, ("-=", r.nombre, f"{x}[{s.mueven[-1]} - {c.nombre}]")) for x in de for c in s.hay if c.que == NUMERO and not c.sube and c.nombre not in (r.nombre, s.mueven[-1]) and c.nombre in s.si)
        if r.sube and r.que == LISTA:
            for i in dict.fromkeys([*s.mueven[::-1], *_escoge(s.hay, s, NUMERO)[:3]]):
                yield 2, int(i not in a_mano), ("-=", f"{r.nombre}[{i}]", "1")
        if r.sube and r.que == NUMERO and s.mueven and r.empieza:         # racha += 1, y nunca vuelve a empezar
            yield 2, 0, ("=", r.nombre, r.empieza)
        for o in _con(r, s):
            usa = {x for x in muertas if x != r.nombre and _nombra(x, o[1] + " " + o[2])}
            if (r.quieta or usa) and o not in visto and o[1] != o[2]:
                visto.add(o)
                yield 0 if r.quieta and usa else 1, lejos(o), o


def _nombra(x: str, texto: str) -> bool:
    i = texto.find(x)
    while i >= 0:
        if not (texto[i - 1:i].isalnum() or texto[i - 1:i] in ("_", ".")) and not (texto[i + len(x):i + len(x) + 1].isalnum() or texto[i + len(x):i + len(x) + 1] == "_"):
            return True
        i = texto.find(x, i + 1)
    return False


def _con(r: Cosa, s: Sitio) -> Iterator[Orden]:
    """Lo que se podría hacer con r en ese sitio."""
    otras, x = [c for c in s.hay if c.nombre != r.nombre], r.nombre
    numeros, dentro = _escoge(otras, s, NUMERO)[:6], list(s.mueven)[::-1]
    muertas = [c.nombre for c in otras if c.muerta and c.que == NUMERO][:4]
    if r.que not in (NUMERO, SI, LETRA):                                  # dp = nuevo
        yield from (("=", x, c.nombre) for c in otras if c.tipo and c.tipo == r.tipo and c.muerta)
    en_ella = [f"{c.nombre}[{i}]" for c in otras if c.muerta and c.que in (LISTA, MAPA) for i in dict.fromkeys([*dentro[:1], *numeros[:3]])] + [f"{c.nombre}[{i}]" for c in otras if c.que == LISTA and not c.muerta for i in dict.fromkeys([*dentro[:2], *s.recibe[:1]])][:4]
    if r.quieta:
        en_ella += [c.nombre + k for c in otras if not c.de_cada for k in c.campos][:4] + [f"{c.nombre}[{i}]{k}" for c in otras if c.de_cada for i in dentro[:1] for k in c.campos][:4]
    letras = _escoge(otras, s, LETRA)[:2] + [f"{c.nombre}[{i}]" for c in otras if c.que == TEXTO for i in dict.fromkeys([*dentro[:1], *[x for x in numeros if x in s.suyas][:4]])][:5]
    donde = list(dict.fromkeys([*dentro, *numeros]))[:5]
    de_aqui, de_otra = [i for i in donde if i in dentro or i in s.recibe or i in s.suyas or i in s.cerca][:4], []      # type: List[str], List[Orden]
    for i, j in ((i, j) for i in de_aqui for j in de_aqui if i != j and r.quieta):      # dist[v] = dist[u] + 1, tam[u] += tam[v]
        de_otra += [("=", f"{x}[{i}]", f"{x}[{j}] + {w}") for w in ["1", *(w for w in de_aqui if w not in (i, j))]]
        de_otra += [("=", f"{x}[{i}]", f"{j} + {w}") for w in de_aqui if w > j and i != w]      # dist[v] = d + w
        de_otra += [("+=", f"{x}[{i}]", f"{x}[{j}]"), ("max", f"{x}[{i}]", f"{x}[{j}] + 1"), ("+=", f"{x}[{i}]", f"{x}[{j}] + 1")]
    if r.que == PUNTERO:
        yield from (("=", x, x + sigue) for sigue in r.empieza.split())
    elif r.que == NUMERO:
        for w in [*numeros, *en_ella]:
            yield from ((como, x, w) for como in ("+=", "=", "max", "min"))
        yield "+=", x, "1"
        yield from (("sigue", x, w) for w in [*dentro[:1], *en_ella[:2]] if r.quieta)      # actual = max(x, actual + x)
        yield from (("*=" if r.empieza == "1" else "^=", x, w) for w in [*numeros, *en_ella] if r.quieta)
        yield from (("=", x, f"{x} * {w} % {m}") for m in s.restos[:2] for w in [*numeros, "2"] if r.quieta and r.empieza == "1" and w != m)      # r = r * a % m
        yield from (("+=", x, f"{w} * ({w} - 1) / 2") for w in numeros[:2] if r.quieta)      # las parejas que se pueden hacer con w
        yield from ((como, x, cuenta) for k, a in enumerate(muertas) for b in muertas[k + 1:] if r.quieta for cuenta in (f"{a} * {b}", f"{a} + {b}", f"abs({a} - {b})") for como in ("+=", "max", "min"))      # total += a * b
        yield from ((como, x, f"{a} - {b}{mas}") for a in donde[:3] for b in donde[:3] if a != b and r.quieta for mas in (" + 1", "") for como in ("max", "+="))      # mejor = max(mejor, r - l + 1)
    elif r.que in (LISTA, VACIA):
        if r.que == VACIA:
            yield from (("mete", x, w) for w in [*numeros, *en_ella, *dentro[:1]])
            if r.quieta and r.empieza:                                    # pre = [0], y pre.append(pre[-1] + x)
                yield from (("mete", x, f"{x}[-1] + {w}") for w in [*numeros[:3], *(f"{c.nombre}[{i}]" for c in otras if c.que == LISTA for i in dentro[:1])])
            if r.quieta and r.tipo == LISTA:                              # en Python, una lista puede ser de cualquier cosa: todas.append(actual[:])
                yield from (("mete", x, w) for c in otras for w in ([c.nombre] if c.que == TEXTO else [f"{c.nombre}[:]", f"''.join({c.nombre})"] if c.que in (LISTA, VACIA, COLA) else []))
        if r.que == LISTA:
            yield from de_otra
            for i in donde:
                yield from (("=", f"{x}[{i}]", w) for w in [*numeros[:4], *dentro, *en_ella] if w != i)
                yield from ((como, f"{x}[{i}]", w) for w in [*numeros, *en_ella][:4] if w != i for como in ("+=", "max", "min"))
                yield "+=", f"{x}[{i}]", "1"
                yield "=", f"{x}[{i}]", "1"
            yield from (("+=", f"{x}[{v}]", "1") for v in en_ella)
            yield from (("=", f"{x}[{v}]", i) for v in en_ella for i in dentro[:1])
            yield from _de_antes(r, s, [f"{c.nombre}[{i}]" for c in otras if c.que == LISTA and not c.quieta for i in dentro[:1]][:3] + [w for w in numeros if w in s.suyas][:2])
            yield from (("=", f"{x}[{i}]", f"{c.nombre}[-1]") for c in otras if c.que == COLA or c.que == VACIA and not c.quieta for i in dentro[:1])      # el primero mayor, con una pila
            for c in [c for c in otras if c.que == LETRA and c.nombre in (*s.mueven, *s.suyas)][:2] if r.quieta else []:
                yield from (("+=", f"{x}[{c.nombre} - {a}]", "1") for a in dict.fromkeys([*(y for y in s.letras if y.strip("'\"") in ("a", "A", "0")), "'a'", "'A'", "'0'"]))      # veces[c - 'a']++
    elif r.que == SI:
        yield from (("=", x, w) for w in (["no"] if r.empieza.lower() == "true" else ["sí"]) if r.quieta)
    elif r.que == SIES:
        yield from (("=", f"{x}[{i}]", w) for i in [*donde, *en_ella] for w in ("sí", "no"))      # o no, si empezaron todos en que sí: la criba
    elif r.que in (TABLA, TABLA_SIES):
        juntos = _parejas(s)[:4]
        if r.que == TABLA and len(dentro) > 2:                            # for k: for i: for j:, y dentro, nada
            j, i, k = dentro[:3]
            yield "min", f"{x}[{i}][{j}]", f"{x}[{i}][{k}] + {x}[{k}][{j}]"
        if r.que == TABLA and len(dentro) == 1:                           # un tramo de uno: dp[i][i] = a[i]
            yield from (("=", f"{x}[{dentro[0]}][{dentro[0]}]", w) for w in [*(f"{c.nombre}[{dentro[0]}]" for c in otras if c.que == LISTA and not c.quieta), "1", "0"][:4])
        if r.que == TABLA and len(dentro) > 1:
            yield from _de_antes(r, s, [c.nombre for c in otras if c.que == TABLA and not c.quieta][:2])
        pares = juntos + [(i, j) for k, j in enumerate(dentro) for i in dentro[k + 1:]][:3] + [(i, j) for i in numeros[:3] for j in numeros[:3] if i != j]
        for i, j in dict.fromkeys(pares):
            yield from (("=", f"{x}[{i}][{j}]", w) for w in (["sí"] if r.que == TABLA_SIES else [w for w in dict.fromkeys([*dentro[:1], *numeros]) if w not in (i, j)][:3] + ["1"]))
            if r.que == TABLA:
                yield "+=", f"{x}[{i}][{j}]", "1"
                yield from (("=", f"{x}[{i}][{j}]", f"{x}[{a}][{b}] + 1") for a, b in juntos if (i, j) in juntos and (a, b) != (i, j) and r.quieta)
    elif r.que in (CUBOS, CUBOS_PARES):
        if r.quieta:                                                      # todas.push_back(actual)
            yield from (("mete", x, c.nombre) for c in otras if c.que in (LISTA, VACIA) and c.tipo and f"<{c.tipo}>" in r.tipo)
        for i in donde:
            for w in donde:
                if w != i and r.que == CUBOS:
                    yield "mete", f"{x}[{i}]", w
                yield from (("mete", f"{x}[{i}]", f"{w}, {z}") for z in numeros if r.que == CUBOS_PARES and len({i, w, z}) == 3)
    elif r.que == COLA:
        yield from (("mete", x, w) for w in [*numeros, *dentro, *letras])
    elif r.que in (COLA_PARES, PARES):
        yield from (("mete", x, f"{v}, {w}") for v, w in _parejas(s)[:3])
        for v in [f"{c.nombre}[{i}], {i}" for c in otras if c.que == LISTA and not c.muerta for i in donde[:2]][:4]:      # pq.push({d[v], v})
            yield from (("mete", x, w) for w in dict.fromkeys((s.signo + v, v, ", ".join(v.split(", ")[::-1]))))
        yield from (("mete", x, f"{s.signo}{v}, {w}") for v in donde for w in donde if v != w)
    if r.que in (VACIA, PARES):                                           # a, b, w = …, y no se guardan
        juntas = [c.nombre for c in otras if c.muerta and c.que == NUMERO and c.nombre in s.suyas][:4]
        yield from (("mete", x, ", ".join(van)) for van in (juntas, juntas[-1:] + juntas[:-1]) if len(juntas) > 1)
    if r.que in (LISTA, VACIA, SI, SIES, TABLA, TABLA_SIES, CUBOS, CUBOS_PARES, COLA, COLA_PARES, PARES, NUMERO):
        return
    if r.que == CONJUNTO:
        yield from (("mete", x, w) for w in ([*numeros, *en_ella, *dentro, *letras] if "string" not in r.tipo else _escoge(otras, s, TEXTO)[:3]))
    elif r.que == MAPA:
        for w in dict.fromkeys([*dentro[:2], *_escoge(otras, s, TEXTO)[:2], *letras, *numeros, *en_ella]) if "string," not in r.tipo else _escoge(otras, s, TEXTO)[:3]:
            yield from (("=", f"{x}[{w}]", i) for i in dict.fromkeys([*dentro[:2], *numeros[:3]]) if i != w)
            yield "+=", f"{x}[{w}]", "1"
        yield from de_otra
    elif r.que == TEXTO:
        yield from (("+=", x, w) for w in [*letras, *_escoge(otras, s, TEXTO)[:2]])


def _de_antes(r: Cosa, s: Sitio, de: Sequence[str]) -> Iterator[Orden]:
    """Lo que se calcula con las casillas de antes: sumas acumuladas, factoriales, caminos en una cuadrícula, saltos de dos en dos… `de`: de dónde salen los datos."""
    x, i = r.nombre, s.mueven[-1] if s.mueven else ""
    if r.que == LISTA and i:
        yield "+=", f"{x}[{i}]", f"{x}[{i} - 1]"
        for esta, antes in ((i, f"{i} - 1"), (f"{i} + 1", i)):
            yield from (("=", f"{x}[{esta}]", f"{x}[{antes}] {como} {w}") for w in de for como in "+^")
            yield from (("=", f"{x}[{esta}]", f"{x}[{antes}] * {esta} % {m}") for m in s.restos[:1])
        yield "=", f"{x}[{i}]", f"{x}[{i} - 1] + {x}[{i} - 2]"
    elif r.que == TABLA:
        i, j = s.mueven[-2:]
        yield from (("=", f"{x}[{i}][{j}]", w) for w in (f"{x}[{i} - 1][{j}] + {x}[{i}][{j} - 1]", f"{x}[{i} - 1][{j} - 1] + {x}[{i} - 1][{j}]", f"max({x}[{i} - 1][{j}], {x}[{i}][{j} - 1])",
                                                         f"{x}[{i} - 1][{x}[{i} - 1][{j}]]", f"{x}[{x}[{i}][{j} - 1]][{j} - 1]"))
        yield "=", f"{x}[{j}][{i}]", f"{x}[{x}[{j}][{i} - 1]][{i} - 1]"
        for w in de:
            yield "=", f"{x}[{i}][{j}]", f"{w}[{i}][{j}] + {x}[{i} - 1][{j}] + {x}[{i}][{j} - 1] - {x}[{i} - 1][{j} - 1]"
            yield "=", f"{x}[{i} + 1][{j} + 1]", f"{w}[{i}][{j}] + {x}[{i}][{j} + 1] + {x}[{i} + 1][{j}] - {x}[{i}][{j}]"


def por_si_acaso(s: Sitio) -> Iterator[Orden]:
    """Lo último: nada dice que falte, pero en otros sitios del programa se hace, y en este no."""
    numeros = [x for x in dict.fromkeys([*s.suyas, *s.mueven[::-1], *s.cerca]) if any(c.nombre == x and c.que == NUMERO for c in s.hay)][:4]
    leidas = [x for x in dict.fromkeys(s.suyas) if any(c.nombre == x and c.leida and c.que == NUMERO for c in s.hay)][:4]
    yield from (("resta", ", ".join(van), "") for van in dict.fromkeys([*zip(leidas, leidas[1:]), *((x,) for x in leidas)]))      # cin >> a >> b; a--, b--; y se cuenta desde 0
    for r in s.hay:
        x = r.nombre
        if r.const or r.muerta or r.quieta and r.que != COLA:
            continue
        if r.que == NUMERO and x not in s.suyas and (r.sube or x in s.si):      # en una rama se cuenta, y en la otra no; if (a[k + 1] > a[k]) k++;
            yield from ((como, x, "1") for como in (("+=", "-=") if x in s.si else ("+=",)))
        elif r.que == VACIA:
            yield from (("mete", x, w) for w in numeros[:3])
        elif r.que in (COLA, COLA_PARES):
            yield from (("saca", x, por) for por in ("", "delante"))
            yield "gira", x, ""                                           # el primero, al final: el corro
        elif r.que == TEXTO:
            yield from (("+=", x, c.nombre) for c in s.hay if c.que == LETRA and c.nombre in (*s.mueven, *s.suyas))
        elif r.que == TABLA and len(s.mueven) == 1:                       # un tramo de uno: dp[i][i] = a[i]
            yield from (("=", f"{x}[{i}][{i}]", w) for i in s.mueven for w in [*(f"{c.nombre}[{i}]" for c in s.hay if c.que == LISTA and not c.quieta), "1"][:3])
        elif r.que == MAPA:
            if not s.mueven and not s.cerca and x in s.suyas:             # veces[0] = 1, antes de empezar: el tramo que no quita nada
                yield "=", f"{x}[0]", "1"
            yield from (("+=", f"{x}[{i}]", "1") for i in numeros[:2])
        elif r.que == LISTA:
            yield from (("=", f"{x}[{a}]", b) for a, b in [*_parejas(s)[:3], *((a, b) for a in s.mueven[-1:] for b in s.cerca[:2] if {a, b} <= {*numeros})])      # cin >> i >> y; y a[i] se queda como estaba. O padre[v] = u
            yield from (("=" if x in s.si else "+=", f"{x}[{i}]", f"{x}[{i} - 1]") for i in s.mueven[-1:] if i in numeros)
            if r.sube:
                yield from (("+=", f"{x}[{i}]", "1") for i in numeros[:2])


def guardas(quien: Sequence[str], s: Sitio, limites: Sequence[Tuple[str, str]], o: str, esta: str) -> List[str]:
    """Por qué habría que saltarse esa casilla, v o (nx, ny): porque se sale, porque es un muro o porque ya se ha estado en ella. `limites`: cuánto mide la tabla. `o`: cómo se escribe eso, y `esta`:
    cómo se escribe que algo está en un conjunto."""
    donde, dos = "".join(f"[{x}]" for x in quien), len(quien) == 2
    fuera = [o.join((f"{quien[0]} < {k}", f"{quien[1]} < {k}", f"{quien[0]} >{'' if k else '='} {n}", f"{quien[1]} >{'' if k else '='} {m}")) for k in (0, 1) for n, m in limites] if dos else []
    muros = [f"{c.nombre}{donde} {como} {x}" for como in ("==", "!=") for c in s.hay if c.que in ((LABERINTO, TEXTOS) if dos else (TEXTO,)) for x in s.letras[:4]]
    vistas = [f"{c.nombre}{donde}" + (f" != {c.relleno}" if c.relleno else "") for c in s.hay if c.que in ((TABLA, TABLA_SIES) if dos else (LISTA, SIES))]
    vistas += [esta.format(c.nombre, quien[0]) for c in s.hay if c.que == CONJUNTO and not dos]
    return [*fuera, *vistas, *muros, *(f"{a}{o}{b}" for a in muros for b in vistas)][:50]


def hermanas(orden: str, hay: Sequence[Cosa]) -> List[str]:
    """Está x -= dx[d], y falta y -= dy[d]: la misma orden, con las variables que se llaman igual menos una letra, o que nacieron en la misma línea que ellas. Y si entran con 1, a lo mejor salen con -1."""
    suyas, van = [c for c in hay if _nombra(c.nombre, orden)], []         # type: List[Cosa], List[Tuple[int, Dict[str, str]]]
    for p in suyas:
        for q in hay:
            if q.nombre == p.nombre or q.que != p.que or q in suyas:
                continue
            letras = [(x, y) for x, y in zip(p.nombre, q.nombre) if x != y] if len(p.nombre) == len(q.nombre) else []
            otra = {p.nombre: q.nombre}
            if len(letras) == 1:
                otra.update({c.nombre: c.nombre.replace(*letras[0]) for c in suyas if any(z.nombre == c.nombre.replace(*letras[0]) for z in hay)})
            if len(letras) == 1 or q.linea == p.linea:
                van.append((int(q.linea != p.linea), otra))
    van += [(1, {**a, **b}) for k, (i, a) in enumerate(van) for j, b in van[k + 1:] if not i and not j and not a.keys() & b.keys()]      # i -= DF[d], y falta j -= DC[d]
    res = [re.sub(r"(?<![\w.'\"])[A-Za-z_]\w*", lambda m: otra.get(m[0], m[0]), orden) for _, otra in sorted(van, key=lambda r: r[0])]
    res = [y for x in res for y in (re.sub(r", ([-+]?)1(?=\s*[)}])", lambda m: ", 1" if m[1] == "-" else ", -1", x), x)]
    return [x for x in dict.fromkeys(res) if x != orden][:8]


def suelto(c: Cosa) -> bool:
    """¿Es para decirlo? Un lado = 8 vale siempre 8 porque es lo que mide algo; lo que se va a ir cambiando empieza en 0, en 1 o en infinito."""
    return c.muerta or c.quieta and not (c.que == NUMERO and re.fullmatch(r"\d{1,4}", c.empieza) is not None and int(c.empieza) > 1)


def pistas(cosas: Sequence[Cosa]) -> List[Tuple[int, str]]:
    """(línea, qué le pasa) de cada cabo suelto. No son fallos seguros, pero sí son verdad."""
    res = []
    for c in cosas:
        if c.que == FUNCION:
            res.append((c.linea, f"a {c.nombre} no la llama nadie"))
        elif c.vacio:
            res.append((c.vacio, f"dentro de este bucle se saca de {c.nombre}, y ahí no se mete nada"))
        elif c.quieta and c.que != PUNTERO:
            vacia = c.que in (VACIA, COLA, COLA_PARES, CONJUNTO, MAPA, PARES, CUBOS, CUBOS_PARES, TEXTO)
            res.append((c.linea, f"{c.nombre} vale siempre {c.empieza}: ninguna línea le da otro valor" if c.que in (NUMERO, SI, LETRA) and c.empieza
                        else f"en {c.nombre} nunca hay nada: ninguna línea le mete nada" if vacia and not c.empieza else f"{c.nombre} se queda siempre como al principio: ninguna línea le da otro valor"))
        elif c.muerta:
            res.append((c.linea, f"{c.nombre} se calcula, y luego no se usa"))
    return sorted(res)
