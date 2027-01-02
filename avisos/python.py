"""avisos/python.py — los despistes de Python, leyendo el código y, cuando hace falta, mirando lo que valía cada cosa."""
from __future__ import annotations

import ast
import re
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Sequence, Set, Tuple

from . import Aviso
from .estado import se_salta_otro_igual

_CAMBIAN = {"sort", "append", "extend", "reverse", "insert", "remove", "clear", "add", "discard", "update", "appendleft", "extendleft", "rotate"}      # y devuelven None
_QUITAN = {"pop", "popleft", "popitem"}
_DE_UN_TEXTO = {"replace", "strip", "rstrip", "lstrip", "lower", "upper", "split", "join", "title", "capitalize", "zfill", "swapcase", "startswith", "endswith"}
_DAN_OTRO = {"sorted", "reversed", "max", "min", "sum", "abs", "len", "int", "str", "list", "set", "tuple", "map", "filter", "round", "enumerate", "zip"}
_BUCLES = (ast.For, ast.While)
_FUNCIONES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
_NUMERO = re.compile(r"-?\d{16,}|-?∞|NaN")                                # los que en la traza van como texto: los enormes y los infinitos
_VALE_MUCHO = 2 ** 53                                                     # a partir de aquí, un float no distingue un entero del siguiente


def _texto(n: Optional[ast.AST]) -> str:
    return ast.unparse(n) if n is not None else ""


def _nombre(n: Optional[ast.AST]) -> str:
    """res, o self.res."""
    if isinstance(n, ast.Name):
        return n.id
    return f"self.{n.attr}" if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "self" else ""


def _es_metodo(n: ast.AST, cuales: Iterable[str]) -> bool:
    return isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in cuales


def _llama_a(n: ast.AST, *cuales: str) -> bool:
    return isinstance(n, ast.Call) and _texto(n.func) in cuales


class _Programa:
    def __init__(self, codigo: str, t: Dict[str, Any]) -> None:
        self.t = t
        self.codigo, self.lineas, self.arbol, self.error = codigo, codigo.split("\n"), ast.parse(codigo), t.get("error") or {}
        self.nodos = list(ast.walk(self.arbol))
        self.padre: Dict[ast.AST, ast.AST] = {h: n for n in self.nodos for h in ast.iter_child_nodes(n)}
        self.funciones = {n.name: n for n in self.arbol.body if isinstance(n, ast.FunctionDef)}
        self.suyos = {n.name for n in self.nodos if isinstance(n, (ast.FunctionDef, ast.ClassDef))} | {x.asname or x.name for n in self.nodos if isinstance(n, ast.ImportFrom) for x in n.names}
        # El último que ha tenido cada variable que se ve, y las que en algún momento han sido otra cosa que un texto.
        self.valores = {n[:-2] if n.endswith("[]") else n: v for p in t.get("pasos", []) for n, v in p.get("cambia", {}).items() if v not in (None, "", [], {})}
        self.no_texto = {n for p in t.get("pasos", []) for n, v in p.get("cambia", {}).items() if not isinstance(v, str) or _NUMERO.fullmatch(v)}

    def funcion(self, n: ast.AST) -> ast.AST:
        """La función en la que está, o el programa entero."""
        while n in self.padre:
            n = self.padre[n]
            if isinstance(n, _FUNCIONES):
                return n
        return self.arbol

    def encima(self, n: ast.AST, hasta: ast.AST) -> Iterator[ast.AST]:
        while n in self.padre and self.padre[n] is not hasta:
            n = self.padre[n]
            yield n

    def bloque(self, n: ast.stmt) -> List[ast.stmt]:
        """Las instrucciones que van con ella."""
        de = self.padre.get(n)
        return next((b for b in (getattr(de, c, None) for c in ("body", "orelse", "finalbody")) if isinstance(b, list) and n in b), [n])

    def lee(self, donde: ast.AST, x: str) -> List[ast.Name]:
        return [n for n in ast.walk(donde) if isinstance(n, ast.Name) and n.id == x and isinstance(n.ctx, ast.Load)]

    def pone(self, donde: ast.AST, x: str) -> List[ast.Name]:
        return [n for n in ast.walk(donde) if isinstance(n, ast.Name) and n.id == x and isinstance(n.ctx, (ast.Store, ast.Del))]


# ── Lo que se escribe y no hace nada ──────────────────────────────────────────
def _sueltas(p: _Programa) -> Iterator[Aviso]:
    for n in p.nodos:
        if isinstance(n, ast.UnaryOp) and isinstance(n.operand, ast.UnaryOp) and type(n.op) is type(n.operand.op) and isinstance(n.op, (ast.UAdd, ast.USub)):
            signo = "+" if isinstance(n.op, ast.UAdd) else "-"
            yield n.lineno, f"en Python no hay {signo * 2}: es {_texto(n.operand.operand)} {signo}= 1", None
        if not isinstance(n, ast.Expr):
            continue
        v = n.value
        if isinstance(v, ast.Compare):
            yield n.lineno, "aquí solo se compara, y no se guarda nada" + (": ¿era un solo =?" if isinstance(v.ops[0], ast.Eq) else ""), None
        elif isinstance(v, ast.Attribute) and v.attr in _CAMBIAN | _QUITAN or isinstance(v, ast.Name) and (v.id in p.funciones or v.id in ("print", "input", "exit", "quit") and v.id not in p.suyos):
            yield n.lineno, f"sin los paréntesis no se llama: {_texto(v)}()", None
        elif isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id in _DAN_OTRO and v.func.id not in p.suyos and v.args:
            arregla = f": {_texto(v.args[0])}.sort()" if v.func.id == "sorted" and isinstance(v.args[0], ast.Name) else ". Y map no hace nada hasta que se recorre" if v.func.id == "map" else f": x = {v.func.id}(…)"
            yield n.lineno, f"lo que da {v.func.id}(…) no se guarda en ningún sitio{arregla}", None
        elif _es_metodo(v, _DE_UN_TEXTO) and v.func.attr not in p.suyos:
            de = _texto(v.func.value)
            yield n.lineno, f"{v.func.attr}() no cambia el texto: da otro, y aquí no se guarda" + (f". {de} = {de}.{v.func.attr}(…)" if len(de) < 20 else ""), None


