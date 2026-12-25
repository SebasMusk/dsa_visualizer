"""generador.py — de una entrada de ejemplo, un programa que escribe otras parecidas, pequeñas y al azar.

    4 3                from random import *
    1 2
    2 3        →       n = randint(2, 8)
    4 2                m = randint(1, 8)
                       print(n, m)
                       for _ in range(m):
                           print(*sample(range(1, n + 1), 2))

Con él, «Buscar un fallo» prueba un programa con cientos de entradas. Es una apuesta: quien lo usa ve el programa, lo que escribe, y lo
corrige si no es así. Ante la duda, se apuesta por lo que seguro que vale: si en el ejemplo todos los números van de 1 a n, irán de 1 a n.

Primero se parte el ejemplo en trozos (números sueltos, listas, filas iguales, textos) según lo que miden los números que ya se han leído;
después se escribe cada uno.
"""
from __future__ import annotations

import keyword
import re
from itertools import takewhile
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple

Fila = List[str]
GRANDE = 8                                     # lo más que mide algo: cuanto más pequeña la entrada, mejor se ve el fallo
NOMBRES = "n m k x y z p q r u v w a b c d e f g h".split()
OCUPADOS = {*keyword.kwlist, *"print range sorted zip min random randint choice sample uniform orden mapa letra fila aristas hijos padre lado i j".split()}
LINEAS, MUCHOS = 60, 40                        # las que puede ocupar un caso, si hay varios, y los trozos que puede tener
NO_SE = """from random import *

# No sé cómo son tus entradas: escribe aquí cómo se hace una. Por ejemplo, n y luego n números:
n = randint(1, 8)
print(n)
print(*[randint(1, 10) for _ in range(n)])
"""


class NoSeEntiende(Exception):
    """El ejemplo no se parece a una entrada con forma."""
_ENTERO, _DECIMAL = re.compile(r"[-+]?\d{1,18}"), re.compile(r"[-+]?\d*\.\d+")


def deduce(entrada: str, codigo: str = "") -> str:
    """El programa que hace entradas como esa. `codigo`: el que las lee, para llamar a las cosas igual."""
    from leetcode import lee

    if re.search(r"\bclass\s+Solution\b", codigo) and "main(" not in codigo:
        try:
            return _une(_de_clase(lee(entrada), codigo))
        except ValueError:
            pass
    filas = _con_textos([x.split() for x in entrada.split("\n") if x.strip()])
    if not filas:
        return NO_SE
    nombres = _leidos(codigo, len(filas[0]))
    if len(filas[0]) == 1 and filas[0][0].isdigit() and nombres and re.search(rf"\bstring\s[^;(]*\b{nombres[0]}\b|^\s*{nombres[0]}\s*=\s*input\(\)", codigo, re.M):
        filas[0] = [Texto(filas[0][0])]                                              # lo lee como texto
    try:
        return _une(_con_casos(filas, nombres, codigo) or _hasta_el_final(filas, nombres, codigo) or _Caso(nombres, codigo).lee(filas).escribe())
    except NoSeEntiende:
        return NO_SE


def _une(lineas: Sequence[str]) -> str:
    return "\n".join(["from random import *", "", *lineas]) + "\n"


def _leidos(codigo: str, k: int) -> List[str]:
    """Cómo llama el programa a los `k` primeros datos que lee, si son variables sueltas."""
    m = re.search(r"\bcin\s*((?:>>\s*\w+\s*)+)(?=[;)&,|])", codigo) or re.search(r"^\s*(\w+(?:\s*,\s*\w+)*)\s*=\s*(?:map\(|int\(|input\(|\[?int)", codigo, re.M)
    van = re.findall(r"\w+", m.group(1)) if m else []
    return van if len(van) == k == len(set(van)) and all(len(x) < 9 for x in van) and not OCUPADOS & set(van) else []


# ── Mirar ────────────────────────────────────────────────────────────────────
class Texto(str):
    """Unas cifras que no son un número: 001011."""


def _con_textos(filas: List[Fila]) -> List[Fila]:
    """Marca las filas de cifras que son un texto: si alguna de las que van juntas empieza por 0, si son de ceros y unos, o si no caben en un número."""
    res, i = [], 0
    while i < len(filas):
        k = i
        while k < len(filas) and len(filas[k]) == 1 and filas[k][0].isdigit() and len(filas[k][0]) == len(filas[i][0]):
            k += 1
        van = [f[0] for f in filas[i:k]]
        if van and len(van[0]) > 1 and (len(van[0]) > 18 or any(x[0] == "0" for x in van) or len(van) > 1 and len(van[0]) > 2 and set("".join(van)) <= {"0", "1"}):
            res += [[Texto(x)] for x in van]
        else:
            res += filas[i:max(k, i + 1)]
        i = max(k, i + 1)
    return res


def _es(x: str) -> str:
    """Qué es un dato: un número entero (i), con decimales (f) o un texto (s)."""
    return "s" if isinstance(x, Texto) else "i" if _ENTERO.fullmatch(x) else "f" if _DECIMAL.fullmatch(x) else "s"


def _enteros(f: Sequence[str]) -> bool:
    return all(_es(x) == "i" for x in f)


def _iguales(filas: Sequence[Fila]) -> bool:
    """¿Tienen todas la misma forma?"""
    return len({"".join(map(_es, f)) for f in filas}) == 1


def _llevan_su_largo(filas: Sequence[Fila], hasta: int = 4) -> bool:
    """«3 6 8 9»: lo primero dice cuántos vienen detrás. Si ninguno pasa de 3 podrían ser órdenes: «1 5», «2 3 7»."""
    return all(_enteros(f) and int(f[0]) == len(f) - 1 for f in filas) and max(len(f) for f in filas) > hasta


def _ordenes(filas: Sequence[Fila], solas: bool) -> Optional[Dict[str, List[Fila]]]:
    """Si lo primero de cada fila es una orden, las filas de cada una: {"1": [["1", "3", "5"]], "2": [["2", "4"]]}. O traen más o menos
    datos según cuál sea, o son «?», «!»…, o 1, 2… detrás de otra cosa (`solas`: si no, «1 2 7» puede ser una arista)."""
    por: Dict[str, List[Fila]] = {}
    for f in filas:
        por.setdefault(f[0], []).append(f)
    if not 1 < len(por) <= 6 or len(filas) < 3 or max(map(len, filas)) > 6 or not all(map(_iguales, por.values())):
        return None
    pocas = len(filas[0]) > 2 and (not any(map(_enteros, [[x] for x in por])) or set(por) <= set("123") and not solas)
    return por if (pocas or not _iguales(filas)) and (len(por) < len(filas) or not _enteros(por)) else None


def _pares(filas: Sequence[Fila]) -> List[Tuple[int, int]]:
    """Los dos primeros números de cada fila; nada, si no los tienen o no son todas iguales."""
    return [(int(f[0]), int(f[1])) for f in filas] if filas and _iguales(filas) and len(filas[0]) > 1 and _enteros(filas[0][:2]) else []


def _es_arbol(aristas: Sequence[Tuple[int, int]], n: int) -> bool:
    padre = list(range(n + 1))

    def raiz(u: int) -> int:
        while padre[u] != u:
            u = padre[u]
        return u

    for a, b in aristas:
        if not (1 <= a <= n and 1 <= b <= n) or raiz(a) == raiz(b):
            return False
        padre[raiz(a)] = raiz(b)
    return len(aristas) == n - 1


class Vista(NamedTuple):
    """Un trozo en uno de los casos: sus filas, y lo que valía allí cada número suelto."""
    filas: List[Fila]
    vale: Dict[str, int]


class Trozo:
    def __init__(self, clase: str, filas: List[Fila], vale: Dict[str, int], cuantas: str = "", largo: str = "", nombres: Sequence[str] = (),
                 aparte: bool = False) -> None:
        self.clase, self.cuantas, self.largo, self.nombres, self.aparte = clase, cuantas, largo, list(nombres), aparte      # aparte: el largo va en su propia línea
        self.vistas, self.muestra = [Vista(filas, dict(vale))], filas[0] if filas else []
        self.llega = ""                        # el número suelto que dice hasta dónde llegan los suyos: la n de un grafo
        self.segundo = ""                      # y los de las columnas segunda y cuarta, si es otro: «fila columna»

    @property
    def filas(self) -> List[Fila]:
        return [f for v in self.vistas for f in v.filas]


def _mide(que: str, vale: Dict[str, int]) -> int:
    """«n», «n - 1», «2 * n» con esos valores."""
    if que.isdigit():
        return int(que)
    n, k = re.search(r"[a-zA-Z_]\w*", que).group(), re.search(r"\b\d+", que)
    return vale[n] if not k else vale[n] - int(k.group()) if "-" in que else vale[n] + int(k.group()) if "+" in que else vale[n] * int(k.group())


