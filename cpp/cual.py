"""cpp/cual.py — en C++, qué trozo de la línea es el que falla: qué índice se sale, qué puntero es nulo, qué cuenta no cabe.

    g[i][j + 1]: j + 1 vale 5, y g[2] tiene 5 (del 0 al 4)

El analizador sabe de qué está hecha la línea, y la traza, lo que valía todo al fallar. Se vuelven a hacer las cuentas en el mismo orden hasta dar con
la que falla. Lo que no se puede saber, como lo que devuelve una función, se deja; y si al final hay dudas, no se dice nada. Lo mismo para Python, en
avisos/cual.py.
"""
from __future__ import annotations

import re
from typing import Any, Dict, Iterator, List, Optional, Tuple

from clang.cindex import CursorKind as K
from clang.cindex import TypeKind as TK

from avisos.cual import NOSE, Falla, corto, de_una_letra, nombra, numero, se_sale
from avisos.estado import Estado, hechas

from .arreglos import SUFIJO
from .sistema import WINDOWS

_FUNCIONES = {K.FUNCTION_DECL, K.CXX_METHOD, K.CONSTRUCTOR, K.DESTRUCTOR, K.FUNCTION_TEMPLATE, K.CONVERSION_FUNCTION}
_LONG = 32 if WINDOWS else 64
_ANCHO = {TK.INT: 32, TK.LONG: _LONG, TK.LONGLONG: 64, TK.SHORT: 16}         # los que se pueden desbordar: con signo
_TIPO = {16: "un short", 32: "un int", 64: "un long long"}
_SIN_SIGNO = {TK.UINT: 32, TK.ULONG: _LONG, TK.ULONGLONG: 64, TK.USHORT: 16, TK.UCHAR: 8, TK.BOOL: 1}
_ENTEROS = {*_ANCHO, *_SIN_SIGNO, TK.CHAR_S, TK.CHAR_U, TK.SCHAR, TK.INT128}
_LETRAS = {TK.CHAR_S, TK.CHAR_U, TK.SCHAR, TK.UCHAR}
_SIN_VALOR = {32: -0x55555556, 64: -0x5555555555555556}                   # lo que hay en la memoria que nadie ha tocado: ver viz.cpp
_BASURA = [int.from_bytes(bytes([b]) * n, "big", signed=True) for b in (0xAA, 0xFE) for n in (4, 8)]      # clang deja una cosa y g++ otra
_A_NADA: Any = type("ANada", (), {"__repr__": lambda self: "→ ¿?"})()     # y en un puntero al que no se le ha dado ningún valor
_NADIE: Any = type("Nadie", (), {"__repr__": lambda self: "¿?"})()        # lo mismo, cuando es eso lo que se busca (ver sin_valor)
_ENVUELVEN = {K.UNEXPOSED_EXPR, K.PAREN_EXPR, K.CSTYLE_CAST_EXPR, K.CXX_STATIC_CAST_EXPR, K.CXX_FUNCTIONAL_CAST_EXPR}
_REFERENCIAS = {K.TYPE_REF, K.TEMPLATE_REF, K.NAMESPACE_REF, K.OVERLOADED_DECL_REF}
_SACAN = {"front", "back", "top", "pop", "pop_back", "pop_front"}
_ELLA = {"queue", "stack", "deque", "priority_queue", "list", "map", "unordered_map", "multimap"}      # la cola está vacía, y el vector, vacío
_COMPARA = {"<": lambda a, b: a < b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b}
_CUENTA = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, "&": lambda a, b: a & b, "|": lambda a, b: a | b, "^": lambda a, b: a ^ b}

# Con qué falla cada cosa, y cómo se empieza a contarlo.
_BUSCA = {"array": {"indice"}, "nulo": {"nulo", "indice", "vacio"}, "fpe": {"cero"}, "desborda": {"cabe"}, "desplaza": {"desplaza"}, "segfault": {"indice", "nulo", "vacio"}, "trap": {"indice", "nulo", "vacio"},
          "trampa": {"indice", "nulo", "vacio", "cero", "cabe", "desplaza"},
          "fin": {"fin"}, "memoria": {"memoria"}, "nadie": {"nadie"}}
_DICE = {"indice": "Índice fuera de rango. ", "nulo": "Has usado un puntero nulo. ", "cero": "División entre cero. ", "cabe": "Desbordamiento. ", "desplaza": "Desplazamiento de bits imposible. ", "vacio": "", "clave": "", "fin": "",
         "memoria": "Pide más memoria de la que hay. ", "nadie": ""}