def _de_nada(p: _Programa) -> Iterator[Aviso]:
    """a = a.sort() deja None en a. Si el método es de una clase suya, puede devolver algo."""
    for n in p.nodos:
        if isinstance(n, ast.Assign) and _es_metodo(n.value, _CAMBIAN) and n.value.func.attr not in p.suyos and _nombre(n.targets[0]) and isinstance(n.value.func.value, (ast.Name, ast.Attribute, ast.Subscript)):
            metodo = n.value.func.attr
            if metodo in ("sort", "append", "extend", "reverse", "clear", "discard") or isinstance(p.valores.get(_nombre(n.value.func.value)), (list, dict)):
                yield n.lineno, f"{metodo}() no devuelve nada: {_nombre(n.targets[0])} se queda en None", None


def _sin_llamar(p: _Programa) -> Iterator[Aviso]:
    """Se escribe main() y no se llama: no hace nada, y tampoco falla."""
    clases = {n.name for n in p.arbol.body if isinstance(n, ast.ClassDef)}
    for n in p.arbol.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        if not isinstance(n, (ast.Assign, ast.AnnAssign)) or any(isinstance(x, ast.Call) and _texto(x.func) in clases | set(p.funciones) for x in ast.walk(n)):
            return                                                        # hace algo más que preparar lo que usan las funciones
    if p.funciones and "Solution" not in clases:
        cual = next((n for n in p.funciones.values() if n.name in ("main", "solve")), [*p.funciones.values()][-1])
        yield cual.lineno, f"nadie llama a {cual.name}(): falta escribir {cual.name}() al final, sin sangría", None


# ── Listas que son la misma ───────────────────────────────────────────────────
def _es_lista(e: ast.AST) -> bool:
    return isinstance(e, (ast.List, ast.ListComp, ast.Dict, ast.Set, ast.SetComp, ast.DictComp)) or _llama_a(e, "list", "dict", "set", "deque", "collections.deque", "defaultdict", "collections.defaultdict") \
        or isinstance(e, ast.BinOp) and isinstance(e.op, ast.Mult) and (isinstance(e.left, ast.List) or isinstance(e.right, ast.List))


def _cambian_dentro(p: _Programa, x: str, hondo: int = 0) -> List[ast.AST]:
    """Dónde se cambia lo que hay en x (o en x[…], si `hondo` es 1), sin cambiar x por otra."""
    def llega(n: ast.AST) -> bool:
        for _ in range(hondo):
            if not isinstance(n, ast.Subscript):
                return False
            n = n.value
        return _nombre(n) == x
    return [n for n in p.nodos if isinstance(n, ast.Subscript) and isinstance(n.ctx, (ast.Store, ast.Del)) and llega(n.value) or _es_metodo(n, _CAMBIAN | _QUITAN) and llega(n.func.value)
            or isinstance(n, ast.AugAssign) and llega(n.target) and hondo == 0]


def _repetidas(p: _Programa) -> Iterator[Aviso]:
    """[[0] * m] * n: la misma fila n veces. Y a = b = []: la misma lista con dos nombres."""
    for n in p.nodos:
        if not isinstance(n, ast.Assign):
            continue
        v, nombres = n.value, [_nombre(x) for x in n.targets]
        if isinstance(v, ast.BinOp) and isinstance(v.op, ast.Mult):
            e = next((x.elts[0] for x in (v.left, v.right) if isinstance(x, ast.List) and len(x.elts) == 1 and _es_lista(x.elts[0])), None)
            if e is not None and any(x and _cambian_dentro(p, x, 1) for x in nombres):
                yield n.lineno, f"todas las filas son la misma lista: al cambiar una cambian todas. Con [{_texto(e) if len(_texto(e)) < 20 else '…'} for _ in range(…)] hay una de cada", None
        elif len(nombres) > 1 and all(nombres) and _es_lista(v) and sum(bool(_cambian_dentro(p, x)) and len(p.pone(p.arbol, x)) == 1 for x in nombres) > 1:
            yield n.lineno, f"{' y '.join(nombres[:2])} son la misma lista: al cambiar una cambia la otra. Una línea para cada una", None


def _la_misma(p: _Programa) -> Iterator[Aviso]:
    """b = a; b.sort() ordena también a. Y con copia = g[:], las filas siguen siendo las mismas."""
    for n in p.nodos:
        if not (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)):
            continue
        b, v, f = n.targets[0].id, n.value, p.funcion(n)
        if len(p.pone(f, b)) != 1:
            continue
        if isinstance(v, ast.Name) and v.id != b and isinstance(p.valores.get(v.id), list) and len(p.pone(f, v.id)) <= 1:
            for x in p.nodos:
                if _es_metodo(x, ("sort", "reverse")) and _nombre(x.func.value) in (b, v.id) and x.lineno > n.lineno and p.funcion(x) is f:
                    if all(any(y.lineno > x.lineno for y in p.lee(f, z)) for z in (b, v.id)):
                        yield n.lineno, f"{b} y {v.id} son la misma lista, y al ordenar una se ordena la otra: {b} = {v.id}[:]", None
                        break
        de = v.value if isinstance(v, ast.Subscript) and isinstance(v.slice, ast.Slice) and not (v.slice.lower or v.slice.upper) else v.func.value if _es_metodo(v, ("copy",)) else v.args[0] if _llama_a(v, "list") and len(v.args) == 1 else None
        g = _nombre(de)
        if g and isinstance(p.valores.get(g), list) and all(isinstance(x, list) for x in p.valores[g]):
            otro = [x for x in _cambian_dentro(p, b, 1) if x.lineno > n.lineno]
            if otro and any(y.lineno > otro[0].lineno for y in p.lee(f, g)):
                yield n.lineno, f"{b} es otra lista, pero con las mismas filas que {g}: para copiarlo entero, [f[:] for f in {g}]", None