class _Caso:
    """Una entrada, o uno de sus casos: los trozos que tiene, en orden."""

    def __init__(self, nombres: Sequence[str] = (), codigo: str = "") -> None:
        self.quedan = [*nombres, *(x for x in NOMBRES if x not in nombres)]
        self.codigo, self.trozos, self.escondidos = codigo, [], set()
        self.vale: Dict[str, int] = {}
        self.cuenta: List[str] = []            # los que ya han dicho cuántas filas hay de algo
        self.minimo: Dict[str, int] = {}
        self.primeros: set = set()             # los que empiezan una fila: la n de un árbol, por ejemplo
        self.miden: set = set()                # los que miden algo: serán pequeños
        self.topes: List[str] = []             # los que dicen hasta dónde llegan otros números
        self.cuantas_caben: Dict[str, str] = {}      # aristas en un grafo de n vértices: {"m": "n * (n - 1) // 2"}

    # ── Partir en trozos ─────────────────────────────────────────────────────
    def lee(self, filas: List[Fila]) -> "_Caso":
        i = 0
        while i < len(filas):
            t = self.siguiente(filas[i:])
            self.trozos.append(t)
            if len(self.trozos) > MUCHOS:
                raise NoSeEntiende
            if t.cuantas:
                self.cuenta.append(t.cuantas)
            i += len(t.filas) * (1 + t.aparte)
        return self

    def siguiente(self, filas: List[Fila]) -> Trozo:
        f, van = filas[0], [(n, v) for n, v in self.vale.items() if n not in self.escondidos]
        seguidas = sum(1 for _ in takewhile(lambda x: _iguales([f, x]), filas))
        for n, v in van:
            if n in self.primeros and v > 2 and self.hay_arbol(filas, n, seguidas):
                return self.trozo("árbol", filas[:v - 1], cuantas=f"{n} - 1")
        lista = self.largo(len(f), 2) if len(f) > 1 and seguidas == 1 else None
        if lista in self.vale and (self.vale[lista] != len(filas) or len(filas) - 1 in self.vale.values() or _es_arbol(_pares(filas[1:]), len(f))):
            return self.trozo("lista", [f], largo=lista)
        for n, v in reversed(van):
            if 1 < v <= len(filas) and _llevan_su_largo(filas[:v]):
                return self.trozo("con su largo", filas[:v], cuantas=n)
            if 1 < v <= len(filas) // 2 and all(len(x) == 1 and x[0] == str(len(y)) and _enteros(y) for x, y in zip(filas[:2 * v:2], filas[1:2 * v:2])):
                return self.trozo("con su largo", [x + y for x, y in zip(filas[:2 * v:2], filas[1:2 * v:2])], cuantas=n, aparte=True)
        for n, v in reversed(van):
            if v == len(filas) and _ordenes(filas, solas=len(self.trozos) < 2 and (len(filas) < 5 or "3" in {x[0] for x in filas} or not re.search(r"==\s*[12]\b", self.codigo))):
                return self.trozo("órdenes", filas, cuantas=n)
            if v == len(filas) > 1 and len(set(map(len, filas))) > 1 and _llevan_su_largo(filas, 2):
                return self.trozo("con su largo", filas, cuantas=n)
        if seguidas > 1:
            k, cuantas = self.cuantas(seguidas, f)
            if len(f) == 1 and f[0] == str(seguidas - 1) and k != seguidas:                 # «4», y luego cuatro números
                k, cuantas = 0, ""
            if cuantas:
                largo = self.columnas(filas[:k], cuantas)
                if largo and self.vale.get(cuantas) == k:
                    cuantas = next(n for n, v in van if v == k)
                return self.trozo("tabla", filas[:k], cuantas=cuantas, largo=largo)
            if len(f) == 1 and _es(f[0]) == "s" and len({len(x[0]) for x in filas[:seguidas]}) == 1 < len(f[0]) and not self.largo(len(f[0]), 0):      # un mapa del que no se dice lo que mide
                n = self.escondido(seguidas)
                return self.trozo("tabla", filas[:seguidas], cuantas=n, largo=n if len(f[0]) == seguidas else self.escondido(len(f[0])))
        if seguidas > 1 and not van and len(f) > 2 and _iguales([[x] for x in f]) and ("0" in f or not {str(seguidas - 1), str(len(filas[1]))} & set(f)):      # un tablero que siempre mide lo mismo
            return self.trozo("tabla", filas[:seguidas], cuantas=str(seguidas), largo=str(len(f)))
        if f[0].isdigit() and len(f) == 1 and (isinstance(f[0], Texto) or van and van[-1][1] == len(f[0]) > 2):      # «6» y «120201»
            return self.trozo("texto", [f], largo=self.largo(len(f[0]), 0) or self.escondido(len(f[0])))
        largo = self.largo(len(f), 2) if len(f) > 1 or [v for _, v in van] == [1] else None
        if largo:
            return self.trozo("lista", [f], largo=largo)
        if len(f) > 1 and any(v == 1 for _, v in van) and seguidas == 1 and self.trozos[-1].clase != "tabla":
            return self.trozo("tabla", [f], cuantas=next(n for n, v in reversed(van) if v == 1))
        if len(f) > 3 and _llevan_su_largo([f]):
            return self.trozo("lista", [f], largo="*" + self.escondido(int(f[0])))
        if len(f) <= 4 and _enteros(f) and (seguidas < 7 or self.dice_cuantas(f, len(filas) - 1) or self.dice_cuantas(f, seguidas - 1)):
            nombres = [self.nombre() for _ in f]
            self.vale.update(zip(nombres, map(int, f)))
            self.primeros.add(nombres[0])
            return self.trozo("sueltos", [f], nombres=nombres)
        if len(f) == 1 and _es(f[0]) == "s":
            if len(set(map(_clase_de, f[0]))) > 1 and re.search(r"\d", f[0]):          # «3+2*4», «3[a2[c]]»: no vale cualquiera
                return self.trozo("igual", [f])
            return self.trozo("texto", [f], largo=self.largo(len(f[0]), 0) or self.escondido(len(f[0])))
        if seguidas > 2:                                                  # tantas como quieran, hasta el final
            return self.trozo("tabla", filas[:seguidas], cuantas="randint(1, 5)")
        if len(f) > (4 if _enteros(f[:1]) else 2) and _iguales([[x] for x in f]):
            return self.trozo("lista", [f], largo=str(len(f)) if re.search(rf"\b{len(f)}\b", self.codigo) else self.escondido(len(f)))
        return self.trozo("tabla" if len(f) <= 4 else "igual", [f])

    @staticmethod
    def dice_cuantas(f: Fila, k: int) -> bool:
        """¿Salen `k` filas de los números de esta, de uno solo o sumando dos? Un árbol tiene una arista menos que vértices."""
        v = [int(x) for x in f]
        return any(a + b - c == k for i, a in enumerate(v) for b in (0, *v[i + 1:]) for c in (0, 1))

    def hay_arbol(self, filas: List[Fila], n: str, seguidas: int) -> bool:
        """¿Son las primeras las n - 1 aristas de un árbol? Si detrás vienen más filas iguales, alguien tiene que decir cuántas."""
        v, otros = self.vale[n], [w for m, w in self.vale.items() if m != n]
        if seguidas < v - 1 or not _es_arbol(_pares(filas[:v - 1]), v):
            return False
        if seguidas == v - 1:                                             # o son las m de un grafo, que también las mide otro
            return v - 1 not in otros or len(filas) == 2 * v - 2
        return bool({seguidas - v + 1, len(filas) - v + 1} & set(otros)) or seguidas == 2 * v - 2 not in otros and _es_arbol(_pares(filas[v - 1:2 * v - 2]), v)

    def trozo(self, clase: str, filas: List[Fila], **mas: Any) -> Trozo:
        return Trozo(clase, filas, self.vale, **mas)

    def nombre(self) -> str:
        return self.quedan.pop(0) if self.quedan else f"x{len(self.vale)}"

    def escondido(self, k: int) -> str:
        """Un largo que no se lee: el de un texto, por ejemplo."""
        n = next(x for x in [*NOMBRES, *(f"n{i}" for i in range(99))] if x not in self.vale)
        self.quedan = [x for x in self.quedan if x != n]
        self.vale[n] = k
        self.escondidos.add(n)
        return n

    def cuantas(self, seguidas: int, f: Fila) -> Tuple[int, str]:
        """De esas filas iguales, cuántas van juntas y quién lo dice: las m aristas, y luego las q preguntas."""
        van, texto = [(n, v) for n, v in self.vale.items() if n not in self.escondidos], len(f) == 1 and _es(f[0]) == "s"
        if not texto:                                                     # en «n m k», las aristas son m; y si las hay, las preguntas k
            van = sorted(van, key=lambda x: (x[0] in self.cuenta, x != van[min(1, len(van) - 1)], -van.index(x)))
        for n, v in van:
            if v == seguidas:
                return v, n
        juntas = [(a, b) for a in van for b in van if list(self.vale).index(a[0]) < list(self.vale).index(b[0]) and 0 < a[1] and 0 < b[1] and a[1] + b[1] == seguidas]
        if juntas:                                                        # primero las del que se lee antes; la n de «n m k» no suele contar filas
            (n, v), _ = min(juntas, key=lambda x: (x[0][0] in self.cuenta, len(van) > 2 and x[0][0] == next(iter(self.vale))))
            return v, n
        for n, v in van:
            if v - 1 == seguidas and (len(f) < 3 or len(f) not in self.vale.values()):      # si no, son dos listas de n
                return v - 1, f"{n} - 1"
        if texto and len(self.trozos[-1].nombres if self.trozos else ()) == 1 and van[-1][1] == seguidas - 1:      # n palabras, y una más
            return seguidas - 1, van[-1][0]
        for n, v in van:
            if 1 < v < seguidas and seguidas % v == 0 and (texto or len(f) == v):      # dos matrices seguidas
                return v, n
        return 0, ""

    def columnas(self, filas: List[Fila], cuantas: str) -> str:
        """Quién dice cuántas columnas hay, si es una matriz o un laberinto: n filas, y m columnas o n."""
        van, k = list(self.vale), len(filas[0])
        if k == 1:
            ancho = len(filas[0][0]) if _es(filas[0][0]) == "s" and len({len(f[0]) for f in filas}) == 1 else 0
            return next((n for n in van if n != cuantas and self.vale[n] == ancho), "") or self.largo(ancho, 0) or ""
        if k < 3 or not van or self.vale[van[0]] != len(filas) or not _iguales([[x] for x in filas[0]]) or self.lee_juntos(k):
            return ""
        if k == 3 and len(van) > 1 and self.vale[van[1]] == len(filas) and all(a != b and 1 <= min(a, b) and max(a, b) <= len(filas) for a, b in _pares(filas)):
            return ""                                                     # «3 3» y «1 2 9»: parecen aristas con su peso
        return next((n for n in reversed(van[:2]) if self.vale[n] == k), "") or next((f"{n} + 1" for n in reversed(van[:2]) if self.vale[n] + 1 == k > 3), "")

    def lee_juntos(self, k: int) -> bool:
        """¿Lee el programa k datos de una vez? «cin >> x1 >> y1 >> x2 >> y2» son cuatro cosas, no una fila de una matriz."""
        return any(x.count(">>") == k for x in re.findall(r"\bcin\b[^;]*;", self.codigo)) or \
            any(x.count(",") == k - 1 for x in re.findall(r"^\s*(\w+(?:\s*,\s*\w+)+)\s*=\s*(?:map|input|\[|\()", self.codigo, re.M)) or \
            any(x.count(",") == k - 1 for x in re.findall(r"\bfor\s+(\w+(?:\s*,\s*\w+)+)\s+in\b", self.codigo))

    def largo(self, k: int, desde: int) -> Optional[str]:
        """Qué mide `k`: un número ya leído o, si es de `desde` en adelante (0, nunca), uno menos, uno más o el doble. Mejor uno que aún no mida nada."""
        van = [(n, v) for n, v in self.vale.items() if n not in self.escondidos]
        sola = self.trozos and len(self.trozos[-1].nombres) == 1
        usados = {t.largo for t in self.trozos} | set(self.cuenta)
        hay = [n for n, v in van if v == k]
        if hay:
            return next((n for n in hay if n not in usados), hay[0])
        for cuenta, que in ((k + 1, "{} - 1"), (k - 1, "{} + 1"), (k / 2, "2 * {}"), (k + 2, "{} - 2")):
            for n, v in van:
                if desde and v == cuenta and k >= max(desde, 3 if "- 1" in que else 4) and ("- 1" in que or sola):
                    return que.format(n)
        return None

    # ── Leer otro caso con los mismos trozos ─────────────────────────────────
    def sigue(self, filas: List[Fila], i: int) -> Optional[int]:
        """Lee desde la fila `i` otro caso como este: dónde acaba, o None si no es como este."""
        vale: Dict[str, int] = {}
        for t in self.trozos:
            if t.cuantas in self.escondidos or t.clase == "igual":
                return None
            k = (_mide(t.cuantas, vale) if t.cuantas and "(" not in t.cuantas else 1) * (1 + t.aparte)
            van = filas[i:i + k]
            if len(van) < k or k < 0:
                return None
            if t.clase == "sueltos":
                if len(van[0]) != len(t.nombres) or not _enteros(van[0]):
                    return None
                vale.update(zip(t.nombres, map(int, van[0])))
            elif t.clase == "texto":
                if len(van[0]) != 1:
                    return None
                if t.largo in self.escondidos:
                    vale[t.largo] = len(van[0][0])
                if len(van[0][0]) != _mide(t.largo, vale):
                    return None
            elif t.clase == "lista":
                largo = int(t.largo) if t.largo.isdigit() else _mide(t.largo, vale) if t.largo.strip("*") not in self.escondidos else len(van[0])
                if len(van[0]) != largo or not _iguales([[x] for x in van[0] + t.muestra]):
                    return None
                vale.setdefault(t.largo.strip("*"), largo)
            elif t.clase == "con su largo":
                if t.aparte:
                    van = [x + y for x, y in zip(van[::2], van[1::2])]
                if not all(_enteros(f) and int(f[0]) == len(f) - 1 for f in van):
                    return None
            elif t.clase == "árbol" and not _es_arbol(_pares(van), k + 1):
                return None
            elif t.clase != "órdenes" and k:
                ancho = _mide(t.largo, vale) if t.largo else 0
                if not _iguales(van) or (any(len(f[0]) != ancho for f in van) if t.largo and len(t.muestra) == 1 else len(van[0]) != (ancho or len(t.muestra))):
                    return None
            t.vistas.append(Vista(van, dict(vale)))
            i += k
        return i

    @property
    def se_explica(self) -> bool:
        """¿Hay algo que mida lo que dicen los números de antes?"""
        return self.trozos[0].clase in ("sueltos", "texto") and any(t.clase not in ("sueltos", "igual") and "(" not in t.cuantas and (t.cuantas or t.largo and t.largo not in self.escondidos) for t in self.trozos)

    # ── Escribir ─────────────────────────────────────────────────────────────
    def escribe(self) -> List[str]:
        """El programa, después de decidir qué números miden algo (los que serán pequeños) y hasta dónde llega cada columna."""
        nombre = lambda que: re.sub(r"\W|\b\d+\b", "", que)      # noqa: E731
        orden = list(self.vale)
        self.miden = {nombre(x) for t in self.trozos for x in (t.cuantas, t.largo) if x and "(" not in x} & set(orden)
        self.topes = [n for n in orden if n in self.miden]
        for i, t in enumerate(self.trozos):
            for x in (t.cuantas, t.largo):
                if re.search(r"- \d$", x):
                    self.minimo[nombre(x)] = 1 + int(x[-1])
            if t.clase not in ("tabla", "órdenes", "con su largo") or t.largo or t.cuantas not in self.vale or max(map(len, t.filas)) < 2:
                continue
            # en un grafo, n no dice cuántas filas hay, pero sí hasta dónde llegan los vértices. Casi siempre se lee antes que m
            k = orden.index(t.cuantas)
            if t.clase == "con su largo":
                van = [[([int(x) for f in v.filas for x in f[1:]] or [1], v.vale) for v in t.vistas]]
            else:
                van = [x for c in range(t.clase == "órdenes" and len(t.filas[0]) > 1, len(t.filas[0])) for x in [self.columna(t, c)] if x][:2 if t.clase == "tabla" else 1]
            n = next((n for n in orden[:k] + orden[k + 1:] if n not in self.escondidos | set(self.cuenta) and van and all(self.tope(x, [n]) for x in van)), None)
            if n:
                self.miden.add(n)
                self.topes = [m for m in orden if m in self.topes or m == n]
                t.llega = n
            mapa = next((x for x in self.trozos[:i] if x.clase == "tabla" and x.largo and x.largo != x.cuantas), None)
            m = mapa.largo if mapa else orden[1] if n and k == 2 and orden[1] not in self.miden else ""      # «n m k»: k parejas, uno de los n y uno de los m
            if m and t.clase == "tabla" and self.tope(self.columna(t, 1), [m]):
                t.segundo = m
                self.miden.add(m)
            elif n in orden[:k] and t.clase == "tabla" and all(x.clase == "sueltos" for x in self.trozos[:i]):
                self.es_grafo(t, n)
        cuerpos = [None if t.clase == "sueltos" else self.uno(t) for t in self.trozos]      # antes que los sueltos: dicen lo menos que puede valer cada uno
        res: List[str] = []
        for t, c in zip(self.trozos, cuerpos):
            for n in (t.cuantas, t.largo.strip("*")):
                if n in self.escondidos and n not in [x.split(" = ")[0] for x in res]:
                    res.append(f"{n} = randint({self.minimo.get(n, 1)}, {GRANDE})")
            res += self.sueltos(t) if c is None else c
        return res

    def es_grafo(self, t: Trozo, n: str) -> None:
        """Si ninguna arista se repite en el ejemplo, tampoco aquí: y entonces no puede haber más de las que caben."""
        casos = [_pares(v.filas) for v in t.vistas]
        if any(a == b for v in casos for a, b in v) or any(len(set(v)) < len(v) for v in casos):
            return
        ida_y_vuelta = any(len({tuple(sorted(x)) for x in v}) < len(v) for v in casos)
        self.cuantas_caben[t.cuantas] = f"{n} * ({n} - 1)" + ("" if ida_y_vuelta else " // 2")

    def sueltos(self, t: Trozo) -> List[str]:
        """Los que miden algo, pequeños; los demás, como en el ejemplo, sin pasarse."""
        res, solo, orden = [], len(self.trozos) == 1, list(self.vale)
        antes: Tuple[Optional[str], int] = (None, 0)
        for c, n in enumerate(t.nombres):
            valores = self.columna(t, c)
            v = [x for xs, _ in valores for x in xs]
            tope = self.tope(valores, [m for m in orden[:orden.index(n)] if m in self.topes and m not in self.escondidos])
            if n in self.miden:
                caben = self.cuantas_caben.get(n)
                res.append(f"{n} = randint({self.minimo.get(n, 1)}, {f'min({GRANDE}, {caben})' if caben else GRANDE})")
            elif tope:                                         # «n a b», con a <= b <= n: un tramo
                desde = t.nombres[c - 1] if antes[0] == tope and all(int(f[c - 1]) <= int(f[c]) for f in t.filas) else "1"
                res.append(f"{n} = randint({desde}, {tope})")
            else:
                hasta = max(6 if solo else 10, min(100 if solo else 20, 2 * max(v)))
                res.append(f"{n} = randint({-hasta if min(v) < 0 else 0 if min(v) == 0 else 1}, {hasta})")
            antes = (None if n in self.miden else tope, c)
        return [*res, f"print({', '.join(t.nombres)})"]

    @staticmethod
    def columna(t: Trozo, c: int) -> List[Tuple[List[int], Dict[str, int]]]:
        """Los números de una columna, con lo que valían los sueltos en cada caso. Nada, si no son números enteros."""
        if not all(len(f) > c and _es(f[c]) == "i" for f in t.filas):
            return []
        return [([int(f[c]) for f in v.filas], v.vale) for v in t.vistas if v.filas]

    def tope(self, valores: Sequence[Tuple[List[int], Dict[str, int]]], entre: Optional[Sequence[str]] = None, desde: int = 1) -> Optional[str]:
        """El primer número suelto al que nunca pasan esos: si van de 1 a n, «n»."""
        if not valores:
            return None
        return next((n for n in (self.topes if entre is None else entre) if all(n in vale and desde <= min(v) and max(v) <= vale[n] for v, vale in valores)
                     and any(vale[n] > 1 for _, vale in valores)), None)

    def rango(self, t: Trozo, c: int) -> Tuple[str, str, bool]:
        """Entre qué dos números va una columna, y si el segundo es uno de los leídos."""
        valores = self.columna(t, c)
        v = [x for xs, _ in valores for x in xs]
        if set(v) <= {0, 1} and len(v) > 2 and 0 in v:
            return "0", "1", False
        otros = self.topes if self.vale_su_cuenta(t) else [n for n in self.topes if n != t.cuantas]
        n = c % 2 and t.segundo or t.llega and self.tope(valores, [t.llega]) or self.tope(valores, otros)
        if n:
            return "1", n, True
        n = self.tope(valores, otros, desde=0)
        if n:                                                  # contando desde 0
            return "0", n if any(max(x) == vale[n] for x, vale in valores) else f"{n} - 1", True
        hasta = 100 if t.clase == "tabla" and len(t.muestra) == 1 and max(v) > 90 else 10              # preguntas de un número cada una: que haya de todo
        return (f"-{hasta}" if min(v) < 0 else "0" if min(v) == 0 else "1"), str(hasta), False

    def vale_su_cuenta(self, t: Trozo) -> bool:
        """¿Pueden ser números de fila los de una tabla? «A quién apunta cada uno» sí; «peso y valor», aunque alguno sea pequeño, no."""
        if t.clase != "tabla" or t.largo or t.cuantas not in self.vale:
            return t.clase != "órdenes"
        return len(t.muestra) < 3 and all(self.tope(self.columna(t, c), [t.cuantas], desde=0) for c in range(len(t.muestra)))

    def dato(self, t: Trozo, c: int) -> str:
        """Algo al azar como lo de la columna `c`."""
        van = [f[c] for f in t.filas]
        if _enteros(van):
            a, b, _ = self.rango(t, c)
            return f"randint({a}, {b})"
        if all(_es(x) != "s" for x in van):
            return "round(uniform(0, 10), 2)"
        numeros, van = [x for x in van if _es(x) == "i"], sorted(set(van))
        if len(numeros) > len(t.filas) / 2 and len(van) == len(set(numeros)) + 1:      # números, y algún «-» donde no hay
            return f'randint(1, 10) if random() < 0.8 else {next(_entre_comillas(x) for x in van if _es(x) != "i")}'
        if len(van) <= 4 and (len(t.filas) > len(van) or all(len(x) == 1 for x in van)):
            return f"choice([{', '.join(map(_entre_comillas, van))}])"
        return f'"".join(choice({self.letras(van)}) for _ in range(randint(1, 5)))'

    def letras(self, textos: Sequence[str]) -> str:
        """Si hay otro texto con todas esas letras, las suyas: lo que se busca y donde se busca."""
        otros = [f[0] for t in self.trozos if t.clase == "texto" for f in t.filas]
        return _letras([*textos, *otros] if set("".join(textos)) <= set("".join(otros)) else textos)

    def uno(self, t: Trozo) -> List[str]:
        """Las líneas que escriben un trozo."""
        if t.clase == "igual":
            return [f"print({_entre_comillas(' '.join(f))})  # esto no lo sé cambiar: queda como estaba" for f in t.filas]
        if t.clase == "texto":
            return [f'print("".join(choice({self.letras([f[0] for f in t.filas])}) for _ in range({t.largo})))']
        if t.clase == "lista":
            con, largo = t.largo.startswith("*"), t.largo.strip("*")
            return [f"print({largo + ', ' if con else ''}*{self.lista(t, largo, [f[con:] for f in t.filas])})"]
        if t.clase == "árbol":
            n = t.cuantas.split()[0]
            resto = "".join(", " + self.dato(t, c) for c in range(2, len(t.filas[0])))
            return [f"orden = sample(range(1, {n} + 1), {n})", f"for i in range(1, {n}):", f"    print(orden[i], orden[randint(0, i - 1)]{resto})"]
        cab = f"for _ in range({t.cuantas}):"
        if t.clase == "con su largo":
            n = self.tope([([int(x) for f in v.filas for x in f[1:]] or [1], v.vale) for v in t.vistas])
            cero = 0 if any(len(f) == 1 for f in t.filas) else 1
            distintos = n and all(len(set(f[1:])) == len(f) - 1 for f in t.filas)
            van = f"*sample(range(1, {n} + 1), j)" if distintos else f"*[randint(1, {n or 10}) for _ in range(j)]"
            return [cab, f"    j = randint({cero}, {n if distintos else 5})", *(["    print(j)", f"    print({van})"] if t.aparte else [f"    print(j, {van})"])]
        if t.clase == "órdenes":
            por = _ordenes(t.filas, False) or {f[0]: [g for g in t.filas if g[0] == f[0]] for f in t.filas}
            cual, cuerpos = f"choice([{', '.join(map(_entre_comillas, sorted(por)))}])", []
            for x in sorted(por):
                suyo = Trozo("órdenes", [], {}, cuantas=t.cuantas)
                suyo.vistas = [Vista([f[1:] for f in v.filas if f[0] == x], v.vale) for v in t.vistas]
                suyo.llega = t.llega
                cuerpos.append(self.fila(suyo) if len(por[x][0]) > 1 else ["print()"])
            if all(c == cuerpos[0] for c in cuerpos):
                return [cab, *("    " + v.replace("print(", f"print({cual}, ") for v in cuerpos[0])]
            res = [cab, f"    orden = {cual}"]
            for i, (x, c) in enumerate(zip(sorted(por), cuerpos)):
                res += [f"    {'elif' if i else 'if'} orden == {_entre_comillas(x)}:", *("        " + v.replace("print()", "print(orden)").replace("print(", "print(orden, ", v != "print()") for v in c)]
            return res
        if t.largo and len(t.filas[0]) == 1:
            return self.laberinto(t)
        if t.largo:                                            # una matriz
            todas = Trozo("lista", [], {})
            todas.vistas = [Vista([[x] for f in v.filas for x in f], v.vale) for v in t.vistas]
            if all(sorted(map(int, f)) == list(range(1, len(f) + 1)) for f in t.filas if _enteros(f)):
                return [cab, f"    print(*sample(range(1, {t.largo} + 1), {t.largo}))"]
            return [cab, f"    print(*[{self.dato(todas, 0)} for _ in range({t.largo})])"]
        if len(t.filas[0]) == 1 and _enteros([f[0] for f in t.filas]) and t.cuantas in self.vale:
            seguida = self.seguida(t, [[f[0] for f in v.filas] for v in t.vistas], t.cuantas)
            if seguida:                                        # una lista, con cada número en su línea
                return [f"for x in {seguida}:", "    print(x)"]
        if t.cuantas in self.cuantas_caben:
            return self.grafo(t)
        if len(t.filas[0]) == 2 and t.cuantas in self.vale and self.son_hijos(t):
            return self.hijos(t)
        cuerpo = self.fila(t)
        return [cab, *("    " + x for x in cuerpo)] if t.cuantas else cuerpo

    def grafo(self, t: Trozo) -> List[str]:
        """Aristas sin repetir, y sin ninguna de un vértice a sí mismo."""
        caben = self.cuantas_caben[t.cuantas]
        n = caben.split()[0]
        self.minimo[n] = max(2, self.minimo.get(n, 1))
        u, v = [x for x in ("u", "v", "a", "b", "i", "j") if x not in self.vale][:2]
        todas = f"[({u}, {v}) for {v} in range(1, {n} + 1) for {u} in range(1, {v})]" if caben.endswith("// 2") else f"[({u}, {v}) for {u} in range(1, {n} + 1) for {v} in range(1, {n} + 1) if {u} != {v}]"
        crece, resto = all(a < b for a, b in _pares(t.filas)), "".join(", " + self.dato(t, c) for c in range(2, len(t.filas[0])))
        return [f"aristas = {todas}", f"for {u}, {v} in sample(aristas, {t.cuantas}):", f"    print({f'{u}, {v}' if crece or not caben.endswith('// 2') else f'*sample([{u}, {v}], 2)'}{resto})"]

    @staticmethod
    def son_hijos(t: Trozo) -> Optional[Tuple[int, int]]:
        """El hijo izquierdo y el derecho de cada nodo de un árbol binario: (la raíz, lo que se pone si no hay)."""
        for raiz, nadie in ((1, 0), (1, -1), (0, -1)):
            if all(len(v.filas) > 2 and sorted(int(x) for f in v.filas for x in f if _es(x) == "i" and int(x) != nadie) == list(range(raiz + 1, raiz + len(v.filas))) for v in t.vistas):
                return raiz, nadie
        return None

    def hijos(self, t: Trozo) -> List[str]:
        (raiz, nadie), n = self.son_hijos(t), t.cuantas
        hasta = f"{n} + 1" if raiz else n
        return [f"hijos = [[{nadie}, {nadie}] for _ in range({hasta})]", f"for u in range({raiz + 1}, {hasta}):",
                f"    padre, lado = choice([(p, i) for p in range({raiz}, u) for i in (0, 1) if hijos[p][i] == {nadie}])", "    hijos[padre][lado] = u",
                f"for u in range({raiz}, {hasta}):", "    print(*hijos[u])"]

    def fila(self, t: Trozo) -> List[str]:
        """Una fila cualquiera de una tabla: si de un número al siguiente nunca se baja, así salen."""
        k = len(t.filas[0])
        ent = [_enteros([f[c] for f in t.filas]) for c in range(k)]
        ran = [self.rango(t, c) if ent[c] else ("", "", False) for c in range(k)]
        crece = lambda a, b: ent[a] and ent[b] and all(int(f[a]) <= int(f[b]) for f in t.filas)      # noqa: E731
        if k == 4 and all(ent) and crece(0, 2) and crece(1, 3) and ran[0][2] == ran[1][2]:             # las dos esquinas de un rectángulo
            (a, b, _), (c, d, _) = ran[2] if ran[2][2] or not ran[0][2] else ran[0], ran[3] if ran[3][2] or not ran[1][2] else ran[1]
            return [f"a, c = sorted([randint({a}, {b}) for _ in range(2)])", f"b, d = sorted([randint({c}, {d}) for _ in range(2)])", "print(a, b, c, d)"]
        van, c = [], 0
        while c < k:
            if c + 1 < k and ent[c] and ent[c + 1] and (ran[c][2] and ran[c + 1][2] or crece(c, c + 1) and len(t.filas) > 1) and c < 2 and k < 5:
                ultimo = self.par(t, ran, c, crece(c, c + 1))
                if ultimo:
                    van.append(ultimo)
                    c += 2
                    continue
            van.append(self.dato(t, c))
            c += 1
        return [f"print({', '.join(van)})"]

    def par(self, t: Trozo, ran: Sequence[Tuple[str, str, bool]], c: int, crece: bool) -> Optional[str]:
        """Dos números de los mismos: una arista, un tramo."""
        (a, b, leido), (a2, b2, leido2) = ran[c], ran[c + 1]
        if leido != leido2 or t.segundo:
            return None
        if len(b2) > len(b) or not leido and int(b2) > int(b):
            b = b2
        if leido and b != b2:
            b = b2 if b.startswith(b2.split()[0]) else b
        a = min(a, a2, key=int)
        distintos = all(f[c] != f[c + 1] for f in t.filas) and (len(t.filas) > 1 or leido)
        if distintos and leido:
            n = b.split()[0]
            self.minimo[n] = max(2, self.minimo.get(n, 1))
        hasta = b[:-4] if b.endswith(" - 1") else f"{b} + 1" if leido else str(int(b) + 1)
        dos = f"sample(range({a}, {hasta}), 2)" if distintos else f"[randint({a}, {b}) for _ in range(2)]"
        return f"*sorted({dos})" if crece else f"*{dos}" if distintos else f"randint({a}, {b}), randint({a}, {b})"

    def lista(self, t: Trozo, largo: str, listas: List[Fila]) -> str:
        """Una lista de `largo` datos como esos."""
        todas = Trozo("lista", [], {})
        todas.vistas = [Vista([[x] for x in xs], v.vale) for v, xs in zip(t.vistas, listas) if xs]
        if not all(map(_enteros, listas)):
            return f"[{self.dato(todas, 0)} for _ in range({largo})]"
        dato, valores = self.dato(todas, 0), self.columna(todas, 0)
        if dato == "randint(1, 10)" and sum(len(v) for v, _ in valores) > 2:             # monedas que no pasan de x
            n = self.tope(valores, [n for n in t.vistas[0].vale if n not in self.miden])
            dato = f"randint(1, {n})" if n else dato
        return self.seguida(t, listas, largo) or f"[{dato} for _ in range({largo})]"

    def seguida(self, t: Trozo, listas: Sequence[Fila], largo: str) -> Optional[str]:
        """Las listas que no valen de cualquier manera: permutaciones, padres de un árbol, ordenadas. None si vale cualquiera."""
        vs = [[int(x) for x in f] for f in listas if f]
        if max(map(len, vs)) < 3:
            return None
        n = largo.split()[0]
        if all(sorted(v) == list(range(1, len(v) + 1)) for v in vs):
            return f"sample(range(1, {largo} + 1), {largo})"
        if all(sorted(v) == list(range(len(v))) for v in vs):
            return f"sample(range({largo}), {largo})"
        if largo.endswith("- 1") and all(1 <= min(v) and max(v) <= len(v) + 1 and len(set(v)) == len(v) for v in vs):      # todos menos uno
            return f"sample(range(1, {n} + 1), {largo})"
        if largo.endswith("- 1") and all(1 <= x <= i + 1 for v in vs for i, x in enumerate(v)):
            return f"[randint(1, i - 1) for i in range(2, {n} + 1)]"
        nadie = min(map(min, vs))
        cae = all(x <= i or x == nadie for v in vs for i, x in enumerate(v)) or max(map(len, vs)) > 4 and all(v.count(nadie) == 1 for v in vs) and sum(x.clase == "lista" for x in self.trozos) == 1
        if nadie in (0, -1) and cae and all(nadie in v and x <= len(v) and (x > 0 or x == nadie) for v in vs for x in v) and all(_acaban(v) for v in vs):
            if all(v.count(nadie) == 1 for v in vs):
                return f"[{nadie}] + [randint(1, i - 1) for i in range(2, {n} + 1)]"
            if max(map(max, vs)) > 1:                          # con solo ceros y unos, son síes y noes
                return f"[choice([{nadie}, *range(1, i)]) for i in range(1, {n} + 1)]"
        if max(map(len, vs)) > 3 and all(v == sorted(v) for v in vs) and any(v[0] < v[-1] for v in vs):
            todas = Trozo("lista", [], {})
            todas.vistas = [Vista([[x] for x in f], v.vale) for v, f in zip(t.vistas, listas) if f]
            return f"sorted([{self.dato(todas, 0)} for _ in range({largo})])"
        return None

    def laberinto(self, t: Trozo) -> List[str]:
        """Filas de letras. Las que salen una sola vez, como la A y la B de un laberinto, también aquí."""
        textos = [["".join(f) for f in v.filas] for v in t.vistas]
        hay = sorted(set("".join("".join(x) for x in textos)))
        unicas = "".join(c for c in hay if c.isalpha() and all("".join(x).count(c) == 1 for x in textos))
        resto = "".join(c for c in hay if c not in unicas)
        if not unicas or not resto or len(t.filas) < 2 or len(unicas) + sum(not c.isalpha() for c in resto) < 3:      # una B entre muchas A no es la salida
            return [f"for _ in range({t.cuantas}):", f'    print("".join(choice({_entre_comillas("".join(hay[:9]))}) for _ in range({t.largo})))']
        n, m = t.cuantas, t.largo
        self.minimo[m] = max(len(unicas), self.minimo.get(m, 1))
        return [f"mapa = [[choice({_entre_comillas(resto)}) for _ in range({m})] for _ in range({n})]",
                f'for letra, i in zip("{unicas}", sample(range({n} * {m}), {len(unicas)})):', f"    mapa[i // {m}][i % {m}] = letra",
                "for fila in mapa:", '    print("".join(fila))']


