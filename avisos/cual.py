"""avisos/cual.py — qué trozo de la línea es el que falla: qué índice se sale, qué vale 0, qué es None, dónde está lo que no se encuentra.

    a[i + 1]: i + 1 vale 5, y a tiene 5 (del 0 al 4)

Python dice qué ha pasado y en qué línea, y en «m[i][j + 1] + m[i + 1][j]» puede ser cualquiera. Con lo que valía todo en ese momento se vuelven a
hacer las cuentas de la línea, en el mismo orden, hasta dar con la que falla. Lo que no se puede saber sin ejecutar nada, como lo que devuelve una
función, se deja; y si al final hay dudas, no se dice nada. Lo mismo para C++, con el analizador, en cpp/cual.py.
"""
from __future__ import annotations

import ast
import difflib
import re
from collections import OrderedDict, defaultdict, deque
from typing import Any, Dict, Iterable, Iterator, List, Optional, Tuple

NOSE: Any = type("NoSe", (), {"__repr__": lambda self: "¿?"})()           # lo que no se sabe cuánto vale


class Falla(Exception):
    """Lo que se dice de la primera que falla."""


# ── Cómo se dice ──────────────────────────────────────────────────────────────
def numero(n: Any) -> str:
    if not isinstance(n, int) or isinstance(n, bool) or -10000 < n < 10000:
        return str(n)
    if abs(n) < 10 ** 21:
        return f"{n:,}".replace(",", ".")
    k = len(str(abs(n))) - 1
    return f"{n / 10 ** k:.1f}".replace(".", ",") + f" · 10^{k}"


_SUENAN = set("a y o e u de la el en es da se no si ha va ve le lo me mi tu su un al del sal con sin por que cada otro uno dos los las".split())


def nombra(x: str) -> str:
    """Una variable en medio de una frase. Entre comillas si se puede leer como otra cosa: «y» es None."""
    return f"«{x}»" if x.lower() in _SUENAN else x


def se_sale(todo: str, indice: str, k: int, de: str, tam: Optional[int], letras: bool = False, desde_el_final: bool = False, ella: bool = True) -> str:
    """a[i + 1]: i + 1 vale 5, y «a» tiene 5 (del 0 al 4). `tam`: None si no se sabe cuánto mide."""
    dice, de = f"{todo}: " + ("" if re.fullmatch(r"-?\d+", indice) else f"{nombra(indice)} vale {numero(k)}, y "), nombra(de)
    if tam == 0:
        return f"{dice}{de} está {'vacía' if ella and not letras else 'vacío'}"
    if k < 0 and not desde_el_final:
        return f"{dice}{de} empieza en el 0"
    if tam is None:
        return f"{dice}{de} no llega hasta ahí"
    desde, hasta = (-tam, -1) if k < 0 else (0, tam - 1)
    if tam == 1:
        return f"{dice}{de} solo tiene {'una letra' if letras else '1'} ({'la' if letras else 'el'} {desde})"
    return f"{dice}{de} tiene {numero(tam)}" + (f" letras (de la {numero(desde)} a la {numero(hasta)})" if letras else f" (del {numero(desde)} al {numero(hasta)})")


def de_una_letra(indice: str, k: int, letra: bool = False) -> str:
    """veces[c], con c = 'a': ese índice es el 97. Y en veces[c - 'a'], qué letra era, si no iba de la a a la z. `letra`: el índice es una letra tal cual."""
    if letra or re.fullmatch(r"ord\([^()]*(?:\([^()]*\)[^()]*)*\)", indice):
        desde = next((c for c, n in (("a", 26), ("A", 26), ("0", 10)) if ord(c) <= k < ord(c) + n), "")
        return f". El número de «{chr(k)}» es el {k}: {indice} - " + (f"ord('{desde}')" if indice.startswith("ord(") else f"'{desde}'") if desde else ""
    m = re.search(r"-\s*(?:ord\(\s*)?'([aA0])'\s*\)?$", indice)
    que = chr(ord(m[1]) + k) if m and 32 <= ord(m[1]) + k < 127 else ""
    return "" if not que else ". Esa letra es un espacio" if que == " " else f". Esa letra es «{que}»" + (", mayúscula" if que.isupper() else ", minúscula" if que.islower() else "")


