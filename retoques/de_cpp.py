"""retoques/de_cpp.py — los cambios pequeños que se prueban en un programa de C++, todos en el mismo ejecutable.

Compilar tarda medio segundo, y hay cientos. Así que se compila una sola vez un programa que los lleva todos, y al ejecutarlo se le dice cuál toca:
donde pone «i < n» queda «(vz_es(7) ? (i <= n) : vz_es(8) ? (i > n) : (i < n))». vz_es también cuenta las veces que se la llama, para dejar enseguida al que no
vaya a acabar nunca.
"""
from __future__ import annotations

import re
import shutil
from typing import Any, Callable, Dict, List, NamedTuple, Optional, Set, Tuple

from clang.cindex import CursorKind as K
from clang.cindex import TypeKind as TK

import leetcode
from cpp import ErrorDeCompilacion, explica, motor
from cpp.instrumentar import BUCLES, FUNCIONES, NUMEROS, STRUCTS

from . import Corre, Retoque

_DELANTE = """static int vz_cual = [] { const char* p = getenv("VIZ_RETOQUE"); return p ? atoi(p) : -1; }(); static long vz_van = 0, vz_tope = [] { const char* p = getenv("VIZ_TOPE"); return p ? atol(p) : 1L << 60; }(); """ \
           """static struct vz_dice { ~vz_dice() { if (getenv("VIZ_CUENTA")) fprintf(stderr, "\\nVIZ_VAN %ld\\n", vz_van); } } vz_dira; """ \
           """static inline bool vz_es(int k) { if (++vz_van > vz_tope) _Exit(9); return k == vz_cual; }\n#line 1 "main.cpp"\n"""
_ENTEROS = NUMEROS - {TK.BOOL, TK.FLOAT, TK.DOUBLE, TK.LONGDOUBLE}
_ENVUELVE = {K.UNEXPOSED_EXPR, K.PAREN_EXPR}
_REFERENCIAS = {K.TYPE_REF, K.TEMPLATE_REF, K.NAMESPACE_REF}
_COMPARA = {"<": ["<=", ">"], "<=": ["<", ">="], ">": [">=", "<"], ">=": [">", "<="], "==": ["!="], "!=": ["=="]}
_CUENTAS = {"+": (0, ["-"]), "-": (0, ["+"]), "*": (1, ["+"]), "/": (1, ["%"]), "%": (1, ["/"])}
_PARECIDAS = {"min": "max", "max": "min", "lower_bound": "upper_bound", "upper_bound": "lower_bound", "min_element": "max_element", "max_element": "min_element", "ceil": "floor", "floor": "ceil", "front": "back", "back": "front",
              "push_back": "push_front", "push_front": "push_back", "pop_back": "pop_front", "pop_front": "pop_back"}
_LETRA = rb"[A-Za-z_]\w*"


class _Orden(NamedTuple):
    """Un cambio que no es de una expresión, sino de una orden entera: `antes` y `luego` van a los lados. Con {k}, su número."""
    ini: int
    fin: int
    antes: str
    luego: str