def _acaban(padres: Sequence[int]) -> bool:
    """Subiendo de padre en padre, ¿se acaba siempre?"""
    for u in range(1, len(padres) + 1):
        for _ in padres:
            if u < 1:
                break
            u = padres[u - 1]
        if u > 0:
            return False
    return True


def _clase_de(c: str) -> str:
    return "letra" if c.isalpha() else "cifra" if c.isdigit() else "otro"


def _entre_comillas(x: str) -> str:
    """Como se escribe en Python: los números, tal cual."""
    return x if _ENTERO.fullmatch(x) and str(int(x)) == x else '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _letras(textos: Sequence[str]) -> str:
    """De qué letras: con pocas distintas hay más repeticiones, y más sitios donde equivocarse."""
    hay = sorted(set("".join(textos)))
    letras = [c for c in hay if c.isalpha()]
    if len(letras) > 4:
        hay = [c for c in hay if not c.isalpha()] + (list("abc") if any(c.islower() for c in letras) else []) + (list("ABC") if any(c.isupper() for c in letras) else [])
    if len(hay) > 4 and all(c.isdigit() for c in hay):
        hay = list("0123456789")
    return '"' + "".join(hay[:12]).replace("\\", "\\\\").replace('"', '\\"') + '"'


# ── Varios casos ─────────────────────────────────────────────────────────────
def _con_casos(filas: List[Fila], nombres: List[str], codigo: str) -> Optional[List[str]]:
    """«3» y luego tres casos, cada uno con sus números sueltos y lo que miden. No tienen por qué ocupar lo mismo."""
    if len(filas[0]) != 1 or not filas[0][0].isdigit() or len(filas) < 2:
        return None
    t, resto = int(filas[0][0]), filas[1:]
    if not 1 <= t <= len(resto) or t > 1 and len(resto) < 2 * t:
        return None
    nombre = (nombres or ["t"])[0]
    for k in [len(resto)] if t == 1 else range(2, min(LINEAS, len(resto) - 2 * (t - 1)) + 1):
        for trozo in (resto[:k], resto[-k:]):
            c = _Caso([], codigo)
            c.quedan = [x for x in c.quedan if x != nombre]
            try:
                c.lee(trozo)
            except NoSeEntiende:
                continue
            if not c.se_explica:
                continue
            for x in c.trozos:
                x.vistas = []
            i: Optional[int] = 0
            for _ in range(t):
                i = c.sigue(resto, i) if i is not None else None
            if i == len(resto):
                c.vale = {n: max(v.vale.get(n, 0) for x in c.trozos for v in x.vistas) for n in c.vale}
                cuerpo = c.escribe()
                return ["print(1)", *cuerpo] if t == 1 else [f"{nombre} = randint(1, 3)", f"print({nombre})", f"for _ in range({nombre}):", *("    " + x for x in cuerpo)]
    return None