def _compartidas(p: _Programa) -> Iterator[Aviso]:
    """dict.fromkeys(claves, []): la misma lista en todas. Y g.append(fila) en un bucle, con la fila de fuera: la misma en todas."""
    for n in p.nodos:
        if _es_metodo(n, ("fromkeys",)) and len(n.args) == 2 and _es_lista(n.args[1]) and isinstance(p.padre.get(n), ast.Assign) and _cambian_dentro(p, _nombre(p.padre[n].targets[0]), 1):      # type: ignore[attr-defined]
            yield n.lineno, f"todas las claves llevan la misma lista: al cambiar una cambian todas. Con {{k: {_texto(n.args[1])} for k in …}} hay una de cada", None
        if not (_es_metodo(n, ("append",)) and len(n.args) == 1 and isinstance(n.args[0], ast.Name)):
            continue
        g, fila, f = _nombre(n.func.value), n.args[0].id, p.funcion(n)
        bucle = next((x for x in p.encima(n, f) if isinstance(x, _BUCLES)), None)
        crea = [x for x in p.nodos if isinstance(x, ast.Assign) and _nombre(x.targets[0]) == fila and p.funcion(x) is f]
        if g and g != fila and bucle is not None and len(p.pone(f, fila)) == 1 and len(crea) == 1 and _es_lista(crea[0].value) and not any(x is crea[0] for x in ast.walk(bucle)) and not _cambian_dentro(p, fila) \
                and any(isinstance(x, ast.Subscript) for x in _cambian_dentro(p, g, 1)):
            yield n.lineno, f"todas las filas son la misma lista, {fila}: al cambiar una cambian todas. Con {g}.append({fila}[:]) hay una de cada", None


def _por_defecto(p: _Programa) -> Iterator[Aviso]:
    """def f(x, ya=[]): esa lista es la misma en todas las llamadas."""
    for f in p.nodos:
        if not isinstance(f, ast.FunctionDef):
            continue
        ps = [*f.args.posonlyargs, *f.args.args]
        for a, d in zip(ps[len(ps) - len(f.args.defaults):], f.args.defaults):
            if not (isinstance(d, (ast.List, ast.Set)) or _llama_a(d, "list", "set")) or not any(p.funcion(x) is f for x in _cambian_dentro(p, a.arg)) or p.pone(f, a.arg):
                continue
            i = ps.index(a) - (ps[0].arg == "self")
            fuera = [c for c in p.nodos if isinstance(c, ast.Call) and _texto(c.func) in (f.name, "self." + f.name) and len(c.args) <= i and not any(k.arg == a.arg for k in c.keywords) and p.funcion(c) is not f]
            if len(fuera) > 1 or any(isinstance(x, (*_BUCLES, ast.comprehension, ast.ListComp)) for c in fuera for x in p.encima(c, p.arbol)):
                yield f.lineno, f"{a.arg} empieza siendo siempre la misma lista, y guarda lo de la llamada anterior: {a.arg}=None, y dentro, si es None, una nueva", None


def _sin_copiar(p: _Programa) -> Iterator[Aviso]:
    """res.append(camino), y camino sigue cambiando: en res está muchas veces la misma lista."""
    for n in p.nodos:
        if not (_es_metodo(n, ("append", "add")) and len(n.args) == 1 and isinstance(n.args[0], ast.Name)):
            continue
        r, c, f = _nombre(n.func.value), n.args[0].id, p.funcion(n)
        hay = p.valores.get(r)
        if not r or r == c or not isinstance(hay, list) or len(hay) < 2 or not all(isinstance(x, list) and x == hay[0] for x in hay):
            continue
        bucle = next((x for x in p.encima(n, f) if isinstance(x, _BUCLES)), f)
        if _cambian_dentro(p, c) and not p.pone(bucle, c):
            yield n.lineno, f"en {r} está {len(hay)} veces la misma lista, que luego sigue cambiando: {r}.append({c}[:])", None


def _mientras_se_recorre(p: _Programa) -> Iterator[Aviso]:
    for n in p.nodos:
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and isinstance(p.valores.get(n.iter.id), list):
            a = n.iter.id
            quita = next((x for q in n.body for x in ast.walk(q) if _es_metodo(x, ("remove", "pop", "insert")) and _nombre(x.func.value) == a), None)
            if quita is not None and not any(isinstance(x, (ast.Break, ast.Return)) for q in n.body for x in ast.walk(q)):
                yield quita.lineno, f"cambia {a} mientras se recorre, y se salta elementos: recorre una copia, for … in {a}[:]", None
        if not (isinstance(n, ast.For) and isinstance(n.target, ast.Name) and _llama_a(n.iter, "range") and len(n.iter.args) == 1):      # type: ignore[attr-defined]
            continue
        i, hasta = n.target.id, n.iter.args[0]                            # type: ignore[attr-defined]
        de = next((x.value for x in p.nodos if isinstance(x, ast.Assign) and _nombre(x.targets[0]) == _nombre(hasta) and len(p.pone(p.funcion(n), _nombre(hasta))) == 1), hasta) if isinstance(hasta, ast.Name) else hasta
        a = _nombre(de.args[0]) if _llama_a(de, "len") and de.args else ""
        dentro = [x for q in n.body for x in ast.walk(q)]
        quita = next((x for x in dentro if _es_metodo(x, ("pop",)) and _nombre(x.func.value) == a and x.args and _nombre(x.args[0]) == i
                      or isinstance(x, ast.Subscript) and isinstance(x.ctx, ast.Del) and _nombre(x.value) == a and _nombre(x.slice) == i), None) if a else None
        if quita is not None and not any(isinstance(x, (ast.Break, ast.Return)) for x in dentro) and (p.error.get("tipo") == "IndexError" or se_salta_otro_igual(p.t, quita.lineno, a, i)):
            yield quita.lineno, f"al quitar {a}[{i}], las de detrás se corren un sitio y {a} se acorta, pero range ya contaba con todas: haz otra lista con las que se quedan", None