def corto(x: str) -> str:
    x = " ".join(x.split())
    return x if len(x) <= 60 else x[:57] + "…"


# ── Python ────────────────────────────────────────────────────────────────────
_LISTAS = (list, tuple, str, bytes, range, deque)
_MAPAS = (dict, defaultdict, OrderedDict)
_HACE = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.FloorDiv: lambda a, b: a // b, ast.Mod: lambda a, b: a % b, ast.Div: lambda a, b: a / b,
         ast.BitAnd: lambda a, b: a & b, ast.BitOr: lambda a, b: a | b, ast.BitXor: lambda a, b: a ^ b}
_COMPARA = {ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b, ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b,
            ast.Is: lambda a, b: a is b, ast.IsNot: lambda a, b: a is not b}
_BLOQUES = ("body", "orelse", "finalbody", "handlers")


def _simple(v: Any) -> bool:
    return isinstance(v, (int, float, str, type(None)))


def _se_puede_comparar(v: Any) -> bool:
    return _simple(v) or isinstance(v, tuple) and all(map(_simple, v))


class _Cuentas:
    """Las cuentas de una línea de Python, sin llamar a nada."""

    def __init__(self, codigo: str, vale: Dict[str, Any], tipo: str, mensaje: str, donde: str = "") -> None:
        self.codigo, self.v, self.tipo, self.mensaje, self.donde = codigo, vale, tipo, mensaje, donde
        self.none = tipo == "TypeError" and "NoneType" in mensaje
        self.arbol = ast.parse(codigo)
        self.duda, self.dudosas = 0, []                                   # lo que quizá no ha llegado a hacerse: detrás de un «and» del que no se sabe la primera parte
        self.no_se = 0                                                    # y cuántas de las que podían fallar no se saben: entonces puede haber sido una de esas
        self.funciones = {n.name: n for n in ast.walk(self.arbol) if isinstance(n, ast.FunctionDef)}

    def texto(self, n: ast.AST) -> str:
        return corto(ast.get_source_segment(self.codigo, n) or ast.unparse(n))

    def falla(self, dice: str) -> Any:
        if not self.duda:
            raise Falla(dice)
        self.dudosas.append(dice)
        return NOSE

    def con_dudas(self, *cuales: Optional[ast.AST]) -> Any:
        self.duda += 1
        for n in cuales:
            if n is not None:
                self.vale(n)
        self.duda -= 1
        return NOSE

    # ── cuánto vale cada cosa, en el orden en que lo hace Python ──────────────
    def vale(self, n: ast.AST) -> Any:
        hace = getattr(self, "_" + type(n).__name__, None)
        if hace:
            return hace(n)
        for h in ast.iter_child_nodes(n):
            if isinstance(h, ast.expr):
                self.vale(h)
        return NOSE

    def _Constant(self, n: ast.Constant) -> Any:
        return n.value

    def _Name(self, n: ast.Name) -> Any:
        return self.v.get(n.id, NOSE)

    def _Lambda(self, n: ast.Lambda) -> Any:
        return self.vale(n.body) if self.donde == "<lambda>" else NOSE    # lo que ha fallado es ella, y se sabe con qué

    def _de_dentro(self, n: Any) -> Any:                                  # [f(x) for x in xs]
        g = n.generators
        if self.donde != "<genexpr>" or not isinstance(n, ast.GeneratorExp):
            self.vale(g[0].iter)
        if all(isinstance(x, ast.Name) and x.id in self.v for h in g for x in ast.walk(h.target) if isinstance(x, (ast.Name, ast.Starred))):
            for x in (*(y for h in g for y in h.ifs), *(h.iter for h in g[1:]), *((n.key, n.value) if isinstance(n, ast.DictComp) else (n.elt,))):
                self.vale(x)
        return NOSE

    _ListComp = _SetComp = _DictComp = _GeneratorExp = _de_dentro

    def _Recorre(self, n: Any) -> Any:
        v = self.vale(n.iter)
        if (v is None or v is NOSE and isinstance(n.iter, ast.Call)) and self.none and "iterable" in self.mensaje:
            return self.falla(self.es_none(n.iter, "no se puede recorrer"))
        return v

    def _List(self, n: Any) -> Any:
        vs = [self.vale(x) for x in n.elts]
        return NOSE if any(x is NOSE for x in vs) or any(isinstance(x, ast.Starred) for x in n.elts) else tuple(vs) if isinstance(n, ast.Tuple) else vs

    _Tuple = _List

    def _Attribute(self, n: ast.Attribute) -> Any:
        o = self.vale(n.value)
        self.no_se += o is NOSE and self.tipo == "AttributeError"
        if o is None and n.attr not in dir(None):
            if self.tipo == "AttributeError" and f"'{n.attr}'" in self.mensaje:
                return self.falla(f"{self.es_none(n.value)}, y None no tiene «{n.attr}»")
            return NOSE
        campos = getattr(o, "__dict__", None) if o is not NOSE and not isinstance(o, type) else None
        if isinstance(campos, dict) and n.attr in campos:
            return campos[n.attr]
        hueco = getattr(type(o), n.attr, None) if o is not NOSE and hasattr(type(o), "__slots__") else None
        if type(hueco).__name__ == "member_descriptor":
            try:
                return hueco.__get__(o)
            except AttributeError:
                pass
        return NOSE

    def _Subscript(self, n: ast.Subscript) -> Any:
        v, k = self.vale(n.value), self.vale(n.slice)
        if v is None and self.none and re.search("not subscriptable|not support item", self.mensaje):
            return self.falla(self.es_none(n.value, "no se indexa con [ ]"))
        if k is NOSE or v is NOSE or isinstance(n.slice, ast.Slice):
            self.no_se += self.tipo in ("IndexError", "KeyError") and not isinstance(n.slice, ast.Slice)
            return NOSE
        if type(v) in _LISTAS and isinstance(k, int):
            if -len(v) <= k < len(v):
                return v[k]
            if self.tipo != "IndexError":
                return NOSE
            return self.falla(se_sale(self.texto(n), self.texto(n.slice), k, self.quien(n.value), len(v), isinstance(v, str), True) + de_una_letra(self.texto(n.slice), k)
                              + (". Para añadir, append" if isinstance(n.ctx, ast.Store) and v == [] else ""))
        if isinstance(v, _MAPAS) and _se_puede_comparar(k):
            if k in v:
                return dict.__getitem__(v, k)
            if self.tipo == "KeyError" and not isinstance(v, defaultdict) and isinstance(n.ctx, (ast.Load, ast.Del)):
                return self.falla(self.sin_clave(k, n.value))
        return NOSE

    def sin_clave(self, k: Any, de: ast.AST) -> str:
        return f"no está la clave {_escribe(k)} en {nombra(self.quien(de))}"

    def _BinOp(self, n: ast.BinOp) -> Any:
        return self.opera(n.op, n.left, n.right)

    def opera(self, op: ast.operator, left: ast.expr, right: ast.expr) -> Any:
        a, b = self.vale(left), self.vale(right)
        if self.tipo == "ZeroDivisionError" and isinstance(op, (ast.Div, ast.FloorDiv, ast.Mod)) and not isinstance(a, (str, bytes)) and _simple(b) and b is not None and not isinstance(b, str) and b == 0:
            return self.falla(f"{nombra(self.texto(right))} vale 0" if not isinstance(right, ast.Constant) else "")
        if self.none and "operand" in self.mensaje and (a is None or b is None):
            return self.falla(self.es_none(left if a is None else right))
        if a is NOSE or b is NOSE:
            self.no_se += self.none or b is NOSE and self.tipo == "ZeroDivisionError"
            return self.sin_saber(op, left, right)
        if type(a) in (int, bool, float) and type(b) in (int, bool, float) and type(op) in _HACE and abs(a) < 10 ** 40 and abs(b) < 10 ** 40:
            try:
                return _HACE[type(op)](a, b)
            except (ArithmeticError, TypeError):
                return NOSE
        return NOSE

    def sin_saber(self, op: ast.operator, left: ast.expr, right: ast.expr) -> Any:
        """f(3) + 1: lo que devuelve f no se sabe, pero si es ella la que da None, sí."""
        if self.none and "operand" in self.mensaje:
            izq, der = self.mensaje.rsplit(": ", 1)[-1].split(" and ")[:2] if " and " in self.mensaje else ("", "")
            for tipo, lado in ((izq, left), (der, right)):
                if "NoneType" in tipo and isinstance(lado, ast.Call):
                    return self.falla(self.es_none(lado))
        return NOSE

    def _AugAssign(self, n: ast.AugAssign) -> Any:
        if isinstance(n.target, ast.Subscript) and self.tipo == "KeyError":      # veces[x] += 1, sin haberla puesto antes
            v, k = self.vale(n.target.value), self.vale(n.target.slice)
            if type(v) is dict and _se_puede_comparar(k) and k is not NOSE and k not in v:
                de, x = self.quien(n.target.value), self.texto(n.target.slice)
                como = f": {de}[{x}] = {de}.get({x}, 0) + {self.texto(n.value)}" if isinstance(n.op, ast.Add) and isinstance(v, dict) else ""
                return self.falla(f"{self.sin_clave(k, n.target.value)}. La primera vez no hay nada que cambiar{como}")
        return self.opera(n.op, n.target, n.value)                        # type: ignore[arg-type]

    def _UnaryOp(self, n: ast.UnaryOp) -> Any:
        v = self.vale(n.operand)
        if isinstance(n.op, ast.Not):
            return NOSE if v is NOSE or not isinstance(v, (*_LISTAS, *_MAPAS, set, int, float, type(None))) else not v
        return -v if isinstance(n.op, ast.USub) and type(v) in (int, float) else v if isinstance(n.op, ast.UAdd) else NOSE

    def _BoolOp(self, n: ast.BoolOp) -> Any:
        for i, x in enumerate(n.values):
            v = self.vale(x)
            if v is NOSE or not isinstance(v, (*_LISTAS, *_MAPAS, set, int, float, type(None))):
                return self.con_dudas(*n.values[i + 1:])
            if bool(v) != isinstance(n.op, ast.And):
                return v
        return v

    def _IfExp(self, n: ast.IfExp) -> Any:
        si = self.vale(n.test)
        return self.con_dudas(n.body, n.orelse) if si is NOSE else self.vale(n.body if si else n.orelse)

    def _Compare(self, n: ast.Compare) -> Any:
        a = self.vale(n.left)
        for i, (op, x) in enumerate(zip(n.ops, n.comparators)):
            b = self.vale(x)
            if self.none and "not supported between" in self.mensaje and not isinstance(op, (ast.Eq, ast.NotEq, ast.Is, ast.IsNot, ast.In, ast.NotIn)) and (a is None or b is None):
                return self.falla(self.es_none(x if b is None else n.comparators[i - 1] if i else n.left))
            if self.none and b is None and isinstance(op, (ast.In, ast.NotIn)):
                return self.falla(self.es_none(x, "no se puede mirar dentro"))
            if type(op) not in _COMPARA or not _simple(a) or not _simple(b):
                return self.con_dudas(*n.comparators[i + 1:])
            try:
                if not _COMPARA[type(op)](a, b):
                    return False
            except TypeError:
                return NOSE
            a = b
        return True

    def _Call(self, n: ast.Call) -> Any:
        f = n.func
        if self.tipo == "KeyError" and isinstance(f, ast.Attribute) and f.attr in ("append", "add") and isinstance(f.value, ast.Subscript):      # g[k].append(v), sin haber puesto g[k]
            v, k = self.vale(f.value.value), self.vale(f.value.slice)
            if type(v) is dict and k is not NOSE and _se_puede_comparar(k) and k not in v:
                self.falla(f"{self.sin_clave(k, f.value.value)}. Con defaultdict({'list' if f.attr == 'append' else 'set'}) se crea sola la primera vez")
        de = self.vale(f.value) if isinstance(f, ast.Attribute) else NOSE
        if de is None and isinstance(f, ast.Attribute):
            return self._Attribute(f)
        vs = [self.vale(x) for x in n.args]
        for k in n.keywords:
            self.vale(k.value)
        nombre = f.id if isinstance(f, ast.Name) and f.id not in self.v else ""
        uno = vs[0] if len(vs) == 1 else NOSE
        if self.none and (isinstance(f, ast.Name) and self.v.get(f.id, 0) is None and "not callable" in self.mensaje):
            return self.falla(self.es_none(f, "no se puede llamar"))
        if self.none and uno is None and re.search(r"no len\(\)|not iterable|must be .*, not 'NoneType'|bad operand", self.mensaje) and nombre:
            return self.falla(self.es_none(n.args[0], "no tiene largo" if nombre == "len" else f"no le vale a {nombre}()"))
        if self.tipo == "IndexError" and vs and self.texto(f).split(".")[-1] == "heappop" and vs[0] == []:
            return self.falla(f"{nombra(self.quien(n.args[0]))} está vacío")
        if nombre == "len" and isinstance(uno, (*_LISTAS, *_MAPAS, set)):
            return len(uno)
        if nombre in ("abs", "int") and type(uno) in (int, float, bool):
            return abs(uno) if nombre == "abs" else int(uno) if abs(uno) < 1e18 else NOSE
        if nombre == "ord" and isinstance(uno, str) and len(uno) == 1:
            return ord(uno)
        if nombre in ("min", "max") and len(vs) > 1 and all(type(x) in (int, float) for x in vs) and not n.keywords:
            return min(vs) if nombre == "min" else max(vs)
        if isinstance(f, ast.Attribute) and de is not NOSE:
            self.metodo(n, f, de, vs)
        return NOSE

    def metodo(self, n: ast.Call, f: ast.Attribute, de: Any, vs: List[Any]) -> None:
        quien = nombra(self.quien(f.value))
        if self.tipo in ("IndexError", "KeyError") and f.attr in ("pop", "popleft", "popitem") and isinstance(de, (list, deque, set, dict)) and not de and not (vs and isinstance(de, dict)):
            self.falla(f"{quien} está {'vacía' if isinstance(de, (list, deque)) else 'vacío'}")
        elif self.tipo == "IndexError" and f.attr == "pop" and isinstance(de, list) and len(vs) == 1 and isinstance(vs[0], int) and not -len(de) <= vs[0] < len(de):
            self.falla(se_sale(self.texto(n), self.texto(n.args[0]), vs[0], quien, len(de), False, True))
        elif len(vs) == 1 and _se_puede_comparar(vs[0]) and vs[0] is not NOSE:
            x, dice = vs[0], ""
            if self.tipo == "KeyError" and f.attr == "remove" and isinstance(de, set) and x not in de:
                dice = f"{_escribe(x)} no está en {quien}. Con discard() no falla"
            elif self.tipo == "KeyError" and f.attr == "pop" and isinstance(de, dict) and x not in de:
                dice = self.sin_clave(x, f.value)
            elif self.tipo == "ValueError" and f.attr in ("remove", "index") and isinstance(de, (list, tuple, deque)) and all(map(_se_puede_comparar, de)) and x not in de:
                dice = f"{_escribe(x)} no está en {quien}"
            if dice:
                self.falla(dice)

    def quien(self, n: ast.AST) -> str:
        """De qué lista es: a, o la fila g[2] si pone g[i]."""
        if isinstance(n, ast.Subscript) and not isinstance(n.slice, (ast.Constant, ast.Slice)):
            try:
                k = self.vale(n.slice)
            except Falla:
                k = NOSE
            if _se_puede_comparar(k) and k is not NOSE:
                return corto(f"{self.quien(n.value)}[{_escribe(k)}]")
        return self.texto(n)

    # ── None ──────────────────────────────────────────────────────────────────
    def es_none(self, n: ast.AST, pero: str = "") -> str:
        """«m es None», y si se ve, por qué: lo ha devuelto una función a la que le falta un return, o un método que no devuelve nada. Si no, qué no se puede hacer con él."""
        if isinstance(n, ast.Call):
            return self.por_que_none(n) or f"{self.texto(n)} da None"
        if isinstance(n, ast.Constant):
            return f"None {pero}" if pero else ""
        por = ""
        if isinstance(n, ast.Name):
            de = [x.value for x in ast.walk(self.arbol) if isinstance(x, ast.Assign) and any(isinstance(y, ast.Name) and y.id == n.id for y in x.targets)]
            if de and not any(isinstance(x, ast.Constant) and x.value is None for x in de):
                por = next((p for x in reversed(de) if isinstance(x, ast.Call) and (p := self.por_que_none(x))), "")
        return f"{nombra(self.quien(n))} es None" + (f", porque {por}" if por else f", y None {pero}" if pero else "")

    def por_que_none(self, n: ast.Call) -> str:
        f = n.func
        if isinstance(f, ast.Attribute) and f.attr in ("sort", "append", "reverse", "extend", "insert", "add", "clear", "appendleft", "update"):
            return f"{self.texto(f)}() no devuelve nada"
        g = self.funciones.get(f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else "")
        if g is None:
            return ""
        da = [x for x in ast.walk(g) if isinstance(x, ast.Return) and x.value is not None and not (isinstance(x.value, ast.Constant) and x.value.value is None)]
        if not da:
            return f"{g.name}() no devuelve nada. ¿Le falta un return?"
        return f"{g.name}() ha acabado sin pasar por ningún return" if not any(isinstance(x, ast.Return) and x not in da for x in ast.walk(g)) else ""