# ── Casos hasta que se acaben ────────────────────────────────────────────────
_LEE = r"\bcin\s*>>|\bscanf\s*\(|\bgetline\s*\(|\binput\s*\(|\bstdin\b|\bcin\.(?:get|read)\w*\("
_SIN_FIN = re.compile(r"\bEOFError\b|!\s*(?:std::)?cin\b|\bcin\.(?:eof|fail|good)\(|\bEOF\b|\bnot linea\b")


def _lee_casos(codigo: str) -> str:
    """Si el programa lee casos mientras haya, cómo: «cabeza» si el bucle mismo lee (while (cin >> n)), «dentro» si lo primero que lee está dentro
    de un bucle sin cuenta, «repite» si lee lo mismo antes del bucle y al final de cada vuelta. Vacío si no: lee una vez, o le dicen cuántos."""
    es_cpp = re.search(r"#\s*include|\bmain\s*\(\s*(?:void|int\b[^)]*)?\)\s*\{", codigo)
    codigo = re.sub(r"//.*|/\*[\s\S]*?\*/", "", codigo) if es_cpp else re.sub(r"(?m)^\s*#.*$", "", codigo)
    funciones = _funciones_cpp(codigo) if es_cpp else _funciones_python(codigo)
    alias = [] if es_cpp else re.findall(r"^\s*(\w+)\s*=\s*(?:sys\.)?stdin\.readline\s*$", codigo, re.M)
    lee = "|".join([_LEE, *(rf"\b{x}\s*\(" for x in alias)])
    leen = {f for f, c in funciones.items() if re.search(lee, c)}
    leen |= {f for f, c in funciones.items() if any(re.search(rf"\b{x}\s*\(", c) for x in leen if x != f)}
    cuerpo = funciones.get("main", "") if es_cpp else funciones.get("", "")
    for _ in range(4):
        m = re.search("|".join([lee, *(rf"\b({x})\s*\(" for x in sorted(leen))]), cuerpo)
        if not m:
            return ""
        como = (_en_bucle_cpp if es_cpp else _en_bucle_python)(cuerpo, m.start())
        if como:
            return como
        linea = re.split(r"[;{}\n]", cuerpo[:m.start()])[-1] + re.split(r"[;\n]", cuerpo[m.start():])[0]
        if len(linea.strip()) > 3 and re.search(rf"\bwhile\b[\s\S]*{re.escape(linea.strip())}", cuerpo[m.end():]):
            return "repite"
        f = next((g for g in m.groups() if g), None)
        if not f or funciones[f] == cuerpo:
            return ""
        cuerpo = funciones[f]
    return ""