# ── Condiciones y cuentas ─────────────────────────────────────────────────────
def _es_texto(p: _Programa, x: ast.AST) -> bool:
    """¿Es siempre un texto? s[i], con s un texto; g[i][j], con g una lista de ellos; o la c de for c in s."""
    v = p.valores.get(_nombre(x))
    if isinstance(v, str):
        return _nombre(x) not in p.no_texto
    if not isinstance(x, ast.Subscript) or isinstance(x.slice, ast.Slice):
        return False
    v, dos = p.valores.get(_nombre(x.value)), isinstance(x.value, ast.Subscript) and not isinstance(x.value.slice, ast.Slice)
    v = p.valores.get(_nombre(x.value.value)) if dos else v               # type: ignore[attr-defined]
    return isinstance(v, str) and not dos and _nombre(x.value) not in p.no_texto or isinstance(v, list) and all(isinstance(y, str) and not _NUMERO.fullmatch(y) for y in v)


def _no_son_iguales(p: _Programa) -> Iterator[Aviso]:
    """if s[i] == 1, con s un texto: no lo es nunca. Y l == "fin", con l una línea de sys.stdin, tampoco: acaba en un salto de línea."""
    de_stdin = {n.target.id: n for n in p.nodos if isinstance(n, ast.For) and isinstance(n.target, ast.Name) and _texto(n.iter) in ("sys.stdin", "stdin")}
    for n in p.nodos:
        if not (isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], (ast.Eq, ast.NotEq))):
            continue
        for x, k in ((n.left, n.comparators[0]), (n.comparators[0], n.left)):
            if not isinstance(k, ast.Constant):
                continue
            if type(k.value) is int and 0 <= k.value <= 9 and _es_texto(p, x):
                yield n.lineno, f"{_texto(x)} es un texto, y nunca es igual a un número: '{k.value}', con comillas, o int({_texto(x)})", None
            if isinstance(k.value, str) and k.value and "\n" not in k.value and isinstance(x, ast.Name) and x.id in de_stdin and len(p.pone(p.arbol, x.id)) == 1 and any(q is n for q in ast.walk(de_stdin[x.id])):
                yield n.lineno, f"{x.id} acaba en un salto de línea, y así nunca es igual: {x.id}.strip()", None


def _no_devuelve(p: _Programa) -> Iterator[Aviso]:
    """print(f(3)), con una f que no tiene ningún return: escribe None."""
    for nombre, f in p.funciones.items():
        suyos = [n for n in ast.walk(f) if p.funcion(n) is f]
        if len(p.pone(p.arbol, nombre)) or f.decorator_list or sum(isinstance(n, ast.FunctionDef) and n.name == nombre for n in p.nodos) > 1 \
                or any(isinstance(n, ast.Return) and n.value is not None or isinstance(n, (ast.Yield, ast.YieldFrom, ast.Raise)) for n in suyos):
            continue
        for c in p.nodos:
            if _llama_a(c, nombre):
                d = p.padre.get(c)
                usa = _llama_a(d, "print", "str", "int", "max", "min", "sum", "len", "abs", "list", "sorted") and c in d.args or isinstance(d, (ast.BinOp, ast.UnaryOp, ast.AugAssign)) \
                    or isinstance(d, ast.Compare) and not isinstance(d.ops[0], (ast.Is, ast.IsNot)) or isinstance(d, (ast.If, ast.While)) and d.test is c      # type: ignore[union-attr]
                if usa:
                    ultima = next((n for n in reversed(f.body) if isinstance(n, (ast.Assign, ast.Expr))), None)
                    que = _nombre(ultima.targets[0]) if isinstance(ultima, ast.Assign) else _texto(ultima.value) if isinstance(ultima, ast.Expr) and not isinstance(ultima.value, (ast.Call, ast.Constant)) else ""
                    yield c.lineno, f"{nombre}() no devuelve nada, y aquí se usa lo que da: le falta un return" + (f" {que}" if que and len(que) < 25 else ""), None


def _condiciones(p: _Programa) -> Iterator[Aviso]:
    for n in p.nodos:
        if isinstance(n, ast.Compare) and len(n.ops) == 2 and isinstance(n.comparators[0], ast.BinOp) and isinstance(n.comparators[0].op, (ast.BitAnd, ast.BitOr)):      # n == 1 | n == 2
            m, signos = n.comparators[0], {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}
            uno, otro = (signos.get(type(o)) for o in n.ops)
            if uno and otro and n.lineno == n.end_lineno and not p.lineas[n.lineno - 1].encode()[:m.col_offset].rstrip().endswith(b"("):      # entre paréntesis, es adrede
                y = isinstance(m.op, ast.BitAnd)
                yield n.lineno, f"en Python, {'&' if y else '|'} va antes que las comparaciones, y aquí se mira {_texto(m)}. Es {_texto(n.left)} {uno} {_texto(m.left)} {'and' if y else 'or'} {_texto(m.right)} {otro} {_texto(n.comparators[1])}", None
        if isinstance(n, ast.Compare):
            if any(isinstance(o, (ast.Is, ast.IsNot)) and isinstance(c, (ast.List, ast.Dict, ast.Set, ast.Tuple)) for o, c in zip(n.ops, n.comparators)):
                vacia = isinstance(n.comparators[0], (ast.List, ast.Dict, ast.Tuple)) and not getattr(n.comparators[0], "elts", getattr(n.comparators[0], "keys", 1))
                yield n.lineno, "«is» mira si es el mismo objeto, y ese es uno nuevo: no lo es nunca. " + (f"Para ver si está vacía, not {_texto(n.left)}" if vacia else "Para ver si vale lo mismo, =="), None
            if any(isinstance(o, (ast.Is, ast.IsNot)) and isinstance(c, ast.Constant) and type(c.value) in (int, str, float) for o, c in zip(n.ops, n.comparators)):
                yield n.lineno, "«is» mira si es el mismo objeto; para ver si vale lo mismo, ==", None
            lados: Sequence[ast.AST] = [] if isinstance(n.ops[0], (ast.Is, ast.IsNot, ast.In, ast.NotIn)) else [n.left, *n.comparators]
        else:
            lados = [n.left, n.right] if isinstance(n, ast.BinOp) else [n.test] if isinstance(n, (ast.If, ast.While)) else n.args if _llama_a(n, "print") else []
        for x in lados:
            if isinstance(x, ast.Name) and x.id in p.funciones and not p.pone(p.arbol, x.id):
                yield x.lineno, f"{x.id} es una función, y le faltan los paréntesis: {x.id}({'…' if p.funciones[x.id].args.args else ''})", None
        prueba = n.test if isinstance(n, (ast.If, ast.While, ast.IfExp)) else None
        for x in ast.walk(prueba) if prueba is not None else []:
            if isinstance(x, ast.BoolOp) and isinstance(x.op, ast.Or) and any(isinstance(y, ast.Compare) for y in x.values):
                suelto = next((y for y in x.values[1:] if isinstance(y, ast.Constant) and y.value and y.value is not True), None)
                igual = next(y for y in x.values if isinstance(y, ast.Compare))
                if suelto is not None:
                    yield x.lineno, f"«or {_texto(suelto)}» es siempre verdad: {_texto(igual)} or {_texto(igual.left)} == {_texto(suelto)}", None
        donde = prueba.operand if isinstance(prueba, ast.UnaryOp) and isinstance(prueba.op, ast.Not) else prueba
        if donde is not None and _es_metodo(donde, ("find", "rfind")) and donde.func.attr not in p.suyos:
            yield donde.lineno, f"{donde.func.attr} da la posición, que puede ser 0, o -1 si no está: mejor con in", None