def _escribe(k: Any) -> str:
    return repr(k) if not isinstance(k, float) else f"{k:g}"


class Recorre(ast.expr):
    """Lo que se recorre en un for, o se reparte en a, b = …"""
    _fields = ("iter",)


def _raices(cuerpo: Iterable[ast.AST], linea: int) -> Iterator[Tuple[ast.AST, bool]]:
    """Las expresiones que hay en esa línea, sin lo que va dentro de los bloques que empiezan en ella. Con True, si puede que no se hayan llegado a hacer."""
    for s in cuerpo:
        if not getattr(s, "lineno", 0) <= linea <= (getattr(s, "end_lineno", 0) or 0) and not isinstance(s, ast.ExceptHandler):
            continue
        dentro = [h for c in _BLOQUES for h in getattr(s, c, []) if isinstance(h, (ast.stmt, ast.ExceptHandler))]
        en_otra = any(h.lineno <= linea <= (h.end_lineno or h.lineno) and h.lineno > s.lineno for h in dentro)
        if isinstance(s, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            yield from _raices(s.body, linea)
            continue
        if not en_otra:
            suyas: List[Any] = [s] if isinstance(s, ast.AugAssign) else [x for x in ast.iter_child_nodes(s) if isinstance(x, ast.expr)]
            if isinstance(s, ast.Assign):                                 # primero lo de la derecha
                suyas = [s.value, *s.targets]
            elif isinstance(s, ast.For):
                suyas = [Recorre(iter=s.iter)]
            if isinstance(s, ast.Assign) and isinstance(s.targets[0], (ast.Tuple, ast.List)):
                suyas = [Recorre(iter=s.value), *s.targets]
            yield from ((x, False) for x in suyas)
        for x, _ in _raices(dentro, linea):
            yield x, not en_otra                                          # if x: print(a[i]), todo en la misma


# ── Nombres que no están ──────────────────────────────────────────────────────
class _Nombres:
    """«No se ha definido x», cuando x sí está en el programa, pero más abajo, en otra función o en la clase."""

    def __init__(self, codigo: str, linea: int, vale: Dict[str, Any]) -> None:
        self.arbol, self.linea, self.vale = ast.parse(codigo), linea, vale
        self.padre: Dict[ast.AST, ast.AST] = {h: n for n in ast.walk(self.arbol) for h in ast.iter_child_nodes(n)}
        self.nodos = list(self.padre)
        en = [n for n in self.nodos if isinstance(n, ast.FunctionDef) and n.lineno <= linea <= (n.end_lineno or 0)]
        self.funcion = max(en, key=lambda n: n.lineno, default=None)
        self.clase = self.de_la_clase(self.funcion) if self.funcion else None

    def de(self, n: ast.AST) -> Optional[ast.AST]:
        """La función en la que está. None si está suelto."""
        while n in self.padre:
            n = self.padre[n]
            if isinstance(n, (ast.FunctionDef, ast.Lambda)):
                return n
        return None

    def de_la_clase(self, f: ast.AST) -> Optional[ast.ClassDef]:
        c = self.padre.get(f)
        return c if isinstance(c, ast.ClassDef) else None

    def dentro_de_corchetes(self, n: ast.AST) -> bool:
        while n in self.padre and not isinstance(n, ast.stmt):
            n = self.padre[n]
            if isinstance(n, ast.comprehension):
                return True
        return False

    def busca(self, x: str, sin_valor: bool = False) -> str:
        """Dónde está x. `sin_valor`: en esta función sí la hay, pero todavía no se le ha dado ninguno."""
        l = self.linea
        ponen = [n for n in self.nodos if isinstance(n, ast.Name) and n.id == x and isinstance(n.ctx, ast.Store)]
        sueltas = [n for n in ponen if not self.dentro_de_corchetes(n)]
        suma = next((n for n in self.nodos if isinstance(n, ast.AugAssign) and n.lineno == l and isinstance(n.target, ast.Name) and n.target.id == x), None)
        aqui = sorted((n for n in sueltas if self.de(n) is self.funcion and not (suma and n is suma.target)), key=lambda n: n.lineno)
        if sin_valor and self.funcion:
            fuera = x in self.vale or any(self.de(n) is not self.funcion for n in sueltas)
            if fuera and not any(n.lineno < l for n in aqui):
                pone = min([n for n in sueltas if self.de(n) is self.funcion], key=lambda n: n.lineno, default=None)
                que = "nonlocal" if self.de(self.funcion) else "global"
                return f"en la línea {pone.lineno} se le da un valor, así que la «{x}» de esta función es otra, y aún no vale nada. Para usar la de fuera, «{que} {x}» al principio de la función" if pone else ""
        if suma and not aqui:
            nada = {"Add": "0", "Sub": "0", "Mult": "1", "BitOr": "0", "BitXor": "0"}.get(type(suma.op).__name__, "…")
            return f"a «{x}» le falta un valor con el que empezar: {x} = {nada}, antes " + ("del bucle" if self.en_bucle(suma) else "de esto")
        antes = [n for n in aqui if n.lineno < l]
        if any(isinstance(n, ast.Name) and n.id == x and isinstance(n.ctx, ast.Del) for n in self.nodos):
            return ""
        if antes:
            return f"«{x}» solo recibe un valor en la línea {antes[-1].lineno}, y no se ha pasado por ahí"
        for n in self.nodos:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == x:
                c = self.de_la_clase(n)
                if c is not None and self.funcion:
                    return f"«{x}» es de la clase {c.name}: dentro de sus métodos se la llama con self.{x}()" if c is self.clase else ""
                if c is None and self.de(n) is None and n.lineno >= l or c is None and self.de(n) is None and self.funcion:
                    return f"«{x}» se define más abajo, en la línea {n.lineno}, y aquí aún no existe: ponla antes"
        if self.clase and any(isinstance(n, ast.Attribute) and n.attr == x and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id == "self" for n in ast.walk(self.clase)):
            return f"«{x}» es un campo de la clase {self.clase.name}: self.{x}"
        fuera_ = [n for n in sueltas if self.de(n) is None and self.funcion] or [n for n in aqui if n.lineno >= l]
        if fuera_ and not suma:
            return f"«{x}» no tiene valor hasta la línea {min(n.lineno for n in fuera_)}, y aquí aún no se ha pasado por ella"
        otras = sorted({(f.name, n.lineno) for n in [*sueltas, *(a for a in self.nodos if isinstance(a, ast.arg) and a.arg == x)] if isinstance(f := self.de(n), ast.FunctionDef) and f is not self.funcion}, key=lambda q: q[1])
        if otras and len({f for f, _ in otras}) == 1:
            return f"«{x}» es de la función {otras[0][0]} (línea {otras[0][1]}), y fuera de ella no existe"
        if ponen and not sueltas:
            return f"«{x}» solo existe dentro de los corchetes de la línea {ponen[0].lineno}"
        return ""

    def en_bucle(self, n: ast.AST) -> bool:
        while n in self.padre and not isinstance(n, ast.FunctionDef):
            n = self.padre[n]
            if isinstance(n, (ast.For, ast.While)):
                return True
        return False

    def campo(self, clase: str, x: str) -> str:
        """self.x, y en la clase no hay ninguna x."""
        c = next((n for n in self.nodos if isinstance(n, ast.ClassDef) and n.name == clase), None)
        if c is None:
            return ""
        metodos = [n for n in c.body if isinstance(n, ast.FunctionDef)]
        pone = next((n for n in ast.walk(c) if isinstance(n, ast.Attribute) and n.attr == x and isinstance(n.ctx, ast.Store) and n.lineno != self.linea), None)
        raro = self.mal_empieza(c)
        if raro:
            return raro
        if pone is not None:
            f = self.de(pone)
            return f"se le da valor en {f.name}(), en la línea {pone.lineno}, y aún no se ha pasado por ahí" if isinstance(f, ast.FunctionDef) else ""
        sin = next((n for m in metodos for n in ast.walk(m) if isinstance(n, ast.Name) and n.id == x and isinstance(n.ctx, ast.Store)), None)
        return f"en la línea {sin.lineno} pone {x} = … sin self., y así desaparece al acabar la función" if sin is not None else ""

    def mal_empieza(self, c: ast.ClassDef) -> str:
        """_init_, __int__, init…"""
        metodos = {n.name: n for n in c.body if isinstance(n, ast.FunctionDef)}
        if "__init__" in metodos:
            return ""
        m = difflib.get_close_matches("__init__", [k for k in metodos if re.search(r"^_*(?:init|int)_*$", k)], 1, .5)
        return f"en la línea {metodos[m[0]].lineno} pone {m[0]}, y es __init__, con dos guiones a cada lado: así no se la llama al crear el objeto" if m else ""

    def sin_self(self, f: str) -> str:
        """Un método al que le falta self: recibe uno más de los que espera."""
        for n in self.nodos:
            if isinstance(n, ast.FunctionDef) and n.name == f and self.de_la_clase(n) and not n.decorator_list and (not n.args.args or n.args.args[0].arg not in ("self", "cls", "s", "this")):
                otros = ", ".join(a.arg for a in n.args.args)
                return f"a {f}() le falta self en la línea {n.lineno}: def {f}(self{', ' if otros else ''}{otros})"
        return ""


def de_los_nombres(e: Dict[str, Any], codigo: str) -> str:
    """Lo que se dice de un nombre que no existe, de un campo que no está o de un método sin self."""
    m = re.search(r"name '(\w+)' is not defined|(?:local|free) variable '(\w+)'", e["msg"])
    if e["type"] in ("NameError", "UnboundLocalError") and m:
        x = m[1] or m[2]
        return _Nombres(codigo, e["line"], e.get("vale", {})).busca(x, not m[1])
    m = re.match(r"'(\w+)' object has no attribute '(\w+)'", e["msg"]) if e["type"] == "AttributeError" else None
    if m:
        dice = _Nombres(codigo, e["line"], {}).campo(m[1], m[2])
        return f"un {m[1]} no tiene «{m[2]}»: {dice}" if dice else ""
    if e["type"] == "TypeError":
        m = re.match(r"(?:\w+\.)*(\w+)\(\) takes (\d+) positional arguments? but (\d+) (?:was|were) given", e["msg"])
        if m and int(m[3]) == int(m[2]) + 1:
            return _Nombres(codigo, e["line"], {}).sin_self(m[1])
        m = re.match(r"(\w+)\(\) takes no arguments", e["msg"])
        if m:
            n = _Nombres(codigo, e["line"], {})
            c = next((x for x in n.nodos if isinstance(x, ast.ClassDef) and x.name == m[1]), None)
            return f"{m[1]}() no espera nada: " + (n.mal_empieza(c) or "a la clase le falta un __init__(self, …) que lo reciba") if c else ""
    return ""


def de_python(e: Dict[str, Any], codigo: str) -> str:
    """Qué ha fallado en la línea `e["line"]`, con lo que valía cada cosa en `e["vale"]`. "" si no se sabe."""
    if e["type"] not in ("IndexError", "KeyError", "ZeroDivisionError", "TypeError", "AttributeError", "ValueError") or not e.get("vale") or not e.get("line"):
        return ""
    c = _Cuentas(codigo, e["vale"], e["type"], e["msg"], e.get("donde", ""))
    dicen: List[str] = []
    for n, duda in _raices(c.arbol.body, e["line"]):
        c.duda = int(duda)
        try:
            c.vale(n)
        except Falla as f:
            if not duda:
                return str(f)
            dicen.append(str(f))
    dicen = list(dict.fromkeys(dicen + c.dudosas)) * (not c.no_se)
    return dicen[0] if len(dicen) == 1 else ""