def _funciones_cpp(codigo: str) -> Dict[str, str]:
    """El cuerpo de cada función."""
    res = {}
    for m in re.finditer(r"\b(\w+)\s*\([^;{}()]*(?:\([^()]*\)[^;{}()]*)*\)\s*(?:const\s*)?\{", codigo):
        if m[1] not in ("if", "while", "for", "switch", "catch"):
            hondo, k = 1, m.end()
            while hondo and k < len(codigo):
                hondo += {"{": 1, "}": -1}.get(codigo[k], 0)
                k += 1
            res[m[1]] = codigo[m.end():k - 1]
    return res


def _en_bucle_cpp(cuerpo: str, i: int) -> str:
    """¿Está lo que hay en `i` en un bucle que no lleva la cuenta: while (…), for (;;), do?"""
    antes = cuerpo[:i]
    if re.search(r"\bwhile\s*\([^;{}]*$|\bfor\s*\([^(){};]*;[^{};]*$", antes):
        return "cabeza"
    hondo = 0
    for k in range(i - 1, -1, -1):
        hondo += {"}": 1, "{": -1}.get(antes[k], 0)
        if hondo < 0:                                          # la llave de un bloque que lo contiene
            hondo, cabeza = 0, antes[:k].rstrip()
            if re.search(r"\bdo$|\bfor\s*\(\s*;\s*;\s*\)$|\bwhile\s*\((?!\s*\w+\s*--|\s*--)[^;{}]*\)$", cabeza):
                return "dentro"
    return ""