def _cuentas(p: _Programa) -> Iterator[Aviso]:
    def grande(x: ast.AST) -> bool:
        return any(isinstance(v, int) and abs(v) > _VALE_MUCHO or isinstance(v, str) and re.fullmatch(r"-?\d{17,}", v) is not None for v in (p.valores.get(_nombre(y)) for y in ast.walk(x) if isinstance(y, (ast.Name, ast.Attribute))))
    for n in p.nodos:
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div) and isinstance(n.right, ast.Constant) and isinstance(n.left, ast.BinOp) and isinstance(n.left.op, ast.Pow) and _texto(n.left.right) == "1" and not re.search(r"\*\*\s*\(\s*1\s*/", p.lineas[n.lineno - 1]):
            yield n.lineno, f"primero hace la potencia, y luego divide: {_texto(n.left.left)} ** (1 / {_texto(n.right)})", None
        if _llama_a(n, "print") and "print" not in p.suyos and len(n.args) == 1 and any(k.arg == "sep" for k in n.keywords) and isinstance(p.valores.get(_nombre(n.args[0])), list):
            yield n.lineno, f"sep va entre varias cosas, y esto es una sola lista: print(*{_texto(n.args[0])}, …)", None
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitXor) and isinstance(n.right, ast.Constant) and n.right.value in (2, 3) and not isinstance(n.left, ast.BinOp):
            yield n.lineno, f"en Python, ^ no es la potencia, sino el xor: {_texto(n.left)} ** {_texto(n.right)}", None
        if isinstance(n, ast.Call) and len(n.args) == 1 and isinstance(n.args[0], ast.BinOp):
            f, d = _texto(n.func), n.args[0]
            if f in ("ceil", "math.ceil", "round") and isinstance(d.op, ast.FloorDiv):
                yield n.lineno, f"// ya tira los decimales antes del {f}: ({_texto(d.left)} + {_texto(d.right)} - 1) // {_texto(d.right)}", None
            elif f in ("int", "math.floor", "floor", "math.ceil", "ceil", "round") and isinstance(d.op, ast.Div) and grande(d.left) and isinstance(d.right, (ast.Name, ast.Constant, ast.Attribute)):
                yield n.lineno, f"con números tan grandes, / pierde cifras: {_texto(d.left)} // {_texto(d.right)}" if f in ("int", "math.floor", "floor") else f"con números tan grandes, / pierde cifras: ({_texto(d.left)} + {_texto(d.right)} - 1) // {_texto(d.right)}", None
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.UnaryOp) and isinstance(n.value.op, ast.UAdd) and re.search(r"=\+", p.lineas[n.lineno - 1]):
            yield n.lineno, "=+ no suma, solo guarda: ¿era +=?", None
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.BinOp) and isinstance(n.value.op, ast.Add) and isinstance(n.value.right, ast.BinOp) and isinstance(n.value.right.op, ast.FloorDiv):
            a, b, dos = _texto(n.value.left), _texto(n.value.right.left), _texto(n.value.right.right)
            while_ = next((x for x in p.encima(n, p.arbol) if isinstance(x, ast.While)), None)
            if dos == "2" and a != b and while_ is not None and isinstance(while_.test, ast.Compare) and {a, b} <= {_texto(x) for x in ast.walk(while_.test)}:
                yield n.lineno, f"primero hace {b} // 2 y luego suma: ({a} + {b}) // 2", None
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.endswith("/n") and not isinstance(p.padre.get(n), ast.Expr):
            yield n.lineno, "«/n» son una barra y una n: el salto de línea es \\n", None


# ── Bucles ────────────────────────────────────────────────────────────────────
def _sale(b: Sequence[ast.stmt]) -> bool:
    """¿Al acabar este bloque se sale siempre del bucle?"""
    u = b[-1] if b else None
    return isinstance(u, (ast.Return, ast.Break)) or isinstance(u, ast.If) and bool(u.orelse) and _sale(u.body) and _sale(u.orelse)


def _no_prueba_la_raiz(p: _Programa, dentro: Sequence[ast.AST], n: str, d: str) -> bool:
    """¿Busca un divisor d de n, y en ningún sitio mira aparte si es justo su raíz?"""
    return any(isinstance(y, ast.BinOp) and isinstance(y.op, ast.Mod) and _texto(y.left) == n and _nombre(y.right) == d for y in dentro) \
        and not re.search(rf"(\w+) \* \1 == {n}\b|\b{n} == (\w+) \* \2\b|\*\* 2 == {n}\b|\b{n} // (\w+) [!=]= \3\b|(\w+) [!=]= {n} // \4\b", _texto(p.arbol))


