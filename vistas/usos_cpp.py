"""usos_cpp.py — un programa de C++ ya analizado por libclang → los sucesos que entiende hechos.py."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from clang.cindex import CursorKind as K, TypeKind

from .hechos import Acceso, Suceso, Uso, corchetes, reunir

_STRUCTS = {K.STRUCT_DECL, K.CLASS_DECL, K.CLASS_TEMPLATE, K.CLASS_TEMPLATE_PARTIAL_SPECIALIZATION}
FUNCIONES = {K.FUNCTION_DECL, K.CXX_METHOD, K.CONSTRUCTOR, K.DESTRUCTOR, K.FUNCTION_TEMPLATE}
BUCLES = {K.FOR_STMT, K.CXX_FOR_RANGE_STMT, K.WHILE_STMT, K.DO_STMT}
_REVUELVE = ("next_permutation", "prev_permutation", "reverse", "rotate", "shuffle", "random_shuffle")
_COMPARA = {"==", "!=", "<", ">", "<=", ">="}
_CONTENEDOR = {"push_back", "emplace_back", "pop_back", "push", "pop", "insert", "emplace", "pop_front", "push_front", "erase"}


class _Lector:
    def __init__(self, inst) -> None:
        self.inst, self.raw = inst, inst.raw
        self.sucesos: List[Suceso] = []
        self.bucle = None                                                  # el más exterior de los bucles en los que se está
        self.vuelta = None                                                 # y el más interior
        self.por: List[str] = []                                           # las variables de los «for» en los que se está, de fuera adentro
        self.funcion = (0, 10**9)
        self.lambdas: Dict[Tuple[int, int], Any] = {}                      # dónde se declara el nombre con el que se la llama → la lambda
        self.refs: Dict[Tuple[int, int], Any] = {}                         # int& v = t[u][c]: dónde se declara v → t[u][c]

    def en(self, c, idx: List[str], linea: int = 0) -> Optional[Acceso]:
        """El acceso a la estructura que nombra `c`, o None si no es un nombre."""
        k = self.clave(c)
        return Acceso(k, idx, self.bucle or self.funcion, self.funcion, linea, self.de_quien(c)) if k else None

    def texto(self, c) -> str:
        t = re.sub(rb"\s+", b"", self.raw[c.extent.start.offset:c.extent.end.offset]).decode(errors="replace")
        t = corchetes(t.replace("this->", "").replace("->", "."))
        while t.startswith("(") and t.endswith(")") and self._cierra(t):
            t = t[1:-1]
        return t

    @staticmethod
    def _cierra(t: str) -> bool:
        p = 0
        for i, ch in enumerate(t):
            p += (ch == "(") - (ch == ")")
            if p == 0:
                return i == len(t) - 1
        return False

    @staticmethod
    def pela(c):
        """Quita los envoltorios que mete el compilador: conversiones y paréntesis."""
        while c.kind in (K.UNEXPOSED_EXPR, K.PAREN_EXPR):
            h = list(c.get_children())
            if len(h) != 1:
                break
            c = h[0]
        return c

    def nombre(self, c) -> str:
        """Cómo se llama un miembro o una función. Dentro de una plantilla el compilador no lo dice, porque aún no sabe cuál va a ser: es lo que hay escrito."""
        if c.spelling or c.kind not in (K.MEMBER_REF_EXPR, K.CALL_EXPR):
            return c.spelling
        if c.kind == K.CALL_EXPR:
            return next((y.spelling for x in c.get_children() if x.kind == K.DECL_REF_EXPR for y in x.get_children() if y.kind == K.OVERLOADED_DECL_REF), "")
        m = re.search(r"\w+$", self.texto(c))
        return m.group() if m else ""

    def clave(self, c) -> Optional[str]:
        c = self.pela(c)
        if c.kind == K.DECL_REF_EXPR:
            return c.spelling or None
        if c.kind == K.MEMBER_REF_EXPR and self.nombre(c):
            d = c.referenced
            p = d.semantic_parent if d is not None else None
            return f"{p.spelling if p is not None and p.kind in _STRUCTS and '(' not in p.spelling else ''}.{self.nombre(c)}"
        return None

    def de_quien(self, c) -> str:
        """El campo de un objeto, con el objeto: this.t cuando en un método se escribe t, o.t, this.bit.t… «?» si no es uno con nombre, v[i].t. De una variable, nada."""
        c = self.pela(c)
        if c.kind != K.MEMBER_REF_EXPR:
            return ""
        de = self.pela(next(iter(c.get_children()), c))
        if de == c or de.kind == K.CXX_THIS_EXPR:                          # t a secas no tiene nada delante
            return f"this.{self.nombre(c)}"
        pref = de.spelling if de.kind == K.DECL_REF_EXPR else self.de_quien(de)
        return f"{pref}.{self.nombre(c)}" if pref and pref != "?" else "?"

    def indice(self, c) -> str:
        """d[Casilla(f, c)] es d[Casilla{f, c}], una pareja con nombre, y no lo que devuelve una función."""
        t = self.texto(c)
        m = re.fullmatch(r"(\w+)\((.+)\)", t)
        return f"{m[1]}{{{m[2]}}}" if m and re.sub(r"^const |[\w:]*::| ?&+$", "", c.type.spelling) == m[1] else t

    @staticmethod
    def es_corchete(c) -> bool:
        return c.kind == K.ARRAY_SUBSCRIPT_EXPR or c.kind == K.CALL_EXPR and c.spelling in ("operator[]", "at")

    def acceso(self, c) -> Optional[Acceso]:
        idx: List[str] = []
        c = self.pela(c)
        linea = c.extent.start.line
        while self.es_corchete(c):
            h = list(c.get_children())
            if len(h) < 2:
                return None
            idx.insert(0, self.indice(h[-1]))
            if c.spelling == "at" and h[0].kind == K.MEMBER_REF_EXPR:      # X.at(i): debajo está primero X.at
                h = list(h[0].get_children())
                if not h:
                    return None
            c = self.pela(h[0])
        return self.en(c, idx, linea) if idx else None

    def dentro(self, c) -> List[Acceso]:
        res = []
        for x in c.walk_preorder():
            if self.es_corchete(x):
                a = self.acceso(x)
                if a:
                    res.append(a)
        return res

    def a_quien(self, c):
        """La casilla de la que `c` es otro nombre, o None."""
        c = self.pela(c)
        d = c.referenced if self.refs and c.kind == K.DECL_REF_EXPR else None
        return self.refs.get((d.location.line, d.location.column)) if d is not None else None

    def asigna(self, destino, op: str, valor, linea: int) -> None:
        if valor is not None:                                              # int& v = t[u][c]; … u = v; es u = t[u][c]
            valor = self.a_quien(valor) or valor
        k = dict(op=op, texto=self.texto(valor) if valor is not None else "", dentro=self.dentro(valor) if valor is not None else [], linea=linea, funcion=self.funcion, vuelta=self.vuelta or self.funcion)
        d = self.pela(destino)
        if d.kind == K.CONDITIONAL_OPERATOR:                               # (vale(m) ? lo : hi) = m;
            for h in list(d.get_children())[1:]:
                self.asigna(h, op, valor, linea)
        elif d.kind == K.DECL_REF_EXPR:
            self.sucesos.append(Suceso("asigna", nombre=d.spelling, **k))
            if self.a_quien(d):
                self.asigna(self.a_quien(d), op, valor, linea)
        else:
            a, de = self.acceso(d), list(d.get_children())
            if a:
                self.sucesos.append(Suceso("asigna", acceso=a, destino=self.texto(d), **k))
            elif d.kind == K.MEMBER_REF_EXPR and de and self.acceso(de[0]):
                self.sucesos.append(Suceso("campo", acceso=self.acceso(de[0]), destino=self.texto(d), **k))
            elif d.kind == K.MEMBER_REF_EXPR and (not de or self.pela(de[0]).kind == K.CXX_THIS_EXPR):      # ultimo = v, en un método: un campo suyo es una variable más
                self.sucesos.append(Suceso("asigna", nombre=self.nombre(d), **k))

    def compara(self, izq, op: str, der) -> None:
        for x, y in ((izq, der), (der, izq)):
            a = self.acceso(self.a_quien(x) or x)
            if a:
                self.sucesos.append(Suceso("compara", acceso=a, op=op, texto=self.texto(y)))

    def se_llama(self, quien, valor) -> None:
        """function<int(int)> find = [&](int x) {…}: desde aquí, find(3) es llamar a esa lambda."""
        d = self.pela(quien).referenced if quien.kind != K.VAR_DECL else quien
        if d is not None and self.texto(valor).startswith("["):
            la = next((x for x in valor.walk_preorder() if x.kind == K.LAMBDA_EXPR), None)
            if la is not None:
                self.lambdas[d.location.line, d.location.column] = la

    def mira(self, c) -> None:
        k, linea = c.kind, c.extent.start.line
        antes = self.funcion, self.bucle, self.por, self.vuelta
        if k == K.LAMBDA_EXPR:                                             # [&](auto&& self, int x) {… self(self, x - 1) …}
            self.lambdas.update({(p.location.line, p.location.column): c for p in c.get_children() if p.kind == K.PARM_DECL and self.texto(p).startswith("auto")})
        if k in FUNCIONES or k == K.LAMBDA_EXPR:
            self.funcion, self.bucle, self.por, self.vuelta = (linea, c.extent.end.line), None, [], None
        elif k in BUCLES:
            self.vuelta = (linea, c.extent.end.line)
            self.bucle = self.bucle or self.vuelta
        if k in (K.FOR_STMT, K.CXX_FOR_RANGE_STMT):
            m = re.match(r"for\s*\((?:[^;:=(){}]|::)*?(?:\[([^\]]*)\]|\b(\w+))\s*(?:=|:(?!:)|\{|;)", self.raw[c.extent.start.offset:c.extent.end.offset].decode(errors="replace"))
            self.por = [*self.por, *re.findall(r"\w+", (m.group(1) or m.group(2)) if m else "")]
        if k in (K.BINARY_OPERATOR, K.COMPOUND_ASSIGNMENT_OPERATOR):
            h = list(c.get_children())
            if len(h) == 2:
                op = re.sub(rb"\s+|\)|\(", b"", self.raw[h[0].extent.end.offset:h[1].extent.start.offset]).decode(errors="replace")
                if op == "=" or len(op) in (2, 3) and op.endswith("=") and op not in ("==", "!=", "<=", ">="):
                    self.asigna(h[0], op, h[1], linea)
                elif op in _COMPARA:
                    self.compara(h[0], op, h[1])
        elif k == K.UNARY_OPERATOR:
            t = self.texto(c)
            if t.startswith("++") or t.endswith("++"):
                self.asigna(next(iter(c.get_children())), "++", None, linea)
        elif k == K.DECL_STMT and re.match(rb"(const\s+)?auto\s*&?&?\s*\[", self.raw[c.extent.start.offset:c.extent.end.offset]):      # auto [d, u] = pq.top();
            m = re.match(rb"[^\[]*\[([^\]]*)\]\s*(?:=|\{|\()", self.raw[c.extent.start.offset:c.extent.end.offset])
            v = next((x for x in c.walk_preorder() if x.kind.is_expression() and m and x.extent.start.offset >= c.extent.start.offset + m.end()), None)
            todos = m.group(1).decode(errors="replace").replace(" ", "").split(",") if v is not None else []
            for n in todos:
                self.sucesos.append(Suceso("asigna", nombre=n, op="=", texto=self.texto(v), dentro=self.dentro(v), linea=linea, nombres=todos, funcion=self.funcion))
        elif k == K.VAR_DECL:
            h = [x for x in c.get_children() if x.kind.is_expression()]
            if h and c.spelling:
                self.se_llama(c, h[-1])
                if c.type.kind == TypeKind.LVALUEREFERENCE and self.acceso(h[-1]):
                    self.refs[c.location.line, c.location.column] = h[-1]
                self.sucesos.append(Suceso("asigna", nombre=c.spelling, op="=", texto=self.texto(h[-1]), dentro=self.dentro(h[-1]), linea=linea, funcion=self.funcion))
        elif k == K.FOR_STMT and (it := re.match(r"for\([^;]*?(\w+)=((?:[^;{}]|\{[^;{}]*\})+?)\.c?begin\(\);\1!=\2\.c?end\(\)", self.texto(c)[:400])):
            x = next((y for y in c.walk_preorder() if y.kind == K.MEMBER_REF_EXPR and self.nombre(y) in ("begin", "cbegin")), None)
            de = next(iter(x.get_children()), None) if x is not None else None
            a = de is not None and (self.acceso(de) or self.en(de, []))
            if a:
                self.sucesos.append(Suceso("recorre", acceso=a, nombre="*" + it.group(1), linea=linea))
        elif k == K.CXX_FOR_RANGE_STMT:
            h = list(c.get_children())
            m = re.match(rb"for\s*\(([^:]*?):(?!:)", self.raw[c.extent.start.offset:c.extent.end.offset])
            declara = m.group(1).decode(errors="replace") if m else ""
            quien = re.findall(r"\w+", declara[declara.index("["):]) if "[" in declara else re.findall(r"\w+", declara)[-1:]      # auto [a, b], o lo último: const Punto& q
            for x in h[1:-1] or h[:-1]:
                de = [y for y in x.walk_preorder() if y.kind == K.INIT_LIST_EXPR][-1:]      # for (int h : {2 * i + 1, 2 * i + 2})
                if de and len(quien) == 1:
                    for y in de[0].get_children():
                        self.sucesos.append(Suceso("asigna", nombre=quien[0], op="=", texto=self.texto(y), dentro=self.dentro(y), linea=linea, funcion=self.funcion))
                    break
                a = self.acceso(x) or self.en(x, [])
                if a:
                    self.sucesos.append(Suceso("recorre", acceso=a, nombre=quien[0] if quien else "", nombres=quien, linea=linea, hasta=c.extent.end.line))
                    break
        elif k == K.CALL_EXPR:
            self.llamada(c)
        if self.es_corchete(c):
            a = self.acceso(c)
            if a:
                self.sucesos.append(Suceso("accede", acceso=a))
        for h in c.get_children():
            self.mira(h)
        self.funcion, self.bucle, self.por, self.vuelta = antes

    def llamada(self, c) -> None:
        h = list(c.get_children())
        args = list(c.get_arguments())
        nombre = self.nombre(c)
        if nombre == "operator=" and len(args) == 2:               # structs, strings, pares
            self.se_llama(args[0], args[1])
            self.asigna(args[0], "=", args[1], c.extent.start.line)
        if len(args) == 2 and nombre[8:] in _COMPARA and nombre.startswith("operator"):      # p[x] == x, con textos
            self.compara(args[0], nombre[8:], args[1])
        if h and h[0].kind == K.MEMBER_REF_EXPR:
            metodo, dueno = nombre or self.nombre(h[0]), list(h[0].get_children())
            if dueno and metodo in _CONTENEDOR:
                a = self.acceso(dueno[0]) or self.en(dueno[0], [])
                if a:
                    self.sucesos.append(Suceso("metodo", acceso=a, nombre=metodo, texto=",".join(map(self.texto, args)), linea=c.extent.start.line))
        if nombre in ("swap", "exchange") and len(args) == 2:
            for a in filter(None, map(self.acceso, args)):
                self.sucesos.append(Suceso("metodo", acceso=a, nombre="swap", texto=self.texto(args[1])))
        if nombre in ("iota", "sort", "stable_sort", "make_heap", "push_heap", "pop_heap", *_REVUELVE) and args:
            for x in args[0].walk_preorder():                      # sort(v.begin(), v.end()), sort(a, a + n), sort(g[u].begin(), …)
                a = None if x.kind == K.MEMBER_REF_EXPR and self.nombre(x).endswith("begin") else self.acceso(x) or self.en(x, [])
                if a:
                    self.sucesos.append(Suceso("metodo", acceso=a, nombre="heapq" if "heap" in nombre else "revuelve" if nombre in _REVUELVE else nombre.removeprefix("stable_"), texto=nombre if nombre in _REVUELVE else "", linea=c.extent.start.line))
                    break
        d = c.referenced
        quien = self.pela(args[0] if nombre == "operator()" else h[0]).referenced if args and h else None
        d = self.lambdas.get((quien.location.line, quien.location.column), d) if quien is not None and quien.kind in (K.VAR_DECL, K.PARM_DECL) else d
        if d is not None and d.location.file and d.location.file.name == self.inst.ruta:
            if self.por and d.extent.start.line == self.funcion[0]:
                self.sucesos.append(Suceso("rama", nombres=list(self.por), linea=d.extent.start.line, desde=c.extent.start.line, funcion=self.funcion))
            params = [p.spelling for p in d.get_children() if p.kind == K.PARM_DECL]
            if nombre.startswith("operator") and len(args) > len(params):      # en g(x, y), el primero es la propia g; y en a + b, a
                args = args[1:]
            for p, v in zip(params, args):
                v = self.a_quien(v) or v
                if p:
                    self.sucesos.append(Suceso("llama", nombre=p, op="=", texto=self.texto(v), dentro=self.dentro(v), linea=d.extent.start.line, desde=c.extent.start.line, funcion=self.funcion))


def usos(inst) -> Dict[str, Uso]:
    """`inst` es un Instrumentador que acaba de instrumentar el programa."""
    v = _Lector(inst)
    for c in inst.propios():
        v.mira(c)
    return reunir(v.sucesos, inst.raw.decode(errors="replace"))