def _funciones_python(codigo: str) -> Dict[str, str]:
    """El cuerpo de cada función, y en "" lo que está fuera de todas."""
    res: Dict[str, str] = {"": ""}
    dentro: List[Tuple[int, str]] = []
    for x in codigo.split("\n"):
        if not x.strip():
            continue
        sangria = len(x) - len(x.lstrip())
        while dentro and sangria <= dentro[-1][0]:
            dentro.pop()
        m = re.match(r"\s*def\s+(\w+)", x)
        if m:
            dentro.append((sangria, m[1]))
            res[m[1]] = ""
        elif not re.match(r"\s*(?:import|from)\b|\s*\w+\s*=\s*(?:sys\.)?stdin\.read(?:line)?\s*$", x):
            res[dentro[-1][1] if dentro else ""] += x + "\n"
    return res


def _en_bucle_python(cuerpo: str, i: int) -> str:
    lineas = cuerpo[:cuerpo.find("\n", i)].split("\n")
    if re.match(r"\s*for\b.*\bin\s+(?:sys\.)?stdin\b(?!\.read\()|\s*while\b", lineas[-1]):
        return "cabeza"
    sangria = len(lineas[-1]) - len(lineas[-1].lstrip())
    for x in reversed(lineas[:-1]):
        suya = len(x) - len(x.lstrip())
        if suya < sangria:
            sangria = suya
            if re.match(r"\s*while\b", x):
                return "dentro"
    return ""