def _bucles(p: _Programa) -> Iterator[Aviso]:
    for n in p.nodos:
        for b in (getattr(n, c, None) for c in ("body", "orelse")) if isinstance(n, ast.stmt) or n is p.arbol else []:
            for x, y in zip(b or [], (b or [])[1:]) if isinstance(b, list) else []:
                if isinstance(x, (ast.Return, ast.Break, ast.Continue)) and not any(isinstance(z, (ast.Yield, ast.YieldFrom)) for z in ast.walk(y)):
                    yield y.lineno, f"aquí no se llega nunca: va detrás de un {type(x).__name__.lower()}", None
        if not isinstance(n, _BUCLES):
            continue
        dentro = [x for q in n.body for x in ast.walk(q)]
        if n.orelse and not any(isinstance(x, (ast.Break, ast.Return)) for x in dentro) and any(isinstance(x, ast.If) for x in n.body):
            yield n.orelse[0].lineno, "este else es del bucle, no del if: se hace siempre al acabar. ¿Le falta sangría?", None
        if isinstance(n, ast.While) and (m := re.match(r"(\w+) \* \1 < (\w+)$", _texto(n.test))) and _no_prueba_la_raiz(p, dentro, m[2], m[1]):
            yield n.lineno, f"si {m[2]} es un cuadrado, no llega a probar su raíz: con 25, no prueba el 5. {m[1]} * {m[1]} <= {m[2]}", None
        if not isinstance(n, ast.For):
            continue
        if isinstance(n.body[-1], ast.Return) and any(isinstance(x, ast.AugAssign) for x in n.body) and not any(isinstance(x, ast.Continue) for x in dentro):
            yield n.body[-1].lineno, "este bucle no da más de una vuelta: el return está dentro, y se sale en la primera. ¿Le sobra sangría?", None
        if _sale(n.body) and any(isinstance(x, ast.If) and any(isinstance(y, ast.Return) for y in ast.walk(x)) for x in n.body) and not any(isinstance(x, ast.Continue) for x in dentro):
            yield n.body[-1].lineno, "este bucle no da más de una vuelta: siempre se sale en la primera. ¿Le sobra sangría al último return?", None
        if _llama_a(n.iter, "range") and "range" not in p.suyos:
            a = n.iter.args
            hasta = re.fullmatch(r"int\((?:math\.)?sqrt\((\w+)\)\)|int\((\w+) \*\* (?:0\.5|\(1 / 2\))\)|(?:math\.)?isqrt\((\w+)\)", _texto(a[1])) if len(a) == 2 and _texto(a[0]) in ("2", "3") else None
            x = next((g for g in hasta.groups() if g), "") if hasta else ""
            if x and _no_prueba_la_raiz(p, dentro, x, _nombre(n.target)):
                yield n.lineno, f"range no llega al último, que es la raíz de {x}: con 25, no prueba el 5. {_texto(a[1])} + 1", None
            if len(a) == 2 and _texto(a[1]) in ("0", "-1"):
                yield n.lineno, f"range({_texto(a[0])}, {_texto(a[1])}) está vacío, porque va hacia arriba: range({_texto(a[0])}, {_texto(a[1])}, -1)", None
            if isinstance(n.target, ast.Name):
                yield from _salta(p, n, n.target.id)


def _salta(p: _Programa, n: ast.For, i: str) -> Iterator[Aviso]:
    """for i in range(n): … i += 1. En C++ se salta una vuelta; en Python, no."""
    for x in (x for q in n.body for x in ast.walk(q) if isinstance(x, ast.AugAssign) and _nombre(x.target) == i and p.funcion(x) is p.funcion(n)):
        if any(isinstance(y, ast.For) and _nombre(y.target) == i for y in p.encima(x, n)):
            continue
        b = p.bloque(x)
        sigue = b[b.index(x) + 1:]
        if sigue and isinstance(sigue[-1], (ast.Continue, ast.Break)):
            luego = [y for q in sigue for y in p.lee(q, i)]
        else:
            otra = next((y for y in p.encima(x, n) if isinstance(y, _BUCLES)), None)
            luego = [y for y in (p.lee(otra, i) if otra is not None else []) if p.padre.get(y) is not x] + [y for q in n.body for y in p.lee(q, i) if y.lineno > x.lineno]
        if not luego and not (sigue and isinstance(sigue[-1], ast.Break)):
            yield x.lineno, f"cambiar {i} no se salta ninguna vuelta: el for le vuelve a dar la que toca. Con while sí", None


# ── Variables que no son la que parece ────────────────────────────────────────
def _se_queda_dentro(p: _Programa) -> Iterator[Aviso]:
    """def pon(a): a = a + [3]. Pasa a ser otra lista, que se pierde al salir. Y a = b; b = a no las cambia: las dos se quedan con b."""
    for f in p.nodos:
        if isinstance(f, ast.FunctionDef) and not any(isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal)) and getattr(n, "value", 1) is not None for n in ast.walk(f)):
            suyos = {a.arg for a in f.args.args}
            u = f.body[-1]
            x = _nombre(u.targets[0]) if isinstance(u, ast.Assign) and len(u.targets) == 1 else ""
            if x in suyos and x != "self" and len(p.pone(f, x)) == 1 and p.lee(u, x) and isinstance(p.valores.get(x), list) | (isinstance(u.value, ast.BinOp) and isinstance(u.value.right, (ast.List, ast.ListComp))) | _llama_a(u.value, "sorted", "list"):      # type: ignore[attr-defined]
                yield u.lineno, f"aquí {x} pasa a ser otra lista, solo de {f.name}(), y la de fuera no cambia: {x}[:] = …, o devuélvela con un return", None
    for n in p.nodos:
        for b in (getattr(n, c, None) for c in ("body", "orelse")):
            for q, r in zip(b, b[1:]) if isinstance(b, list) else []:
                if all(isinstance(z, ast.Assign) and len(z.targets) == 1 for z in (q, r)):
                    a, c = _texto(q.targets[0]), _texto(q.value)
                    if a != c and _texto(r.targets[0]) == c and _texto(r.value) == a and isinstance(q.value, (ast.Name, ast.Subscript, ast.Attribute)):
                        yield r.lineno, f"{a} ya vale lo que {c}, y las dos se quedan igual. Para cambiarlas, {a}, {c} = {c}, {a}", None


