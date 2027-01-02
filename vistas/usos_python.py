"""usos_python.py — un programa de Python → los sucesos que entiende hechos.py."""
from __future__ import annotations

import ast
import re
from typing import Dict, List, Optional, Sequence, Set, Tuple

from .hechos import Acceso, Suceso, Uso, reunir

_COMPARA = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}
_OPERA = {ast.Add: "+=", ast.Sub: "-=", ast.Mult: "*=", ast.FloorDiv: "//=", ast.Div: "/=", ast.RShift: ">>=", ast.LShift: "<<=",
          ast.BitAnd: "&=", ast.BitOr: "|=", ast.BitXor: "^=", ast.Mod: "%="}


def texto(n: ast.AST) -> str:
    return ast.unparse(n).replace(" ", "").replace("self.", "")


def _orden(s: Optional[ast.Slice], reves: bool) -> Optional[Tuple[str, int]]:
    """X[a:b:c] → en qué posición empieza y cuánto avanza, también si se recorre del revés. None si no se sabe."""
    desde, hasta, paso = s and s.lower, s and s.upper, 1
    if s and s.step is not None:
        try:
            paso = ast.literal_eval(s.step)
        except ValueError:
            return None
    if not isinstance(paso, int) or not paso or reves and abs(paso) != 1:
        return None
    if reves and paso == 1:
        return (f"({texto(hasta)})-1" if hasta else "-1"), -1
    if reves:
        return ("0", 1) if not desde and not hasta else None
    return (texto(desde) if desde else "0" if paso > 0 else "-1"), paso