def _hasta_el_final(filas: List[Fila], nombres: List[str], codigo: str) -> Optional[List[str]]:
    """Casos y más casos, sin decir cuántos: hasta que se acaba la entrada, o hasta un «0», un «0 0», un «FIN»…"""
    como = _lee_casos(codigo) if len(filas) > 1 else ""
    if not como:
        return None
    ultima, lecturas = filas[-1], {x.strip() for x in re.findall(rf"^.*(?:{_LEE}).*$", codigo, re.M)}
    acaba = ultima not in filas[:-1] and (set(ultima) <= {"0"} or set(ultima) <= {"-1"} or len(ultima) == 1 and _es(ultima[0]) == "s" and bool(re.search(rf"""["']{re.escape(ultima[0])}["']""", codigo)))
    for casos, fin in [(filas[:-1], [f"print({', '.join(map(_entre_comillas, ultima))})"])] * acaba + [(filas, [])]:
        if fin and len(ultima) == 1 and all(len(f) > 1 and f[-1] == ultima[0] and ultima[0] not in f[:-1] and _iguales([[x] for x in f]) for f in casos):      # cada lista acaba igual: «3 5 1 0»
            return ["for _ in range(randint(1, 3)):", *_linea_libre([f[:-1] for f in casos], codigo, f", {ultima[0]}"), *fin]
        for k in [*range(2, min(LINEAS, len(casos)) + 1), 1]:
            if k > len(casos) or k == 1 and not (fin or como == "cabeza" or _SIN_FIN.search(codigo)):
                continue
            c = _Caso(nombres, codigo)
            try:
                c.lee(casos[:k])
            except NoSeEntiende:
                continue
            if k > 1 and not c.se_explica or k == 1 < len(casos) and not fin and c.trozos[0].clase == "texto" and len({len(f[0]) for f in casos}) == 1:      # más bien es un mapa
                continue
            for x in c.trozos:
                x.vistas = []
            i: Optional[int] = 0
            van = 0
            while i is not None and i < len(casos):
                i, van = c.sigue(casos, i), van + 1
            if i is not None and (van > 1 or fin and k > 1 and len(ultima) == len(filas[0]) and len(lecturas) > 1):
                c.vale = {n: max(v.vale.get(n, 0) for x in c.trozos for v in x.vistas) for n in c.vale}
                return [f"for _ in range(randint(1, {5 if k == 1 else 3})):", *("    " + x for x in c.escribe()), *fin]
        if como == "cabeza" and len({len(f) for f in casos}) > 1 and all(_iguales([[x] for x in f + casos[0]]) for f in casos) and re.search(r"\bgetline\b|\bin\s+(?:sys\.)?stdin\b", codigo):
            return ["for _ in range(randint(1, 5)):", *_linea_libre(casos, codigo), *fin]
    return None


def _linea_libre(filas: List[Fila], codigo: str, cola: str = "") -> List[str]:
    """Una línea con tantos datos como quiera."""
    c = _Caso([], codigo)
    t = c.trozo("lista", [filas[0]], largo="n")
    t.vistas = [Vista([f], {"n": len(f)}) for f in filas]
    return [f"    n = randint(1, {GRANDE})", f"    print(*{c.lista(t, 'n', filas)}{cola})"]


# ── Con entradas grandes ─────────────────────────────────────────────────────
_ARISTAS = re.compile(r"^( *)aristas = \[\(u, v\) for .*\]\n\1for u, v in sample\(aristas, (\w+)\):\n", re.M)
_ANTERIOR = re.compile(r"\bchoice\(\[(-?\d+), \*range\(1, i\)\]\)")
_BUCLE = re.compile(r"( *)for \w+ in range\((?:1, )?(\w+)(?: [-+] 1)?\):$")


def agranda(genera: str, n: int) -> str:
    """El mismo programa, para ver cuánto se tarda con entradas de tamaño `n`: donde ponía de 1 a 8, de 1 a 10 o de 1 a 20, ahora manda la n.
    Los números que llevan nombre valen justo eso; los demás, de 1 a eso. Los que son pequeños por algo (un 0 o un 1, varios casos) se quedan."""
    g = _ARISTAS.sub(lambda m: f"{m[1]}for _ in range({m[2]}):\n{m[1]}    u, v = sorted(sample(range(1, n + 1), 2))\n", genera)      # todas las parejas no caben
    g = _ANTERIOR.sub(r"(randint(1, i - 1) if i > 1 else \1)", g)
    g = re.sub(r"^(\w+) = randint\(1, 3\)$(?=\nprint\(\1\)\nfor _ in range\(\1\):)", r"\1 = 1", g, flags=re.M)              # un solo caso, y grande
    g = re.sub(r"^for _ in range\(randint\(1, 3\)\):", "for _ in range(1):", g, flags=re.M)
    pocas, miden = {x for x, k in re.findall(r"^(\w+) = (\d+)$", g, re.M) if int(k) < 6}, {*re.findall(r"range\((?:1, )?(\w+)", g), *re.findall(r"sample\(.*, (\w+)\)", g)}
    filas: List[str] = []
    dentro: List[int] = []                                   # lo que está dentro de un bucle de n vueltas se queda pequeño: entre todas ya son muchas
    for x in g.split("\n"):
        while x.strip() and dentro and len(x) - len(x.lstrip()) <= dentro[-1]:
            dentro.pop()
        filas.append(_agranda(x, n, miden if dentro else None))
        m = _BUCLE.match(filas[-1])
        if m and m[2] not in pocas and not (m[2].isdigit() and int(m[2]) < 6):
            dentro.append(len(m[1]))
    return "\n".join(filas)


FORMAS = ("ordenados", "al revés", "iguales", "en fila", "en estrella")