def _solo_de_la_funcion(p: _Programa) -> Iterator[Aviso]:
    """total = 0 fuera y total = x dentro de una función, sin global: son dos distintas, y la de dentro no la usa nadie."""
    for f in p.nodos:
        if not isinstance(f, ast.FunctionDef):
            continue
        fuera = p.funcion(f)
        libres = {x for n in ast.walk(f) if isinstance(n, (ast.Global, ast.Nonlocal)) for x in n.names} | {a.arg for a in ast.walk(f.args) if isinstance(a, ast.arg)}
        for n in ast.walk(f):
            if not (isinstance(n, ast.Assign) and p.funcion(n) is f and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)):
                continue
            x = n.targets[0].id
            if x in libres or x.startswith("_") or p.lee(f, x):
                continue
            pone = [y for y in p.pone(fuera, x) if p.funcion(y) is fuera]
            lee = [y for y in p.lee(fuera, x) if p.funcion(y) is not f and (p.funcion(y) is fuera or not p.pone(p.funcion(y), x))]
            if pone and lee and isinstance(p.padre.get(pone[0]), ast.Assign):
                yield n.lineno, f"esta {x} es otra, solo de {f.name}(), y la de fuera no cambia: pon {'global' if fuera is p.arbol else 'nonlocal'} {x} al empezar la función", None
                libres.add(x)


# ── La entrada ────────────────────────────────────────────────────────────────
_LEE = ("input", "sys.stdin.readline", "stdin.readline", "readline")


def _es_entrada(v: ast.AST) -> str:
    """'texto' si es input() tal cual, 'textos' si es input().split(), y '' si no."""
    pelado = v
    while _es_metodo(pelado, ("strip", "rstrip", "lstrip")):
        pelado = pelado.func.value
    if _llama_a(pelado, *_LEE) and len(pelado.args) < 2:
        return "texto"
    if _es_metodo(pelado, ("split",)) and _es_entrada(pelado.func.value) == "texto":
        return "textos"
    return "textos" if _llama_a(v, "list") and v.args and _es_entrada(v.args[0]) == "textos" else ""


def _como_textos(p: _Programa) -> Iterator[str]:
    """Las que se usan como lo que son, un texto o unos cuantos: s[0], for c in s, len(s), s.count("1"), int(s)… Quien hace eso ya lo sabe."""
    for n in p.nodos:
        de: List[ast.AST] = []
        if isinstance(n, ast.Subscript):
            de = [n.value.value] if isinstance(n.value, ast.Subscript) else [n.value] if not isinstance(n.ctx, ast.Store) and not isinstance(p.padre.get(n), ast.Compare) else []
        elif isinstance(n, (ast.For, ast.comprehension)):
            de = [n.iter]
        elif isinstance(n, ast.Attribute) and n.attr != "sort":
            de = [n.value]
        elif isinstance(n, ast.Call) and _texto(n.func) in ("len", "int", "float", "list", "set", "tuple", "reversed", "ord", "Counter", "map", "enumerate", "zip", "str"):
            de = [x for a in n.args for x in ast.walk(a)]
        elif isinstance(n, ast.Compare) and (any(isinstance(o, (ast.In, ast.NotIn)) for o in n.ops) or any(isinstance(c, ast.Constant) and isinstance(c.value, str) for c in [n.left, *n.comparators])):
            de = [n.left, *n.comparators]
        yield from (x.id for x in de if isinstance(x, ast.Name))


def _sin_convertir(p: _Programa) -> Iterator[Aviso]:
    """n = input() y luego n == 3, n * 2 o max(a) con a = input().split(): si lo que había eran números, se están tratando como textos."""
    tipo: Dict[str, str] = {}
    otros: Set[str] = set(_como_textos(p))
    for n in p.nodos:
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
            for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                es = _es_entrada(n.value)
                for x in t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]:
                    if isinstance(x, ast.Name):                          # a, b = input().split(): cada una es un texto
                        suyo = "texto" if es == "textos" and x is not t else es if x is t else ""
                        if suyo and tipo.get(x.id, suyo) == suyo:
                            tipo[x.id] = suyo
                        else:
                            otros.add(x.id)
        elif isinstance(n, (ast.AugAssign, ast.For, ast.comprehension, ast.NamedExpr)):
            otros |= {x.id for x in ast.walk(n.target) if isinstance(x, ast.Name)}
        elif isinstance(n, ast.arg):
            otros.add(n.arg)
    entero = lambda x: isinstance(x, str) and re.fullmatch(r"[-+]?\d+", x.strip()) is not None      # noqa: E731
    son = {n: t for n, t in tipo.items() if n not in otros and n in p.valores and (entero(p.valores[n]) if t == "texto" else isinstance(p.valores[n], (list, tuple)) and all(map(entero, p.valores[n])))}
    solo = lambda x, t: isinstance(x, ast.Name) and son.get(x.id) == t      # noqa: E731
    for n in p.nodos if son else []:
        if isinstance(n, ast.Compare) and len(n.comparators) == 1:
            a, b = n.left, n.comparators[0]
            for x, y in ((a, b), (b, a)):
                if solo(x, "texto") and isinstance(y, ast.Constant) and type(y.value) in (int, float) and isinstance(n.ops[0], (ast.Eq, ast.NotEq)):
                    yield n.lineno, f"{x.id} es un texto, y nunca será igual a {_texto(y)}: ¿int(input())?", None
            if solo(a, "texto") and solo(b, "texto") and isinstance(n.ops[0], (ast.Lt, ast.Gt, ast.LtE, ast.GtE)):
                yield n.lineno, f"{a.id} y {b.id} son textos, y como textos «10» va antes que «9»: ¿falta un int()?", None
            if all(isinstance(x, ast.Subscript) and solo(x.value, "textos") for x in (a, b)) and isinstance(n.ops[0], (ast.Lt, ast.Gt, ast.LtE, ast.GtE)):
                yield n.lineno, f"en {a.value.id} hay textos, no números, y como textos «10» va antes que «9»: list(map(int, …))", None
        elif isinstance(n, ast.BinOp):
            veces = next((x for x, y in ((n.left, n.right), (n.right, n.left)) if solo(x, "texto") and isinstance(y, ast.Constant)), None) if isinstance(n.op, ast.Mult) else None
            if veces is not None:
                yield n.lineno, f"{veces.id} es un texto: * lo repite, no lo multiplica. ¿int(input())?", None
            elif isinstance(n.op, ast.Add) and solo(n.left, "texto") and solo(n.right, "texto"):
                yield n.lineno, f"{n.left.id} y {n.right.id} son textos: + los pega, no los suma. ¿falta un int()?", None
        elif isinstance(n, ast.Call) and not n.keywords:
            quien = n.args[0] if n.args and _llama_a(n, "max", "min", "sorted") else n.func.value if _es_metodo(n, ("sort",)) else None
            if solo(quien, "textos") and sorted(p.valores[quien.id]) != sorted(p.valores[quien.id], key=int):      # con una cifra da igual
                yield n.lineno, f"en {quien.id} hay textos, no números, y como textos «10» va antes que «9»: list(map(int, …))", None