class _Cuentas:
    def __init__(self, t: Dict[str, Any], inst: Any, busca: set) -> None:
        self.raw, self.fijas, self.e, self.busca = inst.raw, inst.fijas, Estado(t), busca
        self.duda = 0                                                     # si puede que lo que se está mirando no se haya llegado a hacer
        self.no_se = 0                                                    # cuántas de las que podían fallar no se saben: con dudas, puede haber sido una de esas
        self.seguras: List[Falla] = []
        self.dudosas: List[Falla] = []
        self.ahora: Dict[str, Any] = {}                                   # las que han cambiado en lo que va de cuenta: a[i++] + b[i]

    def texto(self, c: Any) -> str:
        return corto(self.raw[c.extent.start.offset:c.extent.end.offset].decode(errors="replace").replace(SUFIJO, ""))

    def falla(self, que: str, de: Any, dice: str) -> Any:
        """`de`: lo que tiene la culpa."""
        if que not in self.busca:
            return NOSE
        f = Falla(_DICE[que] + dice, self.texto(de))
        if not self.duda:
            raise f
        self.dudosas.append(f)
        return NOSE

    def con_dudas(self, *cuales: Any) -> Any:
        self.duda += 1
        for c in cuales:
            self.vale(c)
        self.duda -= 1
        return NOSE

    # ── cuánto vale cada cosa ─────────────────────────────────────────────────
    def vale(self, c: Any) -> Any:
        hace = getattr(self, "_" + c.kind.name, None)
        if hace:
            return hace(c)
        for h in c.get_children():
            if h.kind.is_expression():
                self.vale(h)
        return NOSE

    def pela(self, c: Any) -> Any:
        while c.kind in _ENVUELVEN:
            hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
            if len(hijos) != 1:
                break
            c = hijos[0]
        return c

    def _envuelve(self, c: Any) -> Any:
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if len(hijos) != 1:
            for h in hijos:
                self.vale(h)
            return NOSE
        v = self.vale(hijos[0])
        if isinstance(v, float) and c.type.get_canonical().kind in _ENTEROS:
            return int(v) if abs(v) < 1e18 else NOSE
        return v

    _UNEXPOSED_EXPR = _PAREN_EXPR = _CSTYLE_CAST_EXPR = _CXX_STATIC_CAST_EXPR = _CXX_FUNCTIONAL_CAST_EXPR = _envuelve

    def _INTEGER_LITERAL(self, c: Any) -> Any:
        t = self.texto(c)
        m = re.fullmatch(r"((?:0[xXbB])?[\da-fA-F']+)[uUlLzZ]*", t)
        if m:
            x = m[1].replace("'", "")
            return int(x, 0) if x[:2].lower() in ("0x", "0b") else int(x, 8) if x[0] == "0" and x.isdigit() and x != "0" and not re.search("[89]", x) else int(x) if x.isdigit() else NOSE
        v = self.fijas.get(t)                                             # sale de una macro
        return v if isinstance(v, int) else NOSE

    def _FLOATING_LITERAL(self, c: Any) -> Any:
        try:
            return float(self.texto(c).rstrip("fFlL"))
        except ValueError:
            return NOSE

    def _CHARACTER_LITERAL(self, c: Any) -> Any:
        m = re.fullmatch(r"'(\\?)(.)'", self.texto(c))
        return NOSE if not m else ord(m[2]) if not m[1] else {"n": 10, "t": 9, "0": 0, "r": 13, "\\": 92, "'": 39}.get(m[2], NOSE)

    def _CXX_BOOL_LITERAL_EXPR(self, c: Any) -> Any:
        return self.texto(c) == "true"

    def _CXX_NULL_PTR_LITERAL_EXPR(self, c: Any) -> Any:
        return None

    _GNU_NULL_EXPR = _CXX_NULL_PTR_LITERAL_EXPR

    def _LAMBDA_EXPR(self, c: Any) -> Any:
        return NOSE

    def lee(self, x: str, tipo: Any) -> Any:
        """Lo que vale una variable, como un número si es una letra."""
        k = self.e.nombre(x)
        if k is None:
            v = self.fijas.get(x)
            return v if isinstance(v, (int, float)) else NOSE
        return self.de_la_traza(self.e.v[k], tipo)

    def de_la_traza(self, v: Any, tipo: Any) -> Any:
        que = tipo.get_canonical().kind
        if v == "¿?":
            return _A_NADA if que == TK.POINTER else _SIN_VALOR.get(_ANCHO.get(que, 0), NOSE)
        if isinstance(v, dict) and "@" in v and isinstance(v["@"], list):
            return NOSE
        if isinstance(v, str) and que in _ENTEROS:
            return int(v) if re.fullmatch(r"-?\d{16,}", v) else ord(v) if len(v) == 1 else 0 if not v else NOSE
        if v is None and que != TK.POINTER and not re.search(r"\b(?:unique|shared)_ptr<", tipo.get_canonical().spelling):
            return NOSE
        return v

    def _DECL_REF_EXPR(self, c: Any) -> Any:
        x = c.spelling.replace(SUFIJO, "")
        return self.ahora[x] if x in self.ahora else self.lee(x, c.type) if x else NOSE

    def cambia(self, c: Any, v: Any = NOSE) -> None:
        c = self.pela(c)
        if c.kind == K.UNARY_OPERATOR and self.texto(c).startswith("&"):
            c = self.pela(next(c.get_children()))
        if c.kind == K.DECL_REF_EXPR:
            self.ahora[c.spelling.replace(SUFIJO, "")] = v

    def _MEMBER_REF_EXPR(self, c: Any) -> Any:
        x, hijos = c.spelling.replace(SUFIJO, ""), [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if not hijos or self.pela(hijos[0]).kind == K.CXX_THIS_EXPR:
            return self.lee(x, c.type)
        de = self.camino(hijos[0])
        if de and (k := self.e.nombre(f"{de}.{x}")) is not None and k.endswith("." + x):
            return self.de_la_traza(self.e.v[k], c.type)
        o = self.vale(hijos[0])
        self.no_se += o is NOSE and "nulo" in self.busca and hijos[0].type.get_canonical().kind == TK.POINTER
        if o in (None, _A_NADA) and hijos[0].type.get_canonical().kind == TK.POINTER:
            return self.falla("nulo", hijos[0], self.no_apunta(hijos[0], o) or f"{nombra(self.quien(hijos[0]))} es nulo, y no tiene ningún «{x}»")
        if isinstance(o, dict) and "@" in o:
            o = (self.e.nodos.get(str(o["@"])) or {}).get("c", NOSE)
        if isinstance(o, dict) and x in o:
            return self.de_la_traza(o[x], c.type)
        if isinstance(o, list) and len(o) == 2 and x in ("first", "second"):
            return self.de_la_traza(o[x == "second"], c.type)
        return NOSE

    def camino(self, c: Any) -> str:
        """«g.ady», si no es más que un nombre con sus campos."""
        c = self.pela(c)
        if c.kind == K.DECL_REF_EXPR:
            return c.spelling.replace(SUFIJO, "")
        if c.kind == K.MEMBER_REF_EXPR:
            hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
            de = self.camino(hijos[0]) if hijos and self.pela(hijos[0]).kind != K.CXX_THIS_EXPR else "" if hijos and self.pela(hijos[0]).kind != K.CXX_THIS_EXPR else "."
            return "" if not de else (c.spelling if de == "." else f"{de}.{c.spelling}").replace(SUFIJO, "")
        return ""

    # ── índices ───────────────────────────────────────────────────────────────
    def cuantos(self, c: Any, v: Any) -> Optional[int]:
        """Cuánto mide de verdad. None si la traza no lo dice: de las listas largas solo viaja una parte."""
        c = self.pela(c)
        t = c.type.get_canonical()
        if t.kind == TK.LVALUEREFERENCE:
            t = t.get_pointee().get_canonical()
        if t.kind == TK.CONSTANTARRAY:
            return t.element_count
        m = re.search(r"\barray<.*, (\d+)>$", t.spelling)
        if m:
            return int(m[1])
        k = self.e.nombre(self.camino(c) or "?")
        if k is not None:
            return self.e.mide[k] or (len(v) if len(v) < 400 else None)
        k = self.raiz(c)
        return len(v) if k is not None and "ancho" not in self.e.t["variables"].get(k, ()) and len(v) < 64 else None

    def raiz(self, c: Any) -> Optional[str]:
        """De g[i][j], g."""
        while c.kind in (K.CALL_EXPR, K.ARRAY_SUBSCRIPT_EXPR) and list(c.get_children()):
            c = self.pela(list(c.get_children())[0])
        return self.e.nombre(self.camino(c) or "?")

    def como_mucho(self, c: Any) -> float:
        """Lo que mide la más larga, si es una fila de una tabla de la que solo ha llegado un trozo."""
        c = self.pela(c)
        d = self.e.t["variables"].get(self.raiz(c) or "", {})
        return d.get("n", float("inf")) if self.camino(c) else d.get("ancho", float("inf"))

    def indexa(self, c: Any, base: Any, donde: Any, crea: bool = False) -> Any:
        """base[donde], o base.at(donde)."""
        v, k = self.vale(base), self.vale(donde)
        if isinstance(v, dict) and "@" not in v:                          # un map
            if isinstance(k, (int, str)) and not isinstance(k, bool):
                clave = chr(k) if self.pela(donde).type.get_canonical().kind in _LETRAS and isinstance(k, int) else str(k)
                if clave in v:
                    return self.de_la_traza(v[clave], c.type)
                if len(v) < 300 and not crea:
                    return self.falla("clave", base, f"{self.texto(c)}: no está la clave {clave}. at() no la crea, y [ ] sí")
                if len(v) < 300:                                          # la crea, vacía
                    t = c.type.get_canonical()
                    return 0 if t.kind in _ENTEROS else [] if re.match(r"(?:std::)?(?:__\w+::)?vector<", t.spelling) else NOSE
            return NOSE
        self.no_se += (v is NOSE or k is NOSE) and bool(self.busca & {"indice", "clave"})
        if v is NOSE and isinstance(k, int) and self.pela(base).type.get_canonical().kind == TK.CONSTANTARRAY:      # const int DF[4] = {…}: no se dibuja, pero se sabe cuánto mide
            v = []
        if not isinstance(v, (list, str)) or not isinstance(k, int) or isinstance(k, bool):
            return NOSE
        sin = self.sin_valor(donde, k)
        if sin:
            return self.falla("indice", base, f"{self.texto(c)}: {sin}")
        tam = self.cuantos(base, v)
        if k < 0 or k >= (tam if tam is not None else self.como_mucho(base)):
            letra = self.pela(donde).type.get_canonical().kind in _LETRAS and self.pela(donde).kind != K.CHARACTER_LITERAL
            return self.falla("indice", base, se_sale(self.texto(c), self.texto(donde), k, self.quien(base), tam, isinstance(v, str), False, self.ella(base)) + de_una_letra(self.texto(donde), k, letra))
        return self.de_la_traza(v[k], c.type) if k < len(v) else NOSE

    def ella(self, c: Any) -> bool:
        m = re.match(r"(?:const )?(?:std::)?(?:__\w+::)?(\w+)<", self.pela(c).type.get_canonical().spelling)
        return bool(m) and m[1] in _ELLA                                  # type: ignore[index]

    def quien(self, c: Any) -> str:
        """De qué lista es: g, o la fila g[2] si pone g[i]."""
        c = self.pela(c)
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if c.kind == K.CALL_EXPR and c.spelling == "operator[]" and len(hijos) == 3 or c.kind == K.ARRAY_SUBSCRIPT_EXPR and len(hijos) == 2:
            try:
                k = self.vale(hijos[-1])
            except Falla:
                k = NOSE
            if isinstance(k, int) and self.pela(hijos[-1]).kind != K.CHARACTER_LITERAL:
                return corto(f"{self.quien(hijos[0])}[{k}]")
        return self.texto(c)

    def _ARRAY_SUBSCRIPT_EXPR(self, c: Any) -> Any:
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        return self.indexa(c, *hijos) if len(hijos) == 2 else NOSE

    # ── llamadas ──────────────────────────────────────────────────────────────
    def _CALL_EXPR(self, c: Any) -> Any:
        f, args = c.spelling, list(c.get_arguments())
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if f == "operator[]" and len(args) == 2:
            return self.indexa(c, args[0], args[1], crea=True)
        if f in ("operator*", "operator->") and len(args) == 1 and "_ptr<" in args[0].type.get_canonical().spelling:
            return self.falla("nulo", args[0], f"{nombra(self.quien(args[0]))} es nulo: no apunta a nada") if self.vale(args[0]) is None else NOSE
        metodo = hijos[0] if hijos and hijos[0].kind == K.MEMBER_REF_EXPR else None
        if metodo is not None:
            de = [h for h in metodo.get_children() if h.kind not in _REFERENCIAS]
            if f == "at" and de and len(args) == 1:
                return self.indexa(c, de[0], args[0])
            v = self.vale(de[0]) if de else NOSE
            if v in (None, _A_NADA) and de and de[0].type.get_canonical().kind == TK.POINTER:
                return self.falla("nulo", de[0], self.no_apunta(de[0], v) or f"{nombra(self.quien(de[0]))} es nulo, y no se puede llamar a su {f}()")
            for a in args:
                self.vale(a)
            if f in ("resize", "assign", "reserve") and args:
                self.pide(args[0])
            if de and v in ([], "", {}) and f in ("begin", "rbegin", "cbegin", "end"):
                return self.falla("fin", de[0], f"{nombra(self.quien(de[0]))} está {'vacía' if self.ella(de[0]) else 'vacío'}: {'antes de' if f == 'end' else 'en'} {self.texto(c)} no hay nada")
            if de and isinstance(v, (list, str)) or isinstance(v, dict) and "@" not in v:
                if f in ("size", "length"):
                    tam = self.cuantos(de[0], v)
                    return NOSE if tam is None else tam
                if f == "empty":
                    return not v
                if f in _SACAN and not v:
                    return self.falla("vacio", de[0], f"{nombra(self.quien(de[0]))} está {'vacía' if self.ella(de[0]) else 'vacío'}: {self.texto(c)} no tiene nada que {'quitar' if 'pop' in f else 'dar'}")
                if f in ("front", "back", "top") and isinstance(v, list) and self.cuantos(de[0], v) == len(v):
                    que = self.pela(de[0]).type.get_canonical().spelling
                    return self.de_la_traza(v[0 if f == "front" or "priority_queue<" in que else -1], c.type)
            return NOSE
        vs = [self.vale(a) for a in args]
        if args and "memoria" in self.busca and re.match(r"(?:std::)?(?:__\w+::)?(?:vector|basic_string|deque|valarray|bitset)<", c.type.get_canonical().spelling):
            self.pide(args[0])
        self.cambian(c, args)
        if f == "accumulate" and len(args) > 2 and args[2].type.get_canonical().kind == TK.INT:
            return self.falla("cabe", c, f"accumulate suma en un int, porque empieza en {self.texto(args[2])}. Con {self.texto(args[2])}LL, en un long long" if self.pela(args[2]).kind == K.INTEGER_LITERAL else "accumulate suma en un int, que es lo que se le da para empezar")
        if f in ("max", "min") and len(vs) == 2 and all(type(x) in (int, float) for x in vs):
            return max(vs) if f == "max" else min(vs)
        if f in ("abs", "llabs") and len(vs) == 1 and type(vs[0]) in (int, float):
            return abs(vs[0])
        if len(vs) == 1 and f and c.type.get_canonical().kind != TK.INVALID and vs[0] is not NOSE and hijos and hijos[0].kind not in (K.DECL_REF_EXPR, K.UNEXPOSED_EXPR):
            return vs[0]                                                  # una copia
        return NOSE

    def pide(self, c: Any) -> None:
        """vector<int> a(n), a.resize(n) o new int[n]: la n de los que no caben en ningún sitio."""
        n = self.vale(c)
        if type(n) is int and not 0 <= n < 1 << 28:
            self.falla("memoria", c, self.sin_valor(c, n) or f"{nombra(self.texto(c))} vale {numero(n)}")

    def _CXX_NEW_EXPR(self, c: Any) -> Any:
        for h in c.get_children():
            if h.kind.is_expression():
                self.vale(h)
                if re.search(r"\[\s*$", self.raw[c.extent.start.offset:h.extent.start.offset].decode(errors="replace")):
                    self.pide(h)
        return NOSE

    def sin_valor(self, c: Any, v: Any) -> str:
        """int n; … a[n]: lo que vale es lo que había en la memoria. Vacío si sí lo tiene."""
        if type(v) is not int or not any(abs(abs(v) - abs(x)) < 10 ** 6 for x in _SIN_VALOR.values()):
            return ""
        for h in c.walk_preorder():                                       # i - b - 1, y es la b
            if h.kind == K.DECL_REF_EXPR and h.type.get_canonical().kind in _ENTEROS and self.lee(h.spelling.replace(SUFIJO, ""), h.type) in _SIN_VALOR.values():
                return f"{nombra(self.texto(h))} no tiene ningún valor: ni se le ha dado uno, ni se ha leído"
        suya = v in _SIN_VALOR.values() and self.pela(c).kind in (K.DECL_REF_EXPR, K.MEMBER_REF_EXPR, K.ARRAY_SUBSCRIPT_EXPR, K.CALL_EXPR)
        return f"{nombra(self.texto(self.pela(c)))} no tiene ningún valor" + (": ni se le ha dado uno, ni se ha leído" if suya else ", o sale de algo que no lo tiene")

    def no_apunta(self, c: Any, v: Any) -> str:
        return f"{nombra(self.quien(c))} no apunta a nada: no se le ha dado ningún valor" if v is _A_NADA else ""

    def cambian(self, c: Any, args: List[Any]) -> None:
        """Lo que se le pasa por referencia a una función, o se lee con cin >> x, ya no se sabe cuánto vale."""
        f = c.referenced.type.get_canonical() if c.referenced is not None else None
        while f is not None and f.kind in (TK.POINTER, TK.LVALUEREFERENCE):      # int (*f)(int&): se llama por un puntero
            f = f.get_pointee().get_canonical()
        de = f.argument_types() if f is not None and f.kind == TK.FUNCTIONPROTO else []
        for i, a in enumerate(args):
            t = de[i] if i < len(de) else None
            if c.spelling in ("operator>>", "scanf", "getline", "swap") and i or t is not None and t.kind == TK.LVALUEREFERENCE and not t.get_pointee().is_const_qualified():
                self.cambia(a)

    # ── cuentas ───────────────────────────────────────────────────────────────
    def signo(self, a: Any, b: Any) -> str:
        """Lo que hay entre dos operandos."""
        return re.sub(r"/\*.*?\*/|//[^\n]*|\s+", "", self.raw[a.extent.end.offset:b.extent.start.offset].decode(errors="replace"), flags=re.S)

    def _BINARY_OPERATOR(self, c: Any) -> Any:
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if len(hijos) != 2:
            return NOSE
        op = self.signo(*hijos)
        if op in ("&&", "||"):
            a = self.vale(hijos[0])
            if isinstance(a, (dict, list, str)) or a is NOSE:
                return self.con_dudas(hijos[1])
            if bool(a) != (op == "&&"):
                return bool(a)
            b = self.vale(hijos[1])
            return NOSE if b is NOSE else bool(b)
        if op == "=":
            v = self.vale(hijos[1])
            if self.pela(hijos[0]).kind != K.DECL_REF_EXPR:
                self.vale(hijos[0])
            self.cambia(hijos[0], v if isinstance(v, int) else NOSE)
            return v
        return self.opera(c, op, *hijos)

    def _COMPOUND_ASSIGNMENT_OPERATOR(self, c: Any) -> Any:
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if len(hijos) == 2:
            v = self.opera(c, self.signo(*hijos)[:-1], *hijos)
            self.cambia(hijos[0], v if isinstance(v, int) else NOSE)
        return NOSE

    def opera(self, c: Any, op: str, izq: Any, der: Any) -> Any:
        a, b = self.vale(izq), self.vale(der)
        tipo = c.type.get_canonical().kind
        self.no_se += "cabe" in self.busca and NOSE in (a, b) and op in _CUENTA and tipo in _ANCHO or "cero" in self.busca and op in ("/", "%") and b is NOSE or "desplaza" in self.busca and op in ("<<", ">>") and b is NOSE and tipo in _ENTEROS
        if op in ("/", "%") and b == 0 and type(b) in (int, bool) and tipo in _ENTEROS:
            return self.falla("cero", der, f"{nombra(self.texto(self.pela(der)))} vale 0" if self.pela(der).kind != K.INTEGER_LITERAL else "")
        if a is NOSE or b is NOSE or not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            return (a is b) == (op == "==") if op in ("==", "!=") and (a is None or b is None) and NOSE not in (a, b) else NOSE
        if op in _COMPARA:
            return _COMPARA[op](a, b)
        if op in ("<<", ">>") and isinstance(a, int) and isinstance(b, int):
            ancho = _ANCHO.get(tipo) or _SIN_SIGNO.get(tipo) or 0
            if ancho and not 0 <= b < ancho or op == "<<" and ancho and ancho == _ANCHO.get(tipo) and (a < 0 or a << b >= 1 << ancho):
                vale, es = f"{nombra(self.texto(self.pela(der)))} vale {b}" if self.pela(der).kind != K.INTEGER_LITERAL else "", _TIPO.get(ancho, "ese tipo")
                largo = "" if b < 0 or ancho > 32 or op == ">>" or b > 62 else f": 1LL << {self.texto(der)}" if self.texto(izq) == "1" else ": hace falta un long long"
                return self.falla("desplaza", c, (vale + ", y " if vale else "") + ("no se puede mover un número negativo de bits" if b < 0 else f"{self.texto(c)} no cabe en {es}{largo}"))
            return a << b if op == "<<" and b < 200 else a >> b if op == ">>" and b >= 0 else NOSE
        if isinstance(a, float) or isinstance(b, float):
            return {"+": a + b, "-": a - b, "*": a * b}.get(op, a / b if op == "/" and b else NOSE)
        if op in ("/", "%"):
            q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
            return q if op == "/" else a - b * q
        if op not in _CUENTA:
            return NOSE
        r, ancho = _CUENTA[op](a, b), _ANCHO.get(tipo, 0)
        if ancho and not -(1 << ancho - 1) <= r < 1 << ancho - 1:
            sin = self.sin_valor(der, b) or self.sin_valor(izq, a)
            if sin:
                return self.falla("cabe", c, sin)
            cuenta = self.texto(c) if c.kind != K.COMPOUND_ASSIGNMENT_OPERATOR else f"{self.texto(izq)} {op} {self.texto(der)}"
            tope = (1 << ancho - 1) - 1
            return self.falla("cabe", c, f"{cuenta} da {numero(r)}, y en {'un long, en Windows,' if tipo == TK.LONG and WINDOWS else _TIPO[ancho]} cabe hasta {numero(tope)}" + (": ¿long long?" if ancho == 32 else ""))
        return r

    def _UNARY_OPERATOR(self, c: Any) -> Any:
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if len(hijos) != 1:
            return NOSE
        delante, detras = self.raw[c.extent.start.offset:hijos[0].extent.start.offset].decode(errors="replace").strip(), self.raw[hijos[0].extent.end.offset:c.extent.end.offset].decode(errors="replace").strip()
        op = delante or detras
        v = self.vale(hijos[0])
        if op in ("++", "--"):
            luego = v + (1 if op == "++" else -1) if isinstance(v, int) else NOSE
            ancho = _ANCHO.get(c.type.get_canonical().kind, 0)
            if ancho and isinstance(luego, int) and not -(1 << ancho - 1) <= luego < 1 << ancho - 1:
                return self.falla("cabe", c, f"{nombra(self.texto(hijos[0]))} vale {numero(v)}, y ya no cabe {'más' if op == '++' else 'menos'} en {_TIPO.get(ancho, 'ese tipo')}")
            self.cambia(hijos[0], luego)
            return luego if delante else v
        if op == "*":
            return self.falla("nulo", hijos[0], self.no_apunta(hijos[0], v) or f"{nombra(self.quien(hijos[0]))} es nulo, y no hay nada en *{self.texto(hijos[0])}") if v in (None, _A_NADA) and hijos[0].type.get_canonical().kind == TK.POINTER else NOSE
        if v is None and op == "!":
            return True
        if op == "-" and v == -(1 << 31) and c.type.get_canonical().kind == TK.INT:
            return self.falla("cabe", c, f"{self.texto(c)} da {numero(-v)}, y en un int cabe hasta {numero(-v - 1)}: ¿long long?")
        if v is NOSE or not isinstance(v, (int, float)):
            return False if op == "!" and isinstance(v, dict) and "@" in v else NOSE
        return {"-": -v, "+": v, "!": not v, "~": ~int(v) if isinstance(v, int) else NOSE}.get(op, NOSE)

    def _CONDITIONAL_OPERATOR(self, c: Any) -> Any:
        hijos = [h for h in c.get_children() if h.kind not in _REFERENCIAS]
        if len(hijos) != 3:
            return NOSE
        si = self.vale(hijos[0])
        if si is NOSE or isinstance(si, (list, str)):
            return self.con_dudas(*hijos[1:])
        return self.vale(hijos[1] if si else hijos[2])


    # ── instrucciones ─────────────────────────────────────────────────────────
    def corre(self, s: Any, linea: int) -> None:
        """Lo que hay en esa línea de una instrucción, a partir de como estaba todo: hay una sonda delante de cada una."""
        if not s.extent.start.line <= linea <= s.extent.end.line:
            return
        k, hijos = s.kind, [h for h in s.get_children() if h.kind != K.NULL_STMT]
        if k.is_expression():
            cuerpos = [b for f in s.walk_preorder() if f.kind == K.LAMBDA_EXPR for b in f.get_children() if b.kind == K.COMPOUND_STMT]
            dentro = [b for b in cuerpos if b.extent.start.line < linea < b.extent.end.line]
            if dentro:                                                    # auto dfs = [&](int u) { …: en esa línea solo hay cosas de la lambda
                return self.sueltas(dentro[-1:], linea)
            sola = self.pela(s)                                           # auto f = [&](int i) { return v[i]; }; ahí solo puede fallar al llamarla
            while sola.kind == K.CALL_EXPR and "function<" in sola.type.spelling and len(hs := [h for h in sola.get_children() if h.kind not in _REFERENCIAS]) == 1:
                sola = self.pela(hs[0])
            if sola.kind != K.LAMBDA_EXPR:
                self.vale(s)
            self.sueltas(cuerpos, linea, sola.kind != K.LAMBDA_EXPR)      # sort(…, [&](int i, int j) { return v[i] < v[j]; });
        elif k in (K.COMPOUND_STMT, K.CXX_TRY_STMT, K.CXX_CATCH_STMT, K.CASE_STMT, K.DEFAULT_STMT, K.LABEL_STMT):
            self.sueltas(hijos, linea)
        elif k == K.IF_STMT:
            ramas = hijos[1:] if hijos[0].kind != K.DECL_STMT else hijos[2:]
            self.ramas(self.cabecera(hijos[:-len(ramas)], linea, ramas), ramas, linea)
        elif k == K.DO_STMT:
            self.sueltas(hijos[:1], linea)
            self.cabecera(hijos[1:], linea, hijos[:1])
        elif k in (K.FOR_STMT, K.WHILE_STMT, K.CXX_FOR_RANGE_STMT) and hijos:
            cuerpo = hijos[-1:] if len(hijos) > 1 and hijos[-1].extent.start.offset > self.cierra(s) else []
            cabeza = hijos[:-1] if cuerpo else hijos
            if k == K.FOR_STMT:                                           # la condición; el cuerpo, si está en la misma línea; el paso, y otra vez la condición
                cabeza = [h for h in cabeza if h.kind != K.DECL_STMT]
                partes = self.raw[s.extent.start.offset:self.cierra(s)].split(b";")
                hasta = s.extent.start.offset + len(partes[0]), s.extent.start.offset + len(partes[0]) + 1 + len(partes[1] if len(partes) > 1 else b"")
                cond, paso = [h for h in cabeza if hasta[0] < h.extent.start.offset <= hasta[1]], [h for h in cabeza if h.extent.start.offset > hasta[1]]
                si = self.cabecera(cond, linea, cuerpo)
                self.ramas(si, cuerpo, linea)
                self.cabecera(paso, linea, cuerpo)
                self.cabecera(cond, linea, cuerpo)
            else:
                self.ramas(self.cabecera(cabeza, linea, cuerpo), cuerpo, linea)
        else:
            for h in hijos:
                self.corre(h, linea)

    def cierra(self, s: Any) -> int:
        """Dónde se cierra el paréntesis de un for."""
        hondo = 0
        for i in range(self.raw.find(b"(", s.extent.start.offset), s.extent.end.offset):
            hondo += (self.raw[i:i + 1] == b"(") - (self.raw[i:i + 1] == b")")
            if hondo == 0:
                return i
        return s.extent.end.offset

    def cabecera(self, cosas: List[Any], linea: int, cuerpos: List[Any]) -> Any:
        """Lo último es la condición. Si la línea que falla es una de las del cuerpo, no se mira: ya se ha cumplido."""
        if cosas and linea > cosas[-1].extent.end.line and any(b.extent.start.line <= linea <= b.extent.end.line for b in cuerpos):
            return "dentro"
        v = NOSE
        for c in cosas:
            v = self.vale(c) if c.kind.is_expression() else self.corre(c, linea) and NOSE
        return NOSE if v is None or isinstance(v, (list, str)) else v

    def ramas(self, si: Any, cuerpos: List[Any], linea: int) -> None:
        """Lo que se hace según lo que haya dicho la condición."""
        if si is NOSE or isinstance(si, (dict, str)):
            self.sueltas(cuerpos, linea, si != "dentro")
        elif cuerpos[0 if si else 1:]:
            self.corre(cuerpos[0 if si else 1], linea)

    def sueltas(self, cosas: List[Any], linea: int, duda: bool = False) -> None:
        """Unas cuantas instrucciones, cada una por su cuenta: la que haya fallado, ha empezado con todo como está en la traza."""
        for s in cosas:
            antes, self.ahora = self.ahora, {}
            self.duda += duda
            try:
                self.corre(s, linea)
            except Falla as f:
                self.seguras.append(f)
            self.duda -= duda
            self.ahora = antes


def _donde(cursores: Any, linea: int) -> Iterator[Any]:
    """Las instrucciones y las expresiones de más fuera en las que está esa línea."""
    for c in cursores:
        if not c.extent.start.line <= linea <= c.extent.end.line:
            continue
        if c.kind in _FUNCIONES:
            yield from (h for h in c.get_children() if h.kind.is_statement() or h.kind.is_expression())      # A(int n) : t(n), x(t[n]) {}
        elif c.kind == K.VAR_DECL:
            yield from (h for h in c.get_children() if h.kind.is_expression())
        elif c.kind in (K.STRUCT_DECL, K.CLASS_DECL, K.CLASS_TEMPLATE, K.NAMESPACE):
            yield from _donde(c.get_children(), linea)


def cual(t: Dict[str, Any], inst: Any) -> None:
    """Si el programa ha fallado y se sabe con qué trozo de la línea, lo dice en el error."""
    e = t["error"]
    busca = {"vacio"} if e["mensaje"].startswith("front()") else {"fin"} if re.search(r"de algo vacío|\bend\(\)", e["mensaje"]) else {"memoria"} if e["mensaje"].startswith("Pide más memoria") else _BUSCA.get(e["tipo"]) or ({"indice", "clave"} if "rango" in e["mensaje"] else {"nulo"} if "nulo" in e["mensaje"] else None)
    if not busca or not e["linea"]:
        return
    c = _Cuentas(t, inst, busca)
    c.sueltas(list(_donde(inst.propios(), e["linea"])), e["linea"])
    dicen = c.seguras or c.dudosas * (not c.no_se)
    if len({f.args[1] for f in dicen}) == 1:                              # si no, puede ser cualquiera
        e["mensaje"] = str(dicen[0].args[0]).strip().rstrip(".")
        t["pasos"][-1]["error"] = e["mensaje"]


# ── Lo que se usa sin haberle dado un valor ───────────────────────────────────
class _SinValor(_Cuentas):
    """int veces[10]; veces[x]++: no da ningún error, pero suma sobre lo que hubiera en la memoria. Se hacen las mismas cuentas hasta dar con lo que no lo tiene."""

    def __init__(self, t: Dict[str, Any], inst: Any, estado: Estado) -> None:
        super().__init__(t, inst, {"nadie"})
        self.e = estado
        self.tocadas: set = set()                                         # las que cambian en esa línea: lo que valen después no se sabe

    def de_la_traza(self, v: Any, tipo: Any) -> Any:
        que = tipo.get_canonical().kind                                   # char s[100]; scanf("%s", s): pasar el array entero no es leer lo que hay
        return (NOSE if que in _LETRAS or que in (TK.POINTER, TK.CONSTANTARRAY, TK.INCOMPLETEARRAY, TK.RECORD) else _NADIE) if v == "¿?" else super().de_la_traza(v, tipo)

    def lee(self, x: str, tipo: Any) -> Any:
        return NOSE if x in self.tocadas else super().lee(x, tipo)

    def raices(self, c: Any) -> Iterator[str]:
        for h in c.walk_preorder():
            if h.kind in (K.DECL_REF_EXPR, K.MEMBER_REF_EXPR):
                yield h.spelling.replace(SUFIJO, "")

    def cambia(self, c: Any, v: Any = NOSE) -> None:
        super().cambia(c, v)
        self.tocadas |= set(self.raices(c))

    def corre(self, s: Any, linea: int) -> None:
        super().corre(s, linea)
        if s.kind == K.VAR_DECL:
            self.tocadas.add(s.spelling.replace(SUFIJO, ""))

    def nadie(self, c: Any) -> Any:
        c = self.pela(c)
        nombre, extra = self.quien(c), ""
        if c.kind == K.ARRAY_SUBSCRIPT_EXPR:
            de = c
            while de.kind == K.ARRAY_SUBSCRIPT_EXPR:
                de = self.pela(next(h for h in de.get_children() if h.kind not in _REFERENCIAS))
            es, x = de.type.get_canonical().kind, self.texto(de)
            extra = f". Un array no empieza a cero si no se le dice: {x}[…] = {{}}" if es == TK.CONSTANTARRAY else ". Lo que se pide con new no empieza a cero, salvo con unos () detrás: new int[n]()" if es == TK.POINTER else ""
        return self.falla("nadie", c, f"{nombra(nombre)} se usa sin haberle dado un valor{extra}")

    def _lee_de(self, c: Any) -> Any:
        v = self._envuelve(c)
        return self.nadie(c) if v is _NADIE else v

    _UNEXPOSED_EXPR = _lee_de                                             # en el árbol, ahí es donde se lee: lo que se escribe no lo lleva

    def _y_lo_cambia(self, c: Any, hace: Any) -> Any:
        """x += 3 y x++ también leen."""
        h = next((h for h in c.get_children() if h.kind not in _REFERENCIAS), None)
        antes = dict(self.ahora), set(self.tocadas)
        if h is not None and self.vale(h) is _NADIE:
            return self.nadie(h)
        self.ahora, self.tocadas = antes
        return hace(c)

    def _COMPOUND_ASSIGNMENT_OPERATOR(self, c: Any) -> Any:
        return self._y_lo_cambia(c, super()._COMPOUND_ASSIGNMENT_OPERATOR)

    def _UNARY_OPERATOR(self, c: Any) -> Any:
        crudo = self.raw[c.extent.start.offset:c.extent.end.offset]
        return self._y_lo_cambia(c, super()._UNARY_OPERATOR) if crudo.startswith((b"++", b"--")) or crudo.endswith((b"++", b"--")) else super()._UNARY_OPERATOR(c)


def _con_basura(antes: Any, v: Any, donde: str) -> str:
    """Qué casilla acaba de quedarse con un número que sale de lo que había en la memoria: veces[5], que valía «¿?» y se le ha sumado 1. Vacío si ninguna."""
    if isinstance(v, list):
        for i, x in enumerate(v):
            suya = antes[i] if isinstance(antes, list) and i < len(antes) else None
            if x != suya and (dice := _con_basura(suya, x, f"{donde}[{i}]")):
                return dice
    return donde if type(v) is int and v != antes and antes == "¿?" and any(abs(v - x) < 10 ** 6 for x in _BASURA) else ""


def sin_valor(t: Dict[str, Any], inst: Any) -> Optional[Tuple[int, str]]:
    """(línea, qué se usa) la primera vez que el programa cuenta con algo a lo que nadie ha dado un valor. None si no pasa, o si no se está seguro."""
    if b"aaaaaaaa" in inst.raw.lower():                                   # una máscara de bits que es justo lo que hay en la memoria sin tocar
        return None
    lineas = [x.replace(SUFIJO, "") for x in inst.raw.decode(errors="replace").split("\n")]
    e, vacias, veces, quedan = Estado(t, 0), set(), {}, 80                # type: Estado, set, Dict[int, int], int

    def mira(n: int) -> Optional[Tuple[int, str]]:
        nonlocal quedan
        if not vacias or quedan <= 0 or not 0 < n <= len(lineas) or veces.get(n, 0) > 3 or not any(re.search(rf"\b{re.escape(x)}\b", lineas[n - 1]) for x in vacias):
            return None
        veces[n], quedan = veces.get(n, 0) + 1, quedan - 1
        c = _SinValor(t, inst, e)
        c.sueltas(list(_donde(inst.propios(), n)), n)
        return (n, str(c.seguras[0].args[0])) if c.seguras else None

    for p in t["pasos"]:
        for n in hechas(p):
            dice = mira(n)
            if dice:
                return dice
        for x, v in p.get("cambia", {}).items():
            cual_ = _con_basura(e.v.get(x), v, x.removesuffix("[]")) if vacias else ""
            if cual_ and p.get("tras"):                                   # con varias cosas en la misma línea, no se sabe por cuál iba: se ve en lo que deja
                return p["tras"], f"{nombra(cual_)} se usa sin haberle dado un valor: aquí cambia, y no se sabía cuánto valía antes"
        e.pasa(p)
        for x, v in p.get("cambia", {}).items():
            nombre = re.split(r"[.\[]", x.replace("this.", ""))[0]
            if "¿?" in repr(v):
                vacias.add(nombre)
                veces.clear()
        if not p.get("fin") and (dice := mira(p["linea"])):
            return dice
    return None