def con_forma(genera: str, forma: str) -> str:
    """El mismo programa, pero con la entrada de una de las FORMAS que suelen dar problemas. Si no tiene nada que se pueda poner así, sale igual."""
    numeros = r"randint\([^()]*\)"
    if forma in ("ordenados", "al revés"):
        fin = ", reverse=True" if forma == "al revés" else ""
        g = re.sub(rf"(?<!sorted\()\[{numeros} for _ in range\((?!\d\))[^()]*\)\]", rf"sorted(\g<0>{fin})", genera)
        g = re.sub(r"^( *print\()\*sample\((range\((?:1, (\w+) \+ 1|(\w+))\)), (?:\3|\4)\)\)$", rf"\1*sorted(\2{fin}))", g, flags=re.M)      # una permutación
        fila = rf"\[?{numeros}(?:, {numeros})*\]?|sorted\(sample\(range\([^()]*\), 2\)\)"
        return re.sub(rf"^( *)for _ in range\((\w+)\):\n\1    print\(\*?({fila})\)$", lambda m: f"{m[1]}for x in sorted([{m[3] if m[3][0] in 's[' else f'[{m[3]}]'} for _ in range({m[2]})]{fin}):\n{m[1]}    print(*x)", genera if g == genera else g, flags=re.M)
    if forma == "iguales":
        g = re.sub(rf"\[({numeros}) for _ in range\((?!\d\))([^()]*)\)\]", r"[\1] * (\2)", genera)
        return re.sub(r'"".join\((choice\("[^"]*"\)) for _ in range\((\w+)\)\)', r"\1 * \2", g)
    antes, dos = ("i - 1", "i % (n - 1) + 1, i % (n - 1) + 2 + i // (n - 1)") if forma == "en fila" else ("0", "1 + i // (n - 1), i % (n - 1) + 2 + i // (n - 1)")      # la que sobra al dar la vuelta, otra distinta
    g = re.sub(r"\borden\[randint\(0, i - 1\)\]", f"orden[{antes}]", genera)
    g = re.sub(r"\brandint\(1, i - 1\)", "i - 1" if forma == "en fila" else "1", g)
    return re.sub(r"^( *)for _ in range\((\w+)\):\n\1    u, v = sorted\(sample\(range\(1, n \+ 1\), 2\)\)\n(\1    print\()(?:\*sample\(\[u, v\], 2\)|u, v)", rf"\1for i in range(\2):\n\1    u, v = {dos}\n\3u, v", g, flags=re.M)


def _agranda(x: str, n: int, dentro: Optional[set]) -> str:
    """Una línea. `dentro`: si está en un bucle que ya da muchas vueltas, los números que miden algo."""
    if dentro is not None:
        m = re.match(r" *(\w+) = randint\(", x)
        if m and m[1] in dentro:
            return re.sub(r"^( *\w+ = randint\(\d+, )([a-z]\w*)\)$", r"\1min(\2, 5))", x)
    else:
        x = re.sub(r"= randint\(\d+, min\(\d+, ", f"= min({n}, ", x)
        x = re.sub(rf"(= min\({n}, .*\))\)$", r"\1", x)
        x = re.sub(r"^( *\w+) = randint\(-?\d+, (\d+)\)$", lambda m: m[0] if int(m[2]) < 6 else f"{m[1]} = {n}", x)
        x = re.sub(r"\brange\(randint\(1, [58]\)\)", f"range({n})", x)
    x = re.sub(r"\brandint\((-?)(\d+), (\d+)\)", lambda m: m[0] if int(m[3]) < 6 else f"randint({m[1]}{n if m[1] else m[2]}, {n})", x)
    return re.sub(r"\brange\(([01]), (11|21)\)", rf"range(\1, {n + 1})", x)


# ── Los parámetros de un método, como en LeetCode ────────────────────────────
_ARBOL = ["def arbol(n):", "    niveles, faltan = [randint(1, 10)], 1", "    while faltan and len(niveles) < n:", "        faltan -= 1", "        for _ in range(2):",
          "            niveles.append(randint(1, 10) if random() < 0.7 else None)", "            faltan += niveles[-1] is not None", "    while niveles[-1] is None:", "        niveles.pop()",
          "    return niveles", ""]


def _de_clase(valores: Sequence[Tuple[Optional[str], Any]], codigo: str) -> List[str]:
    """«nums = [2, 7], target = 9»: cada parámetro, con otro valor de los suyos."""
    nombres = [n or f"p{i + 1}" for i, (n, _) in enumerate(valores)]
    van = [v for _, v in valores]
    es = lambda xs, *tipos: isinstance(xs, list) and bool(xs) and all(type(x) in tipos for x in xs)      # noqa: E731
    largo = next(x for x in NOMBRES if x not in nombres)
    largos = {len(v) for v in van if isinstance(v, str) or es(v, int) or es(v, str)}
    cuantos = largo if len(largos) < 2 else f"randint(1, {GRANDE})"             # si en el ejemplo miden lo mismo, que siga siendo así
    enteros = {n: v for n, v in zip(nombres, van) if type(v) is int}
    parejas = [v for v in van if es(v, list) and all(len(x) == 2 and es(x, int) for x in v)]
    vertices = next((n for n, v in enteros.items() if parejas and all(0 <= x < v for p in parejas for f in p for x in f)), None)      # de 0 a n - 1
    listas = [v for v in van if es(v, int)]
    crecen = sum(map(len, listas)) > 3 and all(v == sorted(v) and v[0] < v[-1] for v in listas)
    textos = [x for v in van for x in ([v] if isinstance(v, str) else v if es(v, str) else [])]

    def numero(xs: Sequence[int]) -> str:
        return "randint(0, 1)" if set(xs) == {0, 1} and len(xs) > 2 else f"randint({-10 if min(xs) < 0 else 0 if min(xs) == 0 else 1}, 10)"

    def uno(n: str, v: Any) -> str:
        if isinstance(v, bool):
            return "choice([True, False])"
        if isinstance(v, int):
            if vertices not in (None, n) and 0 <= v < enteros[vertices]:
                return f"randint(0, {vertices} - 1)"
            return f"randint({-20 if v < 0 else 0 if v == 0 else 2 if n == vertices else 1}, {8 if n == vertices else max(8, min(20, 2 * abs(v)))})"
        if isinstance(v, float):
            return "round(uniform(0, 10), 2)"
        if isinstance(v, str):
            return repr(v) if len(set(map(_clase_de, v))) > 1 and re.search(r"\d", v) else f'"".join(choice({_letras(textos if v else ["a"])}) for _ in range({cuantos}))'
        if isinstance(v, list) and re.search(rf"TreeNode\W*(?:\]\s*)?{n}\b|\b{n}\s*:[^,)]*TreeNode", codigo):
            return f"arbol({cuantos})"
        if es(v, int):
            dato = f"[{numero(v)} for _ in range({cuantos})]"
            return f"sorted({dato})" if crecen else dato
        if es(v, str):
            if max(map(len, v)) > 1:
                return f'["".join(choice({_letras(textos)}) for _ in range(randint(1, 4))) for _ in range({cuantos})]'
            return f"[choice([{', '.join(map(repr, sorted(set(v))))}]) for _ in range({cuantos})]"
        if es(v, list) and all(v) and len({len(x) for x in v}) == 1:
            todos = [x for f in v for x in f]
            if v in parejas:
                entre = f"range({vertices})" if vertices else f"range({0 if 0 in todos else 1}, 11)"
                dos = f"sample({entre}, 2)" if all(a != b for a, b in v) else f"[{f'randint(0, {vertices} - 1)' if vertices else numero(todos)} for _ in range(2)]"
                return f"[{f'sorted({dos})' if all(a <= b for a, b in v) else dos} for _ in range({largo})]"
            if es(todos, int) or es(todos, str):
                dato = numero(todos) if es(todos, int) else f"choice([{', '.join(map(repr, sorted(set(todos))))}])"
                return f"[[{dato} for _ in range({largo})] for _ in range(randint(1, 5))]"
        return repr(v)                         # algo que no se sabe cambiar: como estaba

    res = [f"{n} = {uno(n, v)}" for n, v in zip(nombres, van)]
    res.sort(key=lambda x: (not vertices or not x.startswith(vertices + " "), not re.match(r"\w+ = randint", x)))      # los números, antes: otros pueden contar con ellos
    antes = _ARBOL if any("arbol(" in x for x in res) else []
    if any(re.search(rf"\b{largo}\b", x.split("=", 1)[1]) for x in res):
        res.insert(0, f"{largo} = randint(1, {GRANDE})")
    dice = [f'{n} = "{{{n}}}"' if isinstance(v, str) else f"{n} = {{{n}}}" for n, v in zip(nombres, van)]
    fila = "f'" + ", ".join(dice) + "'"
    if any("'" in repr(v) for v in van if not isinstance(v, str)):
        fila += """.replace("'", '"')"""       # LeetCode escribe los textos entre comillas dobles
    if any(isinstance(v, bool) for v in van):
        fila += '.replace("True", "true").replace("False", "false")'
    if antes:
        fila += '.replace("None", "null")'
    return [*antes, *res, f"print({fila})"]