class _Programa:
    def __init__(self, inst: Any) -> None:
        self.inst, self.raw = inst, inst.raw
        self.van: List[Tuple[Retoque, Optional[_Orden]]] = []
        self.macros = self._macros()
        self.letras = sorted(set(re.findall(r"'(?:[^'\\\s]|\\.)'", self.raw.decode(errors="replace"))) - {r"'\n'"})[:6]
        self.casillas: Optional[List[Tuple[str, int, str, int, int]]] = None
        self.fuera: Optional[List[Tuple[str, str, str, int, int]]] = None
        self.mod = next((c.spelling for c in inst.propios() if c.kind == K.VAR_DECL and re.search(rb"10{0,2}0{0,6}7\b|1e9\s*\+\s*7|998244353", self.raw[c.extent.start.offset:c.extent.end.offset])), "")
        for c in inst.propios():
            if c.kind in FUNCIONES:
                self.funcion(c)
            elif c.kind in STRUCTS:
                for h in c.get_children():
                    if h.kind in FUNCIONES:
                        self.funcion(h)
            elif c.kind == K.VAR_DECL and not c.type.is_const_qualified() and "constexpr" not in self.texto(c):
                self.declara(c)

    def _macros(self) -> List[Tuple[int, int]]:
        """Dónde se usa alguna macro: de ahí para dentro, las posiciones no son de fiar."""
        nombres = set(re.findall(rb"^[ \t]*#[ \t]*define[ \t]+(" + _LETRA + rb")", self.raw, re.M))
        directiva = [(m.start(), m.end()) for m in re.finditer(rb"^[ \t]*#(?:[^\n]*\\\n)*[^\n]*", self.raw, re.M)]
        res: List[Tuple[int, int]] = []
        for m in re.finditer(rb"\b" + _LETRA, self.raw):
            if m[0] in nombres and not any(a <= m.start() < b for a, b in directiva) and not (res and m.start() < res[-1][1]):
                res.append((m.start(), self.inst.fin_de_macro(m.start())))
        return res

    def en_macro(self, i: int) -> bool:
        return any(a <= i < b for a, b in self.macros)

    # ── Piezas ────────────────────────────────────────────────────────────────
    def de(self, c: Any) -> Tuple[int, int]:
        return c.extent.start.offset, c.extent.end.offset

    def texto(self, c: Any) -> str:
        return self.raw[c.extent.start.offset:c.extent.end.offset].decode(errors="replace")

    def hijos(self, c: Any) -> List[Any]:
        return [h for h in c.get_children() if h.kind not in _REFERENCIAS]

    def pela(self, c: Any) -> Any:
        while c.kind in _ENVUELVE:
            hs = self.hijos(c)
            if len(hs) != 1:
                break
            c = hs[0]
        return c

    def pon(self, fase: int, c: Any, *nuevos: str) -> None:
        a, b = self.de(c)
        if self.en_macro(a) or self.en_macro(b - 1) and not any(q == b and a < p for p, q in self.macros) or b <= a:
            return
        antes = self.raw[a:b].decode(errors="replace")
        self.van += [(Retoque(fase, c.extent.start.line, a, b, x), None) for x in nuevos if x != antes]

    def orden(self, fase: int, linea: int, a: int, b: int, nuevo: str, antes: str, luego: str = "", pon: str = "", donde: str = "") -> None:
        """`nuevo`: cómo quedaría escrito; `antes` y `luego`, lo que se pone a los lados para que pase cuando toque."""
        if not self.en_macro(a):
            self.van.append((Retoque(fase, linea, a, b, nuevo, pon, donde), _Orden(a, b, antes, luego)))

    def mas(self, c: Any) -> str:
        t = self.texto(c)
        return t if self.pela(c).kind in (K.DECL_REF_EXPR, K.MEMBER_REF_EXPR, K.ARRAY_SUBSCRIPT_EXPR, K.CALL_EXPR, K.INTEGER_LITERAL) and c.kind != K.PAREN_EXPR else f"({t})"

    def es_entero(self, c: Any) -> bool:
        return c.type.get_canonical().kind in _ENTEROS

    def signo(self, a: Any, b: Any) -> str:
        return re.sub(r"/\*.*?\*/|//[^\n]*|\s+", "", self.raw[a.extent.end.offset:b.extent.start.offset].decode(errors="replace"), flags=re.S)

    def uno_mas_o_menos(self, fase: int, c: Any) -> None:
        p = self.pela(c)
        if p.kind == K.INTEGER_LITERAL or not self.es_entero(c):
            return
        hs = self.hijos(p)
        if p.kind == K.BINARY_OPERATOR and len(hs) == 2 and self.signo(*hs) in ("+", "-") and self.texto(hs[1]) == "1":
            return self.pon(fase, c, self.texto(hs[0]), self.texto(hs[0]) + (" - 1" if self.signo(*hs) == "+" else " + 1"))
        self.pon(fase, c, f"{self.mas(c)} + 1", f"{self.mas(c)} - 1")

    # ── Funciones y órdenes ───────────────────────────────────────────────────
    def funcion(self, f: Any) -> None:
        cuerpo = next((h for h in f.get_children() if h.kind == K.COMPOUND_STMT), None)
        if cuerpo is None or not self.inst.es_llave(cuerpo) or re.search(r"\bconst(?:expr|eval)\b", self.raw[f.extent.start.offset:cuerpo.extent.start.offset].decode(errors="replace").split("(")[0]):
            return
        self.parientes = self._parientes(f, cuerpo)
        self.bloque(cuerpo, [])

    def _parientes(self, f: Any, cuerpo: Any) -> Dict[str, List[Tuple[str, int, int]]]:
        """Con qué otra se puede haber confundido cada variable: las que mueven los bucles, las que recibe la función y las que se declaran juntas, si son del
        mismo tipo. Y desde dónde hasta dónde existe."""
        de_f = f.extent.start.offset, f.extent.end.offset
        grupos: List[List[Tuple[Any, int, int]]] = [[(h, *de_f) for h in f.get_children() if h.kind == K.PARM_DECL], []]

        def mira(c: Any) -> None:
            for h in c.get_children():
                if h.kind == K.DECL_STMT or h.kind == K.VAR_DECL and c.kind == K.CXX_FOR_RANGE_STMT:
                    grupos.append([(v, v.extent.end.offset, c.extent.end.offset) for v in (h.get_children() if h.kind == K.DECL_STMT else [h])])
                    if c.kind in BUCLES:
                        grupos[1] += grupos[-1]
                mira(h)
        mira(cuerpo)
        res: Dict[str, Dict[Tuple[str, int, int], None]] = {}
        for g in grupos:
            for x, _, _ in g:
                for y, a, b in g:
                    if x.spelling and y.spelling and x.spelling != y.spelling and x.type.get_canonical().spelling == y.type.get_canonical().spelling:
                        res.setdefault(x.spelling, {})[(y.spelling, a, b)] = None
        return {x: list(ys) for x, ys in res.items()}

    def bloque(self, b: Any, bucles: List[Any]) -> None:
        for s in b.get_children():
            self.una(s, bucles, True)

    def una(self, s: Any, bucles: List[Any], suelta: bool = False) -> None:
        """Una orden. `suelta`: va en un bloque, y se le puede poner algo delante."""
        k, hs = s.kind, self.hijos(s)
        a, b = s.extent.start.offset, self.inst.fin(s)
        fin_ok = self.raw[b - 1:b] in (b";", b"}")
        if k == K.COMPOUND_STMT:
            return self.bloque(s, bucles)
        if k in (K.CASE_STMT, K.DEFAULT_STMT, K.LABEL_STMT):
            return self.una(hs[-1], bucles) if hs else None
        if k in (K.BREAK_STMT, K.CONTINUE_STMT) and fin_ok and bucles:
            otra = "continue;" if k == K.BREAK_STMT else "break;"
            self.orden(0, s.extent.start.line, a, b, otra, f"{{ if (vz_es({{k}})) {otra} ", " }")
            return self.orden(0, s.extent.start.line, a, b, ";", "if (!vz_es({k})) ")
        if k == K.DECL_STMT:
            for h in hs:
                if h.kind == K.VAR_DECL:
                    self.declara(h)
            return
        if k.is_expression():
            if fin_ok:
                t = self.raw[a:b].decode(errors="replace")
                self.orden(2 if re.match(r"[\w.\[\]]+\s*=[^=]", t) else 1, s.extent.start.line, a, b, ";", "if (!vz_es({k})) ")
                self.lee(s, a, b, t)
            return self.expresion(s)
        if k in BUCLES:
            cuerpo = hs[0] if k == K.DO_STMT else hs[-1] if hs else None
            for h in hs:
                if h.kind == K.COMPOUND_STMT or h is cuerpo and not h.kind.is_expression():
                    self.una(h, [*bucles, s])
                elif h.kind == K.DECL_STMT:
                    self.una(h, bucles)
                elif h.kind == K.VAR_DECL:
                    continue
                elif h is cuerpo:
                    self.una(h, [*bucles, s])
                else:
                    self.expresion(h)
            if cuerpo is not None and cuerpo.kind == K.COMPOUND_STMT and self.inst.es_llave(cuerpo):
                self.guardas(cuerpo, [*bucles, s])
                if not bucles:
                    self.sin_vaciar(cuerpo, s)
            if not bucles and suelta:
                self.sin_ordenar(s)
            return
        if k == K.IF_STMT and bucles and len(hs) > 1:                      # y con el primero bastaba
            si = hs[1] if hs[0].kind != K.DECL_STMT else hs[2] if len(hs) > 2 else hs[1]
            ordenes = list(si.get_children()) if si.kind == K.COMPOUND_STMT and self.inst.es_llave(si) else []
            if ordenes and ordenes[-1].kind not in (K.BREAK_STMT, K.CONTINUE_STMT, K.RETURN_STMT, K.IF_STMT, *BUCLES):
                i = si.extent.end.offset - 1
                self.orden(1, ordenes[-1].extent.end.line, i, i, "break; ", "if (vz_es({k})) break; ", pon="break;", donde="detras")
        for h in hs:                                                      # if, switch, return, try…
            if h.kind.is_expression():
                self.expresion(h)
            else:
                self.una(h, bucles)

    def sin_vaciar(self, cuerpo: Any, bucle: Any) -> None:
        """while (t--) { … }: algo de fuera que en cada caso tenía que empezar otra vez."""
        i = cuerpo.extent.start.offset + 1
        for x, tipo, empieza, desde, hasta in self._de_fuera():
            if desde <= bucle.extent.start.offset and i < hasta and re.search(rf"\b{x}\b", self.raw[desde:].decode(errors="replace")):
                cada_una = f"for (auto& vz_x : {x}) vz_x = {{}};"
                for c in {"suelta": [f"{x} = {empieza};"], "lista": [f"{x}.clear();", cada_una], "clear": [f"{x}.clear();"], "varias": [cada_una], "array": [f"memset({x}, 0, sizeof {x});"]}[tipo]:
                    self.orden(1, bucle.extent.start.line, i, i, " " + c, f" if (vz_es({{k}})) {{ {c} }}", pon=c.replace("vz_x", "y"), donde="vuelta")

    def _de_fuera(self) -> List[Tuple[str, str, str, int, int]]:
        """Las variables que no son de ningún bucle: (nombre, de qué clase es, con qué empieza, desde dónde, hasta dónde)."""
        if self.fuera is None:
            self.fuera = []
            for c in self.inst.propios():
                cuerpo = next((h for h in c.get_children() if h.kind == K.COMPOUND_STMT), None) if c.kind in FUNCIONES else None
                suyas = [c] if c.kind == K.VAR_DECL else [v for s in cuerpo.get_children() if s.kind == K.DECL_STMT for v in s.get_children()] if cuerpo is not None else []
                for v in suyas:
                    t = v.type.get_canonical()
                    if v.kind != K.VAR_DECL or t.is_const_qualified() or t.kind == TK.LVALUEREFERENCE:
                        continue
                    de = t
                    while de.kind == TK.CONSTANTARRAY:
                        de = de.get_array_element_type().get_canonical()
                    como = "suelta" if t.kind in NUMEROS else "array" if t.kind == TK.CONSTANTARRAY and de.kind in NUMEROS else "varias" if t.kind == TK.CONSTANTARRAY else "lista" if re.match(r"(?:std::)?(?:__\w+::)?vector<", t.spelling) else \
                        "clear" if re.match(r"(?:std::)?(?:__\w+::)?(?:unordered_)?(?:multi)?(?:map|set|basic_string|deque)<", t.spelling) else ""
                    m = re.search(rb"=\s*([^=,;]+)$", self.raw[v.location.offset:v.extent.end.offset])
                    if como:
                        self.fuera.append((v.spelling, como, m[1].decode(errors="replace").strip() if m and como == "suelta" else "0", v.extent.end.offset, len(self.raw) if cuerpo is None else cuerpo.extent.end.offset))
        return self.fuera

    def se_ordena(self, x: str) -> bool:
        """Lo que hay en la lista, ¿se puede comparar? Un struct, solo si dice cómo."""
        tipo = next((c.type.get_canonical().spelling for f in self.inst.propios() for c in f.walk_preorder() if c.kind == K.VAR_DECL and c.spelling == x), "")
        suyos = {c.spelling for c in self.inst.propios() if c.kind in STRUCTS}
        return not suyos & set(re.findall(r"\w+", tipo)) or b"operator<" in self.raw.replace(b" ", b"")

    def sin_ordenar(self, bucle: Any) -> None:
        """Una lista que se recorre sin haberla ordenado."""
        a = bucle.extent.start.offset
        dentro = self.raw[a:bucle.extent.end.offset].decode(errors="replace")
        for x, tipo, _, desde, hasta in self._de_fuera():
            if tipo == "lista" and self.se_ordena(x) and desde <= a < hasta and re.search(rf"\b{x}\b", dentro) and not re.search(rf">>\s*{x}\b", dentro):
                for c in (f"sort({x}.begin(), {x}.end());", f"sort({x}.rbegin(), {x}.rend());"):
                    self.orden(1, bucle.extent.start.line, a, a, c + " ", f"if (vz_es({{k}})) {c} ", pon=c, donde="delante")

    def lee(self, s: Any, a: int, b: int, t: str) -> None:
        """cin >> n >> m, al revés."""
        m = re.fullmatch(r"(cin\s*>>\s*)([\w\[\].]+)(\s*>>\s*)([\w\[\].]+)((?:\s*>>\s*[\w\[\].]+)*\s*;)", t)
        if m:
            nuevo = f"{m[1]}{m[4]}{m[3]}{m[2]}{m[5]}"
            self.orden(0, s.extent.start.line, a, b, nuevo, f"if (vz_es({{k}})) {{ {nuevo} }} else ")

    def declara(self, v: Any) -> None:
        if v.type.is_const_qualified() or "constexpr" in self.raw[v.extent.start.offset:v.extent.end.offset].decode(errors="replace"):
            return
        for h in self.hijos(v):
            if h.kind.is_expression() and re.search(rb"=|\(|\{", self.raw[v.location.offset:h.extent.start.offset + 1]) and not re.search(rb"\[\s*$", self.raw[v.location.offset:h.extent.start.offset]):
                p = self.pela(h)
                if p.kind == K.INTEGER_LITERAL and self.texto(p) in ("0", "1") and v.type.get_canonical().kind in (TK.INT, TK.LONG, TK.LONGLONG):      # mejor = 0, y no llega ninguno mayor
                    self.pon(0, p, "INT_MIN", "INT_MAX")
                self.expresion(h)

    def guardas(self, cuerpo: Any, bucles: List[Any]) -> None:
        """for (…) for (…) cuantas++; A lo mejor solo tocaba en algunas: if (g[i][j] != '.') continue;"""
        if any(h.kind in BUCLES for h in cuerpo.get_children()):
            return
        mueven = []
        for f in bucles:
            d = next(iter(f.get_children()), None)
            if f.kind == K.FOR_STMT and d is not None and d.kind == K.DECL_STMT:
                mueven.append([v.spelling for v in d.get_children()][:1])
            elif f.kind == K.CXX_FOR_RANGE_STMT and d is not None and d.kind == K.VAR_DECL and d.type.get_canonical().kind in _ENTEROS:
                mueven.append([d.spelling])
        if not mueven:
            return
        i = cuerpo.extent.start.offset + 1
        for x, cuantos, tipo, desde, hasta in sorted(self._casillas()):
            if cuantos > len(mueven) or cuantos > 2 or not desde <= i < hasta:
                continue
            e = f"{x}[{mueven[-1][0]}]" if cuantos == 1 else f"{x}[{mueven[-2][0]}][{mueven[-1][0]}]"
            conds = [f"{e} {s} {t}" for t in self.letras for s in ("!=", "==")] if tipo == "char" else [e, "!" + e] if tipo in ("bool", "int", "long long") else []
            for c in conds:
                self.orden(2, bucles[-1].extent.start.line, i, i, f" if ({c}) continue;", f" if (vz_es({{k}}) && ({c})) continue;", pon=f"if ({c}) continue;", donde="vuelta")

    def _casillas(self) -> List[Tuple[str, int, str, int, int]]:
        """Las listas y las tablas que se miran por posición: cuántos índices llevan, qué hay en cada casilla, y desde dónde hasta dónde existen."""
        if self.casillas is None:
            self.casillas = []

            def mira(c: Any, a: int, b: int) -> None:
                for h in c.get_children():
                    if h.kind in (K.VAR_DECL, K.PARM_DECL, K.FIELD_DECL):
                        n, tipo = _cuantos_indices(h.type.get_canonical().spelling)
                        if n and h.spelling:
                            self.casillas.append((h.spelling, n, tipo, a if h.kind == K.FIELD_DECL else h.extent.end.offset, b))      # type: ignore[union-attr]
                    if h.kind in FUNCIONES | STRUCTS | BUCLES or h.kind in (K.COMPOUND_STMT, K.LAMBDA_EXPR, K.IF_STMT):
                        mira(h, h.extent.start.offset, h.extent.end.offset)
                    elif h.kind != K.PARM_DECL:
                        mira(h, a, b)
            for c in self.inst.propios():
                mira(type("_", (), {"get_children": lambda _, c=c: [c]})(), 0, len(self.raw))      # type: ignore[misc]
        return self.casillas

    # ── Expresiones ───────────────────────────────────────────────────────────
    def expresion(self, c: Any) -> None:
        """Lo que se pone en lugar de algo a lo que se da un valor, a[i] o x, también se puede cambiar: otra casilla, u otra variable del mismo tipo."""
        k, hs = c.kind, self.hijos(c)
        if k == K.LAMBDA_EXPR:
            cuerpo = next((h for h in c.get_children() if h.kind == K.COMPOUND_STMT), None)
            if cuerpo is not None and self.inst.es_llave(cuerpo):
                antes, self.parientes = self.parientes, {**self.parientes, **self._parientes(c, cuerpo)}
                self.bloque(cuerpo, [])
                self.parientes = antes
            return
        if k == K.BINARY_OPERATOR and len(hs) == 2:
            op = self.signo(*hs)
            self.cuenta(c, op, *hs)
            self.expresion(hs[0])
            return self.expresion(hs[1])
        if k == K.COMPOUND_ASSIGNMENT_OPERATOR and len(hs) == 2:
            op, x, y = self.signo(*hs), *map(self.texto, hs)
            if op in ("+=", "-="):
                self.pon(0, c, f"{x} {'-=' if op == '+=' else '+='} {y}", f"{x} = {y}")
            self.expresion(hs[0])
            return self.expresion(hs[1])
        if k == K.UNARY_OPERATOR and len(hs) == 1:
            t = self.texto(c)
            if t.startswith("!"):
                self.pon(0, c, self.texto(hs[0]))
            elif t.startswith(("++", "--")) or t.endswith(("++", "--")):
                self.pon(1, c, t.replace("++", "--") if "++" in t else t.replace("--", "++"))
                return self.expresion(hs[0])
            return self.expresion(hs[0])
        if k == K.INTEGER_LITERAL:
            m = re.fullmatch(r"(\d{1,3})([uUlL]*)", self.texto(c))
            if m:
                self.pon(0, c, f"{int(m[1]) + 1}{m[2]}", *([f"{int(m[1]) - 1}{m[2]}"] if int(m[1]) else ["-1" + m[2]]))
            return
        if k == K.CHARACTER_LITERAL and self.texto(c) in self.letras:
            return self.pon(1, c, *(x for x in self.letras if x != self.texto(c)))
        if k == K.CXX_BOOL_LITERAL_EXPR:
            return self.pon(0, c, "false" if self.texto(c) == "true" else "true")
        if k == K.DECL_REF_EXPR:
            return self.pon(1, c, *list(dict.fromkeys(y for y, a, b in self.parientes.get(c.spelling, []) if a <= c.extent.start.offset < b))[:5])
        if k == K.ARRAY_SUBSCRIPT_EXPR and len(hs) == 2 or k == K.CALL_EXPR and c.spelling == "operator[]" and len(hs) == 3:
            self.casilla(c, hs[0], hs[-1])
            self.expresion(hs[0])
            return self.expresion(hs[-1])
        if k == K.CALL_EXPR:
            return self.llamada(c, hs)
        if k == K.MEMBER_REF_EXPR and c.spelling in ("first", "second") and hs and not self.en_macro(c.location.offset):
            t = self.texto(c)
            m = re.match(r"(?:const )?(?:std::)?(?:__\w+::)?pair<(.*)>", self.pela(hs[0]).type.get_canonical().spelling)
            if m and len({x.strip() for x in m[1].split(",")}) == 1 and t.endswith(c.spelling):
                self.pon(1, c, t[:-len(c.spelling)] + ("second" if c.spelling == "first" else "first"))
        if k == K.CONDITIONAL_OPERATOR and len(hs) == 3:
            self.pon(0, c, f"{self.texto(hs[0])} ? {self.texto(hs[2])} : {self.texto(hs[1])}")
        if k == K.CXX_NEW_EXPR or k == K.INIT_LIST_EXPR and any(self.pela(h).kind == K.LAMBDA_EXPR for h in hs):
            return
        for h in hs:
            if h.kind.is_expression():
                self.expresion(h)

    def cuenta(self, c: Any, op: str, izq: Any, der: Any) -> None:
        x, y = self.texto(izq), self.texto(der)
        if op in _COMPARA:
            self.pon(0, c, *(f"{x} {o} {y}" for o in _COMPARA[op]))
        elif op in _CUENTAS and c.type.get_canonical().kind in NUMEROS:
            fase, otros = _CUENTAS[op]
            self.pon(fase, c, *(f"{x} {o} {y}" for o in otros))
            if op == "-" and self.pela(der).kind != K.INTEGER_LITERAL:
                self.pon(1, c, f"{self.mas(der)} - {self.mas(izq)}", *([f"abs({x} {op} {y})"] if c.type.get_canonical().kind in (TK.INT, TK.LONG, TK.LONGLONG, TK.DOUBLE) else []))
            if op == "/" and self.es_entero(c):
                self.pon(1, c, f"({x} + {self.mas(der)} - 1) / {y}")
        elif op in ("&&", "||"):
            self.pon(0, c, f"{x} {'||' if op == '&&' else '&&'} {y}")
            self.pon(1, c, x, y)
        elif op == "=" and self.pela(izq).kind != K.DECL_REF_EXPR or op == "=" and x not in y:
            if izq.type.get_canonical().kind in NUMEROS and self.pela(der).kind != K.INTEGER_LITERAL:
                self.pon(1, c, f"{x} += {y}", *(f"{x} = {f}<decltype({x} + 0)>({x}, {y})" for f in ("max", "min")))
            if self.mod and self.mod not in y and self.pela(der).kind in (K.BINARY_OPERATOR, K.CALL_EXPR) and izq.type.get_canonical().kind in _ENTEROS:
                self.pon(1, der, f"({y}) % {self.mod}")

    def casilla(self, c: Any, base: Any, i: Any) -> None:
        if self.es_entero(i):
            self.uno_mas_o_menos(0, i)
        b = self.pela(base)
        hs = self.hijos(b)
        if b.kind == K.ARRAY_SUBSCRIPT_EXPR and len(hs) == 2 or b.kind == K.CALL_EXPR and b.spelling == "operator[]" and len(hs) == 3:
            if self.texto(hs[-1]) != self.texto(i) and self.es_entero(hs[-1]) and self.es_entero(i):
                self.pon(1, c, f"{self.texto(hs[0])}[{self.texto(i)}][{self.texto(hs[-1])}]")

    def llamada(self, c: Any, hs: List[Any]) -> None:
        f, args, t = c.spelling, list(c.get_arguments()), self.texto(c)
        nombre = next((h for h in hs if self.pela(h).kind in (K.DECL_REF_EXPR, K.MEMBER_REF_EXPR) and self.pela(h).spelling == f), None)
        if f in _PARECIDAS and nombre is not None and c.type.get_canonical().kind != TK.VOID:
            i = t.find(f)
            if 0 <= i <= 60 and t[:i].count("(") == 0:
                self.pon(0, c, t[:i] + _PARECIDAS[f] + t[i + len(f):])
        if f in ("sort", "stable_sort") and len(args) in (2, 3):
            a, b = c.extent.start.offset, self.inst.fin(c)
            if self.raw[b - 1:b] == b";":
                otra = f"{t[:-1]}, greater<>());" if len(args) == 2 else re.sub(r",\s*(?:std::)?greater<\w*(?: \w+)?>\(\)\s*\)$", ");", t)
                if otra != t:
                    self.orden(0, c.extent.start.line, a, b, otra, f"if (vz_es({{k}})) {{ {otra} }} else ")
        if f == "operator<<" and len(args) == 2 and self.pela(args[1]).kind in (K.DECL_REF_EXPR, K.BINARY_OPERATOR, K.ARRAY_SUBSCRIPT_EXPR, K.CALL_EXPR, K.MEMBER_REF_EXPR):      # contando desde 0, y se pedía desde 1
            self.uno_mas_o_menos(1, args[1])
        for h in hs:
            p = self.pela(h)
            if p.kind == K.MEMBER_REF_EXPR and p.spelling == f:           # v.size(): la v
                for q in self.hijos(p):
                    self.expresion(q)
            elif p.kind == K.DECL_REF_EXPR and p.spelling == f or not h.kind.is_expression():
                continue
            else:
                self.expresion(h)