class _Lector(ast.NodeVisitor):
    def __init__(self) -> None:
        self.sucesos: List[Suceso] = []
        self.clase = ""
        self.params: Dict[str, Tuple[List[str], int]] = {}
        self.recuerdan: Set[str] = set()                                   # las funciones con @cache o @lru_cache(…)
        self.tipos: Set[str] = set()                                       # las clases del programa, y lo que hace namedtuple(…)
        self.bucle: Optional[Tuple[int, int]] = None                       # el más exterior de los bucles en los que se está
        self.vuelta: Optional[Tuple[int, int]] = None                      # y el más interior
        self.por: List[str] = []                                           # las variables de los «for» en los que se está, de fuera adentro
        self.funcion = (0, 10**9)

    def clave(self, n: ast.AST) -> Optional[str]:
        """parent → 'parent';  self.parent, dentro de la clase DSU → 'DSU.parent';  d.parent → '.parent'."""
        if isinstance(n, ast.Name):
            return n.id
        if isinstance(n, ast.Attribute):
            return f"{self.clase if isinstance(n.value, ast.Name) and n.value.id == 'self' else ''}.{n.attr}"
        return None

    def acceso(self, n: ast.AST) -> Optional[Acceso]:
        idx: List[str] = []
        linea = getattr(n, "lineno", 0)
        while isinstance(n, ast.Subscript):
            idx.insert(0, self.indice(n.slice))
            n = n.value
        return self.en(n, idx, linea) if idx else None

    def indice(self, n: ast.AST) -> str:
        """d[Casilla(f, c)] es d[(f, c)]: la clave es una pareja con nombre."""
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in self.tipos and len(n.args) > 1 and not n.keywords and not any(isinstance(a, ast.Starred) for a in n.args):
            return f"({','.join(map(texto, n.args))})"
        return texto(n)

    def en(self, n: ast.AST, idx: List[str], linea: int = 0) -> Optional[Acceso]:
        """El acceso a la estructura que nombra `n`, o None si no es un nombre."""
        k = self.clave(n)
        return Acceso(k, idx, self.bucle or self.funcion, self.funcion, linea, self.de_quien(n)) if k else None

    def de_quien(self, n: ast.AST) -> str:
        """El campo de un objeto, con el objeto: self.t, otro.t, self.bit.t… «?» si no es uno con nombre, v[i].t. De una variable, nada."""
        if not isinstance(n, ast.Attribute):
            return ""
        pref = n.value.id if isinstance(n.value, ast.Name) else self.de_quien(n.value)
        return f"{pref}.{n.attr}" if pref and pref != "?" else "?"

    def dentro(self, n: Optional[ast.AST]) -> List[Acceso]:
        res = []
        for x in ast.walk(n) if n is not None else []:
            if isinstance(x, ast.Subscript):
                a = self.acceso(x)
                if a:
                    res.append(a)
        return res

    def anota(self, que: str, **k) -> None:
        self.sucesos.append(Suceso(que, **k))

    def _asigna(self, destino: ast.AST, op: str, valor: ast.AST, juntos: Sequence[str] = ()) -> None:
        if isinstance(destino, (ast.Tuple, ast.List)):
            if isinstance(valor, (ast.Tuple, ast.List)) and len(valor.elts) == len(destino.elts):
                if len(destino.elts) == 2 and [texto(d) for d in destino.elts] == [texto(v) for v in valor.elts][::-1]:      # a[i], a[j] = a[j], a[i]
                    for d in destino.elts:
                        a = self.acceso(d)
                        if a:
                            self.anota("metodo", acceso=a, nombre="swap", texto=texto(valor.elts[0]))
                for d, v in zip(destino.elts, valor.elts):
                    self._asigna(d, op, v)
            else:                                 # d, u = heappop(pq): los dos salen de ahí
                for d in destino.elts:
                    if isinstance(d, ast.Name):
                        self._asigna(d, op, valor, [x.id if isinstance(x, ast.Name) else "_" for x in destino.elts])
            return
        k = dict(op=op, texto=texto(valor), dentro=self.dentro(valor), linea=getattr(destino, "lineno", 0), funcion=self.funcion, vuelta=self.vuelta or self.funcion)
        if isinstance(destino, ast.Name):
            self.anota("asigna", nombre=destino.id, nombres=list(juntos), **k)
        elif isinstance(destino, ast.Attribute) and isinstance(destino.value, ast.Name) and destino.value.id == "self":      # self.ultimo = v: un campo suyo es una variable más
            self.anota("asigna", nombre=destino.attr, nombres=list(juntos), **k)
        elif isinstance(destino, ast.Subscript):
            a = self.acceso(destino)
            if a:
                self.anota("asigna", acceso=a, destino=texto(destino), **k)
        elif isinstance(destino, ast.Attribute) and self.acceso(destino.value):
            self.anota("campo", acceso=self.acceso(destino.value), destino=texto(destino), **k)

    def visit_ClassDef(self, n: ast.ClassDef) -> None:
        antes, self.clase = self.clase, n.name
        self.generic_visit(n)
        self.clase = antes

    def visit_Assign(self, n: ast.Assign) -> None:
        for d in n.targets:
            self._asigna(d, "=", n.value)
            k = self.clave(d)
            v = texto(n.value)
            if k and v.startswith(("list(range(", "[*range(")) or k and v.startswith("[") and v.split("for")[0].strip("[") == (v.split("for")[1].split("in")[0] if "for" in v else "?"):
                self.anota("metodo", acceso=self.en(d, []), nombre="iota")
        self.generic_visit(n)

    def visit_AugAssign(self, n: ast.AugAssign) -> None:
        self._asigna(n.target, _OPERA.get(type(n.op), "?="), n.value)
        self.generic_visit(n)

    def visit_NamedExpr(self, n: ast.NamedExpr) -> None:
        self._asigna(n.target, "=", n.value)
        self.generic_visit(n)

    def visit_Compare(self, n: ast.Compare) -> None:
        for a, op, b in zip([n.left, *n.comparators], n.ops, n.comparators):
            for x, y in ((a, b), (b, a)):
                if isinstance(x, ast.Subscript) and type(op) in _COMPARA:
                    ac = self.acceso(x)
                    if ac:
                        self.anota("compara", acceso=ac, op=_COMPARA[type(op)], texto=texto(y))
        self.generic_visit(n)

    def _recorre(self, destino: ast.AST, donde: ast.AST, hasta: int = 0, reves: bool = False) -> None:
        """`hasta`: última línea del bucle; 0 si no es uno de verdad (una comprensión) o si no se sabe en qué orden va."""
        numerado = False
        while isinstance(donde, ast.Call) and donde.args and isinstance(donde.func, ast.Name) and donde.func.id in ("enumerate", "sorted", "reversed", "list", "zip"):
            if donde.func.id == "zip":            # for x, y in zip(a, b): cada nombre va por su lista
                if isinstance(destino, ast.Tuple) and len(destino.elts) == 2 and numerado:
                    destino = destino.elts[1]
                if isinstance(destino, ast.Tuple) and len(destino.elts) == len(donde.args):
                    for d, x in zip(destino.elts, donde.args):
                        self._recorre(d, x, hasta, reves)
                return
            numerado |= donde.func.id == "enumerate"
            reves ^= donde.func.id == "reversed"
            hasta = 0 if donde.func.id == "sorted" else hasta
            donde = donde.args[0]
        if isinstance(donde, (ast.Tuple, ast.List)) and isinstance(destino, ast.Name):      # for h in (2 * i + 1, 2 * i + 2)
            for x in donde.elts:
                self._asigna(destino, "=", x)
            return
        if isinstance(donde, ast.Call) and isinstance(donde.func, ast.Attribute) and donde.func.attr in ("items", "keys") and not donde.args:
            donde = donde.func.value
        trozo = isinstance(donde, ast.Subscript) and isinstance(donde.slice, ast.Slice)
        orden = _orden(donde.slice if trozo else None, reves)
        donde = donde.value if trozo else donde               # for x in X[1:]: lo que se recorre es X
        if numerado and isinstance(destino, ast.Tuple) and len(destino.elts) == 2:
            destino = destino.elts[1]
        nombres = [x.id for x in ast.walk(destino) if isinstance(x, ast.Name)]                 # for v, w in adj[u]: el nodo es v
        a = self.acceso(donde) or self.en(donde, [])
        if a:
            self.anota("recorre", acceso=a, nombre=nombres[0] if nombres else "", nombres=nombres, linea=getattr(destino, "lineno", 0), hasta=hasta if orden else 0, orden=orden or ("0", 1))

    def _bucle(self, n: ast.AST) -> None:
        antes, self.vuelta = (self.bucle, self.por, self.vuelta), (n.lineno, n.end_lineno)
        self.bucle = self.bucle or self.vuelta
        if isinstance(n, ast.For):
            self._recorre(n.target, n.iter, n.end_lineno)
            self.por = [*self.por, *(x.id for x in ast.walk(n.target) if isinstance(x, ast.Name))]
        self.generic_visit(n)
        self.bucle, self.por, self.vuelta = antes

    visit_For = visit_While = _bucle

    def visit_comprehension(self, n: ast.comprehension) -> None:
        self._recorre(n.target, n.iter)
        self.generic_visit(n)

    def _recuerda(self, nombre: str, args: List[str], linea: int) -> None:
        """f(i - 1, j), con un @cache, mira lo que recuerda en esa casilla."""
        if args:
            self.anota("accede", acceso=Acceso(f"{nombre}()", [args[0] if len(args) == 1 else f"({','.join(args)})"], self.bucle or self.funcion, self.funcion, linea))

    def visit_Subscript(self, n: ast.Subscript) -> None:
        a = self.acceso(n)
        if a:
            self.anota("accede", acceso=a)
        self.generic_visit(n)

    def visit_FunctionDef(self, n: ast.FunctionDef) -> None:
        antes, self.funcion, self.bucle, self.por, self.vuelta = (self.funcion, self.bucle, self.por, self.vuelta), (n.lineno, n.end_lineno), None, [], None
        if n.name in self.recuerdan:              # lo que recuerda es una tabla más, f(), y se está rellenando la casilla de sus parámetros
            self._recuerda(n.name, [a.arg for a in n.args.args if a.arg != "self"], 0)
        self.generic_visit(n)
        self.funcion, self.bucle, self.por, self.vuelta = antes

    def visit_Call(self, n: ast.Call) -> None:
        f = n.func
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ("heapq", "hq"):
            nombre = f.attr
        elif isinstance(f, ast.Name) and f.id.startswith("heap"):
            nombre = f.id
        else:
            nombre = ""
        if nombre and n.args and self.clave(n.args[0]):
            self.anota("metodo", acceso=self.en(n.args[0], []), nombre="heapq", texto=",".join([nombre, *map(texto, n.args[1:])]), linea=n.lineno)
        elif isinstance(f, ast.Attribute):
            a = self.acceso(f.value) or self.en(f.value, [])
            if a:
                self.anota("metodo", acceso=a, nombre=f.attr, texto=",".join(map(texto, n.args)), linea=n.lineno)
        nom = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
        if nom in self.recuerdan and not n.keywords and not any(isinstance(a, ast.Starred) for a in n.args):
            self._recuerda(nom, [texto(a) for a in n.args], n.lineno)
        params, linea = self.params.get(nom, ([], 0))
        if self.por and linea and linea == self.funcion[0]:
            self.anota("rama", nombres=list(self.por), linea=linea, desde=n.lineno, funcion=self.funcion)
        for p, v in zip(params, n.args):
            self.anota("llama", nombre=p, op="=", texto=texto(v), dentro=self.dentro(v), linea=linea, desde=n.lineno, funcion=self.funcion)
        self.generic_visit(n)


def usos(codigo: str) -> Dict[str, Uso]:
    try:
        arbol = ast.parse(codigo)
    except (SyntaxError, ValueError):
        return {}
    v = _Lector()
    for n in ast.walk(arbol):                     # primero los parámetros: se puede llamar antes de definir
        if isinstance(n, ast.FunctionDef):
            v.params[n.name] = ([a.arg for a in n.args.args if a.arg != "self"], n.lineno)
            if any(re.match(r"(functools\.)?(lru_)?cache\b", ast.unparse(d)) for d in n.decorator_list):
                v.recuerdan.add(n.name)
        elif isinstance(n, ast.ClassDef):
            v.tipos.add(n.name)
        elif isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and texto(n.value.func).split(".")[-1] == "namedtuple":
            v.tipos |= {texto(d) for d in n.targets}
    v.visit(arbol)
    return reunir(v.sucesos, codigo)
