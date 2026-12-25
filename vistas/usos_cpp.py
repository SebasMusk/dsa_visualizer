"""usos_cpp.py — un programa de C++ ya analizado por libclang → los sucesos que entiende hechos.py."""
from __future__ import annotations

import re
from typing import Dict, List, Optional

from clang.cindex import CursorKind as K

from .hechos import Acceso, Suceso, Uso, reunir

_STRUCTS = {K.STRUCT_DECL, K.CLASS_DECL, K.CLASS_TEMPLATE, K.CLASS_TEMPLATE_PARTIAL_SPECIALIZATION}
FUNCIONES = {K.FUNCTION_DECL, K.CXX_METHOD, K.CONSTRUCTOR, K.DESTRUCTOR, K.FUNCTION_TEMPLATE}
BUCLES = {K.FOR_STMT, K.CXX_FOR_RANGE_STMT, K.WHILE_STMT, K.DO_STMT}
_CONTENEDOR = {"push_back", "emplace_back", "pop_back", "push", "pop", "insert", "emplace", "pop_front", "push_front"}


class _Lector:
    def __init__(self, inst) -> None:
        self.inst, self.raw = inst, inst.raw
        self.sucesos: List[Suceso] = []
        self.bucle = None
        self.funcion = (0, 10**9)

    def en(self, clave: str, idx: List[str], linea: int = 0) -> Acceso:
        return Acceso(clave, idx, self.bucle or self.funcion, self.funcion, linea)

    def texto(self, c) -> str:
        t = re.sub(rb"\s+", b"", self.raw[c.extent.start.offset:c.extent.end.offset]).decode(errors="replace")
        t = t.replace("this->", "").replace("->", ".")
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

    def clave(self, c) -> Optional[str]:
        c = self.pela(c)
        if c.kind == K.DECL_REF_EXPR:
            return c.spelling or None
        if c.kind == K.MEMBER_REF_EXPR and c.spelling:
            d = c.referenced
            p = d.semantic_parent if d is not None else None
            return f"{p.spelling if p is not None and p.kind in _STRUCTS and '(' not in p.spelling else ''}.{c.spelling}"
        return None

    @staticmethod
    def es_corchete(c) -> bool:
        return c.kind == K.ARRAY_SUBSCRIPT_EXPR or c.kind == K.CALL_EXPR and c.spelling == "operator[]"

    def acceso(self, c) -> Optional[Acceso]:
        idx: List[str] = []
        c = self.pela(c)
        linea = c.extent.start.line
        while self.es_corchete(c):
            h = list(c.get_children())
            if len(h) < 2:
                return None
            idx.insert(0, self.texto(h[-1]))
            c = self.pela(h[0])
        k = self.clave(c)
        return self.en(k, idx, linea) if k and idx else None

    def dentro(self, c) -> List[Acceso]:
        res = []
        for x in c.walk_preorder():
            if self.es_corchete(x):
                a = self.acceso(x)
                if a:
                    res.append(a)
        return res

    def asigna(self, destino, op: str, valor, linea: int) -> None:
        k = dict(op=op, texto=self.texto(valor) if valor is not None else "", dentro=self.dentro(valor) if valor is not None else [], linea=linea)
        d = self.pela(destino)
        if d.kind == K.DECL_REF_EXPR:
            self.sucesos.append(Suceso("asigna", nombre=d.spelling, **k))
        else:
            a, de = self.acceso(d), list(d.get_children())
            if a:
                self.sucesos.append(Suceso("asigna", acceso=a, destino=self.texto(d), **k))
            elif d.kind == K.MEMBER_REF_EXPR and de and self.acceso(de[0]):
                self.sucesos.append(Suceso("campo", acceso=self.acceso(de[0]), destino=self.texto(d), **k))

    def mira(self, c) -> None:
        k, linea = c.kind, c.extent.start.line
        antes = self.funcion, self.bucle
        if k in FUNCIONES or k == K.LAMBDA_EXPR:
            self.funcion, self.bucle = (linea, c.extent.end.line), None
        elif k in BUCLES and self.bucle is None:
            self.bucle = (linea, c.extent.end.line)
        if k in (K.BINARY_OPERATOR, K.COMPOUND_ASSIGNMENT_OPERATOR):
            h = list(c.get_children())
            if len(h) == 2:
                op = re.sub(rb"\s+|\)|\(", b"", self.raw[h[0].extent.end.offset:h[1].extent.start.offset]).decode(errors="replace")
                if op == "=" or len(op) in (2, 3) and op.endswith("=") and op not in ("==", "!=", "<=", ">="):
                    self.asigna(h[0], op, h[1], linea)
                elif op in ("==", "!=", "<", ">", "<=", ">="):
                    for x, y in ((h[0], h[1]), (h[1], h[0])):
                        a = self.acceso(x)
                        if a:
                            self.sucesos.append(Suceso("compara", acceso=a, op=op, texto=self.texto(y)))
        elif k == K.UNARY_OPERATOR:
            t = self.texto(c)
            if t.startswith("++") or t.endswith("++"):
                self.asigna(next(iter(c.get_children())), "++", None, linea)
        elif k == K.DECL_STMT and re.match(rb"(const\s+)?auto\s*&?&?\s*\[", self.raw[c.extent.start.offset:c.extent.end.offset]):      # auto [d, u] = pq.top();
            m = re.match(rb"[^\[]*\[([^\]]*)\]\s*(?:=|\{|\()", self.raw[c.extent.start.offset:c.extent.end.offset])
            v = next((x for x in c.walk_preorder() if x.kind.is_expression() and m and x.extent.start.offset >= c.extent.start.offset + m.end()), None)
            todos = m.group(1).decode(errors="replace").replace(" ", "").split(",") if v is not None else []
            for n in todos:
                self.sucesos.append(Suceso("asigna", nombre=n, op="=", texto=self.texto(v), dentro=self.dentro(v), linea=linea, nombres=todos))
        elif k == K.VAR_DECL:
            h = [x for x in c.get_children() if x.kind.is_expression()]
            if h and c.spelling:
                self.sucesos.append(Suceso("asigna", nombre=c.spelling, op="=", texto=self.texto(h[-1]), dentro=self.dentro(h[-1]), linea=linea))
        elif k == K.CXX_FOR_RANGE_STMT:
            h = list(c.get_children())
            m = re.match(rb"for\s*\(([^:]*?):(?!:)", self.raw[c.extent.start.offset:c.extent.end.offset])
            declara = m.group(1).decode(errors="replace") if m else ""
            quien = re.findall(r"\w+", declara[declara.index("["):]) if "[" in declara else re.findall(r"\w+", declara)[-1:]      # auto [a, b], o lo último: const Punto& q
            for x in h[1:-1] or h[:-1]:
                de = [y for y in x.walk_preorder() if y.kind == K.INIT_LIST_EXPR][-1:]      # for (int h : {2 * i + 1, 2 * i + 2})
                if de and len(quien) == 1:
                    for y in de[0].get_children():
                        self.sucesos.append(Suceso("asigna", nombre=quien[0], op="=", texto=self.texto(y), dentro=self.dentro(y), linea=linea))
                    break
                a = self.acceso(x) or (self.en(self.clave(x), []) if self.clave(x) else None)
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
        self.funcion, self.bucle = antes

    def llamada(self, c) -> None:
        nombre = c.spelling
        h = list(c.get_children())
        args = list(c.get_arguments())
        if nombre == "operator=" and len(args) == 2:               # structs, strings, pares
            self.asigna(args[0], "=", args[1], c.extent.start.line)
        if h and h[0].kind == K.MEMBER_REF_EXPR:
            metodo, dueno = nombre or h[0].spelling, list(h[0].get_children())
            if dueno and metodo in _CONTENEDOR:
                a = self.acceso(dueno[0]) or (self.en(self.clave(dueno[0]), []) if self.clave(dueno[0]) else None)
                if a:
                    self.sucesos.append(Suceso("metodo", acceso=a, nombre=metodo, texto=",".join(map(self.texto, args))))
        if nombre in ("swap", "exchange") and len(args) == 2:
            for a in filter(None, map(self.acceso, args)):
                self.sucesos.append(Suceso("metodo", acceso=a, nombre="swap", texto=self.texto(args[1])))
        if nombre in ("iota", "sort", "make_heap", "push_heap"):
            for x in c.walk_preorder():
                k = self.clave(x)
                if k and k != nombre:
                    self.sucesos.append(Suceso("metodo", acceso=self.en(k, []), nombre="heapq" if "heap" in nombre else nombre))
                    break
        d = c.referenced
        if d is not None and d.location.file and d.location.file.name == self.inst.ruta:
            params = [p.spelling for p in d.get_children() if p.kind == K.PARM_DECL]
            for p, v in zip(params, args):
                if p:
                    self.sucesos.append(Suceso("llama", nombre=p, op="=", texto=self.texto(v), dentro=self.dentro(v), linea=d.extent.start.line, desde=c.extent.start.line, funcion=self.funcion))


def usos(inst) -> Dict[str, Uso]:
    """`inst` es un Instrumentador que acaba de instrumentar el programa."""
    v = _Lector(inst)
    for c in inst.propios():
        v.mira(c)
    return reunir(v.sucesos, inst.raw.decode(errors="replace"))