def _cuantos_indices(tipo: str) -> Tuple[int, str]:
    """vector<string> → 2 y «char»."""
    s, n = tipo.removesuffix(" &").removeprefix("const "), 0
    while True:
        m = re.fullmatch(r"(?:std::)?(?:__\w+::)?vector<(.*)>", s) or re.fullmatch(r"(.*?)\[\d+\]((?:\[\d+\])*)", s) or re.fullmatch(r"(?:std::)?(?:__\w+::)?array<(.*), \d+>", s)
        if not m:
            break
        s, n = m[1] + (m[2] if m.re.groups > 1 else ""), n + 1
    return (n + 1, "char") if re.match(r"(?:std::)?(?:__\w+::)?basic_string<", s) else (n, s)


def _con_todo(p: _Programa, quita: Set[int]) -> str:
    """El programa con todos los cambios dentro, cada uno con su número, y vz_es() para saber cuál toca."""
    raw, cosas, abre, cierra, sueltas = p.raw, {}, {}, {}, []      # type: bytes, Dict[Tuple[int, int], List[Tuple[int, str]]], Any, Any, List[Tuple[int, int, str]]
    for k, (r, o) in enumerate(p.van):
        if k in quita:
            continue
        if o is None:
            cosas.setdefault((r.ini, r.fin), []).append((k, r.nuevo))
        else:
            sueltas.append((o.ini, o.fin, o.antes.replace("{k}", str(k)), o.luego))
    mete: List[Tuple[int, int, int, str]] = []                            # (dónde, ¿abre o cierra?, orden, texto)
    for (a, b), alts in cosas.items():
        elige = "".join(f"vz_es({k}) ? ({x}) : " for k, x in alts)
        mete.append((a, 1, -b, f"({elige}("))
        mete.append((b, 0, -a, "))"))
    for i, (a, b, antes, luego) in enumerate(sueltas):                    # por fuera de las expresiones que empiecen en el mismo sitio
        mete.append((a, 1, -10 ** 9 + i if a != b else -10 ** 9 - i, antes))
        if luego:
            mete.append((b, 0, 10 ** 9 - i, luego))
    res, va = [], 0
    for donde, _, _, x in sorted(mete, key=lambda q: q[:3]):
        res += [raw[va:donde], x.encode()]
        va = donde
    return _DELANTE + b"".join([*res, raw[va:]]).decode(errors="replace")