def _de_donde_sale(p: _Programa) -> Iterator[Aviso]:
    """Falla en la línea 17 porque se resta un texto, pero lo que hay que arreglar está en la 2: n = input()."""
    if p.error.get("tipo") != "TypeError":
        return
    linea = p.error["linea"]
    usa = {n.id for n in p.nodos if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.lineno == linea}
    for n in p.nodos:
        if isinstance(n, ast.Assign) and n.lineno < linea and (es := _es_entrada(n.value)):
            nombres = [x.id for t in n.targets for x in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(x, ast.Name)]
            suyos = [x for x in nombres if x in usa and all(m.lineno == n.lineno for m in p.pone(p.arbol, x))]
            if suyos:
                yield n.lineno, f"input() da {'un texto' if es == 'texto' else 'textos'}, y {' y '.join(suyos[:2])} no {'es un número' if len(suyos) == 1 else 'son números'}: " + ("int(input())" if es == "texto" else "map(int, input().split())"), None


def _solo_una_vez(p: _Programa) -> Iterator[Aviso]:
    """a = map(int, …): al recorrerlo por segunda vez ya no queda nada. Y s = input, sin los paréntesis, no lee."""
    for n in p.nodos:
        if not (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)):
            continue
        x, f, v = n.targets[0].id, p.funcion(n), n.value
        usos = p.lee(f, x)
        if _texto(v) in ("input", "sys.stdin.readline") and usos and not any(isinstance(p.padre[u], ast.Call) and p.padre[u].func is u for u in p.lee(p.arbol, x)):      # type: ignore[attr-defined]
            yield n.lineno, f"así no lee nada: a {_texto(v)} le faltan los paréntesis", None
        if not (_llama_a(v, "map", "filter", "zip") or isinstance(v, ast.GeneratorExp)) or v is not None and _llama_a(v) and v.func.id in p.suyos or len(p.pone(f, x)) != 1:      # type: ignore[attr-defined]
            continue
        if any(_llama_a(p.padre[u], "next", "iter") or not isinstance(p.padre[u], (ast.For, ast.comprehension, ast.Call, ast.Starred)) for u in usos):
            continue
        repite = next((u for u in usos if any(isinstance(b, _BUCLES) and not any(q is n for q in ast.walk(b)) and not (isinstance(b, ast.For) and (u is b.iter or p.padre.get(u) is b.iter)) for b in p.encima(u, f))), None)
        if len(usos) > 1 or repite is not None:
            yield n.lineno, f"{x} solo se puede recorrer una vez, y luego está vacío: list({_texto(v.func) if isinstance(v, ast.Call) else ''}(…))", None


def _con_salto(p: _Programa) -> Iterator[Aviso]:
    """input = sys.stdin.readline: lo que lee acaba en \\n, y s == s[::-1] ya no es verdad."""
    for n in p.nodos:
        if not (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)):
            continue
        s, v = n.targets[0].id, n.value
        lista = _llama_a(v, "list") and len(v.args) == 1
        hay = p.valores.get(s)
        if not _llama_a(v.args[0] if lista else v, *_LEE) or not (isinstance(hay, str) and hay.endswith("\n") and len(hay) > 1 or lista and isinstance(hay, list) and hay[-1:] == ["\n"] and len(hay) > 1):
            continue
        for x in p.lee(p.arbol, s):
            y = p.padre[x]
            if isinstance(y, (ast.For, ast.comprehension)) or isinstance(y, ast.Compare) and not any(isinstance(c, ast.Constant) for c in (y.left, *y.comparators)) or _llama_a(y, "len", "list", "set", "sorted", "reversed", "enumerate", "Counter", "zip") \
                    or isinstance(y, ast.Subscript) and (isinstance(y.slice, ast.Slice) or isinstance(y.slice, ast.UnaryOp)):
                yield n.lineno, f"{s} acaba en un salto de línea, porque readline lo deja: {_texto(v.args[0] if lista else v)}.strip()", None
                break


_MIRA: Sequence[Callable[[_Programa], Iterator[Aviso]]] = (_sueltas, _de_nada, _repetidas, _la_misma, _compartidas, _por_defecto, _sin_copiar, _mientras_se_recorre, _condiciones,
                                                             _no_devuelve, _cuentas, _bucles, _se_queda_dentro, _solo_de_la_funcion, _sin_convertir, _no_son_iguales, _de_donde_sale, _solo_una_vez, _con_salto)


def de_python(codigo: str, t: Dict[str, Any], a_medias: bool = False, sin_fallar: Callable[..., Any] = lambda f, *a, **k: f(*a)) -> List[Aviso]:
    """`t`: la traza de haberlo ejecutado. `a_medias`: aún se está escribiendo."""
    p = _Programa(codigo, t)
    res: List[Aviso] = []
    for mira in (*_MIRA, *([] if a_medias else [_sin_llamar])):
        res += sin_fallar(lambda m=mira: list(m(p)), si_falla=[])
    return res