def prepara_en_su_estandar(codigo: str, entrada: str = "") -> Tuple[List[Retoque], Corre]:
    from traza import NoCompila
    try:
        return motor().en_su_estandar(lambda: prepara(codigo, entrada))
    except ErrorDeCompilacion as e:
        raise NoCompila(*explica(e, codigo), e.mensaje) from None


def prepara(codigo: str, entrada: str = "") -> Tuple[List[Retoque], Corre]:
    m = motor()
    with m.cerrojo:
        m.de = ""                                                         # lo que se compila aquí no es el programa de verdad
        clase, inst, previo, delante, juez = leetcode.de_cpp(codigo, entrada), m.inst, "", "", ""
        if clase:
            inst, previo = m._de_leetcode(codigo)
            delante = '#include "leetcode.hpp"\n' + leetcode.previo_cpp(codigo)
        analizado, _ = m._analiza(codigo, False, inst, previo)
        if clase:
            juez, m.falta = leetcode.juez_cpp(codigo, clase, inst.firmas(clase), entrada)
        p = _Programa(inst)
        p.van = _sin_repetir(p.van)
        quita: Set[int] = set()
        for intento in range(8):
            try:
                exe = shutil.copy(m.compilar(delante + _con_todo(p, quita) + juez), m.dir / ("retoques" + (".exe" if str(m.dir)[1:2] == ":" else "")))
                break
            except ErrorDeCompilacion as e:
                malos = {k for k, (r, _) in enumerate(p.van) if r.linea == e.linea or analizado.encode()[:r.ini].count(b"\n") + 1 == e.linea} - quita
                malos = {k for k in malos if p.van[k][0].pon} or malos      # primero se quita lo que se añade, que es lo que menos se sabe si se puede
                if intento == 7:
                    raise
                quita |= malos if malos and intento < 5 else {k for k, (r, _) in enumerate(p.van) if r.fase} if intento < 6 else set(range(len(p.van)))
    letra = _letras(analizado)
    todos = [(k, r._replace(ini=letra(r.ini), fin=letra(r.fin))) for k, (r, _) in enumerate(p.van) if k not in quita]
    todos.sort(key=lambda x: x[1].fase)
    tope = [0]                                                            # cuántas veces llama a vz_es() el programa sin cambiar, con cada entrada

    def hace(k: Optional[int], entrada: str) -> Dict[str, Any]:
        env = {"VIZ_CUENTA": "1"} if k is None else {"VIZ_RETOQUE": str(todos[k][0]), "VIZ_TOPE": str(20 * max(tope) + 100000)}
        with m.cerrojo:
            pasos, salida, stderr, rc = m.ejecutar(exe, entrada, 0, 2.0 if k is None else .5, None, env)
        if k is None:
            tope.append(int((re.findall(r"VIZ_VAN (\d+)", stderr) or ["0"])[-1]))
        return {"salida": salida, "error": {"tipo": "roto"} if rc or any("error" in x for x in pasos) else None}
    return [r for _, r in todos], hace


def _sin_repetir(van: List[Tuple[Retoque, Optional[_Orden]]]) -> List[Tuple[Retoque, Optional[_Orden]]]:
    vistos: Set[Tuple[int, int, str]] = set()
    return [x for x in van if (x[0][2:] not in vistos and not vistos.add(x[0][2:]))]      # type: ignore[func-returns-value]


def _letras(texto: str) -> Callable[[int], int]:
    """De un byte del programa a su letra."""
    if texto.isascii():
        return lambda i: i
    crudo = texto.encode()
    return lambda i: len(crudo[:i].decode(errors="ignore"))
