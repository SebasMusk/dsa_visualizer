"""retoques/de_cpp.py — los cambios pequeños que se prueban en un programa de C++, todos en el mismo ejecutable.

Compilar tarda medio segundo, y hay cientos. Así que se compila una sola vez un programa que los lleva todos, y al ejecutarlo se le dice cuál toca:
donde pone «i < n» queda «(vz_es(7) ? (i <= n) : vz_es(8) ? (i > n) : (i < n))». vz_es también cuenta las veces que se la llama, para dejar enseguida al que no
vaya a acabar nunca.
"""
from __future__ import annotations

import re
import shutil
import time
from typing import Any, Callable, Dict, Iterable, List, NamedTuple, Optional, Set, Tuple

from clang.cindex import CursorKind as K
from clang.cindex import TypeKind as TK

import leetcode
from cpp import ErrorDeCompilacion, explica, motor, sistema
from cpp.instrumentar import BUCLES, FUNCIONES, NUMEROS, STRUCTS
from vistas.hechos import sin_fallar

from . import Corre, Retoque, cabos, cabos_cpp, letras_de

_DELANTE = """#include "viz.hpp"\nstatic int vz_cual = [] { const char* p = getenv("VIZ_RETOQUE"); return p ? atoi(p) : -1; }(); static long long vz_van = 0, vz_tope = [] { const char* p = getenv("VIZ_TOPE"); return p ? atoll(p) : 1LL << 60; }(); """ \
           """static long long vz_pide = 0; static struct vz_dice { ~vz_dice() { if (getenv("VIZ_CUENTA")) fprintf(stderr, "\\nVIZ_VAN %lld %lld\\n", vz_van, vz_pide); } } vz_dira; """ \
           """static inline bool vz_es(int k) { if (++vz_van > vz_tope) _Exit(9); return k == vz_cual; }"""
# Cuánta memoria ha pedido, aunque ya la haya devuelto. Con un cambio se puede ir a pedir gigas, y el ordenador se queda parado
_MEMORIA = """ static long long vz_cabe = [] { const char* p = getenv("VIZ_CABE"); return p ? atoll(p) : 4LL << 30; }(); """ \
           """void* operator new(std::size_t n) { if (n > 1ULL << 40) throw std::bad_alloc(); if ((vz_pide += (long long)n) > vz_cabe && vz_cabe) _Exit(9); if (void* p = malloc(n ? n : 1)) return p; throw std::bad_alloc(); } """ \
           """void operator delete(void* p) noexcept { free(p); } void operator delete(void* p, std::size_t) noexcept { free(p); }"""
_EMPIEZA = """\n#line 1 "main.cpp"\n"""
_LETRAS = {TK.CHAR_S, TK.CHAR_U, TK.SCHAR, TK.UCHAR}
_ENTEROS = NUMEROS - {TK.BOOL, TK.FLOAT, TK.DOUBLE, TK.LONGDOUBLE}
_ENVUELVE = {K.UNEXPOSED_EXPR, K.PAREN_EXPR}
_REFERENCIAS = {K.TYPE_REF, K.TEMPLATE_REF, K.NAMESPACE_REF}
_COMPARA = {"<": ["<=", ">"], "<=": ["<", ">="], ">": [">=", "<"], ">=": [">", "<="], "==": ["!=", "<=", ">="], "!=": ["=="]}
_CUENTAS = {"+": (1, ["-"]), "-": (1, ["+"]), "*": (2, ["+"]), "/": (2, ["%"]), "%": (2, ["/"])}
_PARECIDAS = {"min": "max", "max": "min", "lower_bound": "upper_bound", "upper_bound": "lower_bound", "min_element": "max_element", "max_element": "min_element", "ceil": "floor", "floor": "ceil", "front": "back", "back": "front",
              "push_back": "push_front", "push_front": "push_back", "pop_back": "pop_front", "pop_front": "pop_back"}
_LETRA = rb"[A-Za-z_]\w*"
_CAMBIA = r"\b{0}\s*(?:\+\+|--|(?:[-+*/%&|^]|<<|>>)?=(?!=))|(?:\+\+|--|>>)\s*{0}\b|&\s*{0}\b"      # ¿se le da otro valor a esta variable?
_ESTE = "vz_es(\0)"                                                       # ¿toca este cambio?
_SIN = f"{{ if (!{_ESTE}) ", " }"                                         # la orden, si no toca. Entre llaves: si detrás hay un else, que no se crea que es de este if


class _Pieza(NamedTuple):
    """Uno de los sitios que toca un cambio. Si es una expresión, `nuevo` va en su lugar; si no, `antes` y `luego` van a los lados, con su número en \\0."""
    ini: int
    fin: int
    nuevo: Optional[str]
    antes: str = ""
    luego: str = ""


class _Programa:
    def __init__(self, inst: Any, entrada: str = "") -> None:
        self.inst, self.raw = inst, inst.raw
        self.van: List[Tuple[Retoque, List[_Pieza]]] = []
        self.macros = self._macros()
        self.letras = sorted(set(re.findall(r"'(?:[^'\\\s]|\\.)'", self.raw.decode(errors="replace"))) - {r"'\n'"})[:6]
        self.letras += [f"'{x}'" for x in letras_de(entrada) if f"'{x}'" not in self.letras]
        self.casillas: Optional[List[Tuple[str, int, str, int, int]]] = None
        self.quietas: Set[str] = set()                                    # las que son const
        self.sies: Set[str] = set()                                       # y las bool
        self.fuera: Optional[List[Tuple[str, str, str, int, int]]] = None
        self.finds: Optional[List[Tuple[str, int]]] = None
        self.miradas: Set[str] = set()                                    # las listas que ya se han mirado antes de donde se está, fuera de los bucles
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
        self.sin_contar()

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
        self.van += [(Retoque(fase, c.extent.start.line, a, b, x), [_Pieza(a, b, x)]) for x in nuevos if x != antes]

    def pon_otro(self, fase: int, c: Any, nuevos: Dict[str, str]) -> None:
        """{lo que se enseña: lo que se compila}. Para que max(a, b) valga aunque uno sea long long y el otro no."""
        a, b = self.de(c)
        if not self.en_macro(a) and not self.en_macro(b - 1):
            self.van += [(Retoque(fase, c.extent.start.line, a, b, x), [_Pieza(a, b, y)]) for x, y in nuevos.items()]

    def un_si(self, fase: int, c: Any, nuevo: str) -> None:
        """Algo que se mira, por otra cosa que se mira: a lo mejor es un puntero, y con ? : los dos lados tienen que ser lo mismo."""
        a, b = self.de(c)
        if not self.en_macro(a) and not self.en_macro(b - 1):
            self.van.append((Retoque(fase, c.extent.start.line, a, b, nuevo), [_Pieza(a, b, f"bool({nuevo})")]))

    def orden(self, fase: int, linea: int, a: int, b: int, nuevo: str, antes: str, luego: str = "", pon: str = "", donde: str = "") -> None:
        """`nuevo`: cómo quedaría escrito; `antes` y `luego`, lo que se pone a los lados para que pase cuando toque."""
        if not self.en_macro(a):
            self.van.append((Retoque(fase, linea, a, b, nuevo, pon, donde), [_Pieza(a, b, None, antes, luego)]))

    def mas(self, c: Any) -> str:
        t = self.texto(c)
        return t if self.pela(c).kind in (K.DECL_REF_EXPR, K.MEMBER_REF_EXPR, K.ARRAY_SUBSCRIPT_EXPR, K.CALL_EXPR, K.INTEGER_LITERAL) and c.kind != K.PAREN_EXPR else f"({t})"

    def de_aqui(self, d: Any) -> bool:
        """¿Está escrito en el programa?"""
        return d is not None and d.location.file is not None and d.location.file.name == self.inst.ruta

    def es_entero(self, c: Any) -> bool:
        return c.type.get_canonical().kind in _ENTEROS

    def signo(self, a: Any, b: Any) -> str:
        return re.sub(r"/\*.*?\*/|//[^\n]*|\s+", "", self.raw[a.extent.end.offset:b.extent.start.offset].decode(errors="replace"), flags=re.S)

    def uno_mas_o_menos(self, fase: int, c: Any) -> None:
        p = self.pela(c)
        if p.kind == K.INTEGER_LITERAL or not self.es_entero(c) or c.type.get_canonical().kind in _LETRAS:      # 'a' + 1 ya no es una letra, y se escribe 98
            return
        hs = self.hijos(p)
        if p.kind == K.BINARY_OPERATOR and len(hs) == 2 and self.signo(*hs) in ("+", "-") and self.texto(hs[1]) == "1":
            return self.pon(fase, c, self.texto(hs[0]), self.texto(hs[0]) + (" - 1" if self.signo(*hs) == "+" else " + 1"))
        t = self.texto(p) if p.kind == K.BINARY_OPERATOR and len(hs) == 2 and self.signo(*hs) in _CUENTAS else self.mas(c)      # n - i - 1 no necesita paréntesis
        self.pon(fase, c, f"{t} + 1", f"{t} - 1")

    # ── Funciones y órdenes ───────────────────────────────────────────────────
    def funcion(self, f: Any) -> None:
        self.esta = f
        cuerpo = next((h for h in f.get_children() if h.kind == K.COMPOUND_STMT), None)
        if cuerpo is None or not self.inst.es_llave(cuerpo) or re.search(r"\bconst(?:expr|eval)\b", self.raw[f.extent.start.offset:cuerpo.extent.start.offset].decode(errors="replace").split("(")[0]):
            return
        self.parientes = self._parientes(f, cuerpo)
        self.bloque(cuerpo, [])
        self.sin_caso_base(f, cuerpo)
        self.sin_ir_a_la_raiz(cuerpo, f.extent.start.line, "entra", [h for h in f.get_children() if h.kind == K.PARM_DECL])

    def sin_caso_base(self, f: Any, cuerpo: Any) -> None:
        """void mueve(int n) { mueve(n - 1); … }, y en ningún sitio pone cuándo se acaba."""
        ordenes = list(cuerpo.get_children())
        if not any(self.se_llama(s) for s in ordenes if s.kind not in (K.IF_STMT, *BUCLES) or s.kind == K.IF_STMT and self.se_llama(self.hijos(s)[0])):
            return
        recibe = [(h.spelling, h.type.get_canonical().kind) for h in f.get_children() if h.kind == K.PARM_DECL and h.spelling]
        nums, sale = [x for x, t in recibe if t in _ENTEROS][:4], f.result_type.get_canonical().kind
        otras = [x for x, tipo, _, a, _ in self._de_fuera() if tipo == "suelta" and a <= f.extent.start.offset][:3]
        conds = [f"{a} {s} {b}" for a, b in zip(nums, nums[1:]) for s in (">", ">=", "==")] + [f"{b} - {a} <= 1" for a, b in zip(nums, nums[1:])] + [f"{x} {s}" for x in nums[:3] for s in ("== 0", "<= 0", "< 0", "<= 1")] + [f"{x} {s} {y}" for x in nums[:2] for y in [*otras, *nums] if x != y for s in ("==", ">=")] \
            + [f"!{x}" for x, t in recibe if t == TK.POINTER]
        vuelve = [""] if sale == TK.VOID else [" true", " false"] if sale == TK.BOOL else [" nullptr", *(f" {x}" for x, t in recibe if t == TK.POINTER)] if sale == TK.POINTER else [" 0", " 1", *(f" {x}" for x in nums[:2])] if sale in NUMEROS else []
        i = cuerpo.extent.start.offset + 1
        for c in dict.fromkeys(conds):
            for v in vuelve:
                self.orden(0, f.extent.start.line, i, i, f" if ({c}) return{v};", f" if ({_ESTE} && ({c})) return{v};", pon=f"if ({c}) return{v};", donde="entra")

    def _finds(self, i: int) -> List[str]:
        """Las funciones que van de un nodo a su raíz, raiz(x), que sigue p[x] hasta que no puede más, y ya se conocen en la posición `i`."""
        if self.finds is None:
            self.finds = []
            suyas = [(f, f.spelling) for f in self.inst.propios() if f.kind == K.FUNCTION_DECL and f.result_type.kind in _ENTEROS]
            for v in [c for f in self.inst.propios() for c in f.walk_preorder() if c.kind == K.VAR_DECL and re.search(r"=\s*\[&?\]", self.texto(c)[:60])]:
                suyas += [(c, v.spelling) for c in v.walk_preorder() if c.kind == K.LAMBDA_EXPR][:1]
            for f, nombre in suyas:
                recibe, t = [h for h in f.get_children() if h.kind == K.PARM_DECL], self.texto(f)
                if len(recibe) == 1 and recibe[0].type.kind in _ENTEROS and re.search(rf"\w\[\s*{re.escape(recibe[0].spelling)}\s*\]", t) and re.search(rf"\bwhile\b|\b{re.escape(nombre)}\(\w+\[", t):
                    self.finds.append((nombre, f.extent.end.offset))
        return [x for x, desde in self.finds if desde <= i]

    def sin_ir_a_la_raiz(self, cuerpo: Any, linea: int, donde: str, vars_: List[Any]) -> None:
        """une(a, b), y se le olvida a = raiz(a). `vars_`: las que acaban de recibir un valor."""
        nums, i = [v.spelling for v in vars_ if v.spelling and v.type.get_canonical().kind in _ENTEROS][:3], cuerpo.extent.start.offset + 1
        for f in self._finds(i) if nums and self.inst.es_llave(cuerpo) else []:
            if f != self.esta.spelling:
                for xs in [[x] for x in nums] + [[x, y] for k, x in enumerate(nums) for y in nums[k + 1:]]:
                    c = ", ".join(f"{x} = {f}({x})" for x in xs) + ";"
                    self.orden(1, linea, i, i, " " + c, f" if ({_ESTE}) {{ {c} }}", pon=c, donde=donde)

    def _parientes(self, f: Any, cuerpo: Any) -> Dict[str, List[Tuple[str, int, int]]]:
        """Con qué otra se puede haber confundido cada variable: las que mueven los bucles, las que recibe la función y las que se declaran juntas, si son del
        mismo tipo. Y desde dónde hasta dónde existe."""
        de_f = f.extent.start.offset, f.extent.end.offset
        grupos: List[List[Tuple[Any, int, int]]] = [[(h, *de_f) for h in f.get_children() if h.kind == K.PARM_DECL], []]

        def mira(c: Any) -> None:
            for h in c.get_children():
                if h.kind == K.DECL_STMT or h.kind == K.VAR_DECL and c.kind == K.CXX_FOR_RANGE_STMT:
                    desde = 0 if h.kind == K.DECL_STMT else list(c.get_children())[-1].extent.start.offset      # en for (int v : g[u]), la v aún no está en g[u]
                    grupos.append([(v, max(desde, v.extent.end.offset), c.extent.end.offset) for v in (h.get_children() if h.kind == K.DECL_STMT else [h])])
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
        ordenes = list(b.get_children())
        for s in ordenes:
            self.una(s, bucles, True)
        for s, t in zip(ordenes, ordenes[1:]):
            if s.kind == t.kind == K.IF_STMT:
                self.sin_else(s, t)
            elif s.kind.is_expression() and t.kind.is_expression():       # a = b; b = a; no los cambia: los dos se quedan con lo de b
                m = re.fullmatch(r"([\w.]+(?:\[[^=;]*\])*)\s*=\s*([\w.]+(?:\[[^=;]*\])*)", self.texto(s))
                if m and re.sub(r"\s", "", self.texto(t)) == re.sub(r"\s", "", f"{m[2]}={m[1]}") and not self.en_macro(s.extent.start.offset):
                    a, b, c, d = s.extent.start.offset, self.inst.fin(s), t.extent.start.offset, self.inst.fin(t)
                    self.van.append((Retoque(0, s.extent.start.line, a, d, f"swap({m[1]}, {m[2]});"), [_Pieza(a, b, None, f"if ({_ESTE}) swap({m[1]}, {m[2]}); else ", ""), _Pieza(c, d, None, *_SIN)]))
        if any(self.se_llama(s) for s in ordenes):
            self.sin_deshacer(ordenes)

    def sin_else(self, s: Any, t: Any) -> None:
        """if (…) … if (…) …: a lo mejor la segunda era solo para cuando no pasa la primera."""
        hs, i, (a, b) = self.hijos(s), t.extent.start.offset, (s.extent.start.offset, s.extent.end.offset)
        if len(hs) == 2 and hs[0].kind.is_expression() and not any(map(self.en_macro, (a, b - 1, i, *self.de(hs[0])))):
            self.van.append((Retoque(1, t.extent.start.line, i, i, "else "), [_Pieza(a, a, None, "bool vz_si\0 = false; "), _Pieza(*self.de(hs[0]), None, "(vz_si\0 = bool(", "))"), _Pieza(i, i, None, f"if (!({_ESTE} && vz_si\0)) ")]))

    def se_llama(self, s: Any) -> bool:
        """¿Llama a la función en la que está?"""
        return any(c.kind == K.CALL_EXPR and c.spelling == self.esta.spelling and self.esta.spelling for c in s.walk_preorder())

    def sin_deshacer(self, ordenes: List[Any]) -> None:
        """usada[i] = true; prueba(i + 1); y al volver había que dejarlo como estaba."""
        for k, s in enumerate(ordenes):
            t, luego = self.raw[s.extent.start.offset:self.inst.fin(s)].decode(errors="replace"), next((x for x in ordenes[k + 1:] if self.se_llama(x)), None)
            m = re.fullmatch(r"([\w.]+(?:\[[^=;]*\]))\s*=\s*(true|1);|([\w.]+)\.(push|emplace)(_back)?\([^;]*\);", t)
            if m and luego is not None:
                c, i = f"{m[1]} = {'false' if m[2] == 'true' else '0'};" if m[1] else f"{m[3]}.pop{m[5] or ''}();", self.inst.fin(luego)
                self.orden(1, luego.extent.end.line, i, i, " " + c, f" if ({_ESTE}) {c}", pon=c, donde="detras")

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
            self.orden(1, s.extent.start.line, a, b, otra, f"{{ if ({_ESTE}) {otra} ", " }")
            return self.orden(1, s.extent.start.line, a, b, ";", *_SIN)
        if k == K.DECL_STMT:
            for h in hs:
                if h.kind in (K.VAR_DECL, K.UNEXPOSED_DECL):              # auto [a, b] = t[i];
                    self.declara(h)
                    if suelta and fin_ok and h.kind == K.VAR_DECL:
                        self.con_que_empieza(h, b)
            if suelta and fin_ok and not bucles:
                self.sin_ordenar(s)
            return
        if k == K.RETURN_STMT and hs:
            self.uno_mas_o_menos(1, hs[0])
        if k.is_expression():
            t = self.raw[a:b].decode(errors="replace")
            if re.match(r"(?:std::)?(?:ios\w*::sync|cin\.(?:tie|sync|exceptions)|cout\.(?:tie|sync))", t):
                return
            if fin_ok:
                self.orden(2, s.extent.start.line, a, b, ";", *_SIN)
                if suelta and not bucles:
                    self.sin_ordenar(s)
                self.lee(s, a, b, t)
                self.del_reves(s, a, b, t)
            return self.expresion(s)
        if k in BUCLES:
            cuerpo = hs[0] if k == K.DO_STMT else hs[-1] if hs else None
            if k == K.WHILE_STMT:
                self.un_igual(hs[0])
                self.sin_avanzar(hs[0], cuerpo)
                self.sin_sacar(hs[0], cuerpo)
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
                self.sin_ir_a_la_raiz(cuerpo, s.extent.start.line, "vuelta", [v for h in s.get_children() if h.kind in (K.VAR_DECL, K.UNEXPOSED_DECL) for v in ([h] if h.kind == K.VAR_DECL else h.get_children())] if k == K.CXX_FOR_RANGE_STMT else [])
                if not bucles:
                    self.sin_vaciar(cuerpo, s)
            if k == K.FOR_STMT and len(hs) == 4:
                self.otras_vueltas(s, hs, bucles)
            if suelta and fin_ok:
                self.y_al_acabar(s, cuerpo, b)
                self.fuera_del_bucle(s, cuerpo, b)
                if not bucles:
                    self.sin_ordenar(s)
                    self.sin_empezar(s)
                self.el_de_dentro_fuera(s, a)
            return self.uno_por_otro(s, cuerpo, a, b) if fin_ok and cuerpo is not None else None
        if k == K.IF_STMT and len(hs) > 1 and hs[0].kind.is_expression():
            si = hs[1]
            ordenes = list(si.get_children()) if si.kind == K.COMPOUND_STMT and self.inst.es_llave(si) else []
            if ordenes and ordenes[-1].kind not in (K.BREAK_STMT, K.CONTINUE_STMT, K.RETURN_STMT, K.IF_STMT, *BUCLES):      # y ahí había que dejarlo
                i = si.extent.end.offset - 1
                for c in (["break;", "continue;"] if bucles else []) + (["return;"] if self.esta.result_type.kind == TK.VOID else ["return 0;"] if self.esta.spelling == "main" and self.escribe(ordenes[-1]) else []):
                    self.orden(1, ordenes[-1].extent.end.line, i, i, c + " ", f"if ({_ESTE}) {c} ", pon=c, donde="detras")
            self.y_sigue(si, ordenes)
            self.sin_guardar(hs[0], si, bucles)
            if len(hs) == 3 and hs[2].kind != K.IF_STMT and fin_ok:       # if (…) ok = false; else ok = true;
                m = re.search(rb"\belse\b", self.raw[self.inst.fin(si):hs[2].extent.start.offset])
                a2, b2 = hs[2].extent.start.offset, self.inst.fin(hs[2])
                if m and re.fullmatch(r"\{?\s*\w+\s*=\s*(?:true|false|\d+)\s*;\s*\}?", self.raw[a2:b2].decode(errors="replace")) and not self.en_macro(a2):
                    self.van.append((Retoque(1, hs[2].extent.start.line, self.inst.fin(si), b2, ""), [_Pieza(a2, b2, None, *_SIN)]))
            if len(hs) == 2 and bucles and fin_ok:
                self.y_si_no(s, si, b)
            self.sin_marcar(s, hs[0], si, b if fin_ok and suelta else 0)
        if k in (K.IF_STMT, K.WHILE_STMT):
            self.un_igual(hs[0])
        for h in hs:                                                      # if, switch, return, try…
            if h.kind.is_expression():
                self.expresion(h)
            else:
                self.una(h, bucles)

    def escribe(self, s: Any) -> bool:
        return re.search(r"\b(?:cout|printf|puts|putchar)\b", self.texto(s)) is not None

    def y_sigue(self, si: Any, ordenes: List[Any]) -> None:
        """if (a[i] < 0) cout << "NO"; y al acabar el bucle escribe también el "SI". O con un break, que solo sale del bucle."""
        acaba = "return;" if self.esta.result_type.kind == TK.VOID else "return 0;" if self.esta.spelling == "main" else ""
        if acaba and si.kind.is_expression() and self.escribe(si) and self.raw[self.inst.fin(si) - 1:self.inst.fin(si)] == b";":
            a, b = si.extent.start.offset, self.inst.fin(si)
            self.orden(1, si.extent.start.line, a, b, f"{{ {self.raw[a:b].decode(errors='replace')} {acaba} }}", "{ ", f" if ({_ESTE}) {acaba} }}")
        elif acaba and len(ordenes) > 1 and ordenes[-1].kind == K.BREAK_STMT and self.escribe(ordenes[-2]):
            a, b = ordenes[-1].extent.start.offset, self.inst.fin(ordenes[-1])
            self.orden(1, ordenes[-1].extent.start.line, a, b, acaba, f"{{ if ({_ESTE}) {acaba} ", " }")

    def sin_guardar(self, cond: Any, si: Any, bucles: List[Any]) -> None:
        """if (x > mejor) en = i; y a mejor no le da nadie el nuevo valor."""
        c = self.pela(cond)
        lados = self.hijos(c)
        if not bucles or c.kind != K.BINARY_OPERATOR or len(lados) != 2 or self.signo(*lados) not in ("<", ">", "<=", ">="):
            return
        dentro, mueven = self.texto(bucles[-1]), {self.mueve(b) for b in bucles}
        for v, otro in (lados, lados[::-1]):
            x, o = self.texto(self.pela(v)), self.texto(otro)
            if self.pela(v).kind == K.DECL_REF_EXPR and x not in mueven and not v.type.is_const_qualified() and self.pela(otro).kind != K.INTEGER_LITERAL and not self.cambia(x, dentro) and x not in o:
                t = f"{x} = {o};"
                if si.kind == K.COMPOUND_STMT and self.inst.es_llave(si):
                    self.al_final(si, si.extent.end.offset - 1, t)
                elif si.kind.is_expression() and self.raw[self.inst.fin(si) - 1:self.inst.fin(si)] == b";":
                    a, b = si.extent.start.offset, self.inst.fin(si)
                    self.orden(1, si.extent.start.line, a, b, f"{{ {self.raw[a:b].decode(errors='replace')} {t} }}", "{ ", f" if ({_ESTE}) {{ {t} }} }}")

    def y_si_no(self, s: Any, si: Any, b: int) -> None:
        """if (a[i]) racha++; y cuando no, la racha tenía que volver a empezar."""
        t, antes = self.texto(si), self.raw[:s.extent.start.offset].decode(errors="replace")
        if si.kind != K.COMPOUND_STMT and not si.kind.is_expression():
            return
        for x in dict.fromkeys(m[1] or m[2] for m in re.finditer(r"(?<![\w.>\]])([A-Za-z_]\w*)\s*(?:\+\+|\+=|=\s*\1\s*\+)|\+\+\s*([A-Za-z_]\w*)\b(?!\s*[\[.])", t)):
            valen = re.findall(rf"(?<![\w.]){x}\s*=\s*([01])\s*[;,]", antes)
            if valen:
                c = f"{x} = {valen[-1]};"
                self.orden(1, s.extent.end.line, b, b, " else " + c, f" else if ({_ESTE}) {c}", pon="else " + c, donde="detras")

    def fuera_del_bucle(self, bucle: Any, cuerpo: Any, b: int) -> None:
        """Escribe lo que lleva en cada vuelta, y solo tenía que hacerlo al final."""
        ordenes = list(cuerpo.get_children()) if cuerpo is not None and cuerpo.kind == K.COMPOUND_STMT and self.inst.es_llave(cuerpo) else []
        if len(ordenes) < 2 or not ordenes[-1].kind.is_expression() or not self.escribe(ordenes[-1]):
            return
        s, a = ordenes[-1], bucle.extent.start.offset
        i, j = s.extent.start.offset, self.inst.fin(s)
        t, previa = self.raw[i:j].decode(errors="replace"), self.inst.fin(ordenes[-2])
        if any(map(self.en_macro, (i, j - 1, b - 1))) or any(self.de_aqui(c.referenced) and a <= c.referenced.location.offset < b for c in s.walk_preorder() if c.kind == K.DECL_REF_EXPR):
            return
        sangria = re.search(rb"[ \t]*$", self.raw[:a])[0].decode()        # type: ignore[index]
        nuevo = self.raw[j:b].decode(errors="replace") + "\n" + sangria + t
        self.van.append((Retoque(1, s.extent.start.line, previa, b, nuevo), [_Pieza(i, j, None, *_SIN), _Pieza(b, b, None, "", f" if ({_ESTE}) {{ {t} }}")]))

    def un_igual(self, cond: Any) -> None:
        """if (a = b)."""
        for c in cond.walk_preorder():
            hs = self.hijos(c)
            if c.kind == K.BINARY_OPERATOR and len(hs) == 2 and self.signo(*hs) == "=":
                self.pon(0, c, f"{self.texto(hs[0])} == {self.texto(hs[1])}")

    def cambia(self, x: str, texto: str) -> bool:
        return re.search(_CAMBIA.format(re.escape(x)), texto) is not None

    def sin_sacar(self, cond: Any, cuerpo: Any) -> None:
        """while (!q.empty()) { int u = q.front(); … }, y no la saca nadie."""
        for x in dict.fromkeys(re.findall(r"\b(\w+)\s*\.\s*(?:empty|size)\s*\(", self.texto(cond))):
            if cuerpo.kind != K.COMPOUND_STMT or not self.inst.es_llave(cuerpo) or re.search(rf"\b{x}\s*\.\s*(?:pop|erase|clear)", self.texto(cuerpo)):
                continue
            s = next((s for s in cuerpo.get_children() if re.search(rf"\b{x}\s*\.\s*(?:front|top|back)\s*\(", self.texto(s))), None)
            if s is not None and self.raw[self.inst.fin(s) - 1:self.inst.fin(s)] == b";":
                de_atras = "_back" if re.search(rf"\b{x}\s*\.\s*back\s*\(", self.texto(s)) else "_front" if re.search(rf"(?<!, )(?<!,)\b(?:vector|deque)\b[^;(]*\b{x}\b", self.raw.decode(errors="replace")) and not re.search(rf"\bpriority_queue\b[^;]*\b{x}\b", self.raw.decode(errors="replace")) else ""
                c, b = f"{x}.pop{de_atras}();", self.inst.fin(s)
                self.orden(0, s.extent.end.line, b, b, " " + c, f" if ({_ESTE}) {c}", pon=c, donde="detras")

    def sin_avanzar(self, cond: Any, cuerpo: Any) -> None:
        """while (i < n) { … }, y a la i no se le suma nada."""
        dentro, i = self.texto(cond) + self.texto(cuerpo), cuerpo.extent.end.offset - 1
        if cuerpo.kind == K.COMPOUND_STMT and self.inst.es_llave(cuerpo):
            mira = list(dict.fromkeys(c.spelling for c in cond.walk_preorder() if c.kind == K.DECL_REF_EXPR and self.es_entero(c)))
            usa = [c.spelling for c in cuerpo.walk_preorder() if c.kind == K.DECL_REF_EXPR and self.es_entero(c) and self.de_aqui(c.referenced) and c.referenced.location.offset < cond.extent.start.offset and not c.referenced.type.is_const_qualified()]
            for x in [*mira, *[x for x in dict.fromkeys(usa) if x not in mira][:3]]:      # while (repite(y)) …, o y solo sale dentro
                for c in [] if self.cambia(x, dentro) else [f"{x}++;", f"{x}--;"]:
                    self.al_final(cuerpo, i, c, 0 if x in mira else 2)
                    if x not in mira:
                        self.orden(2, cond.extent.start.line, cuerpo.extent.start.offset + 1, cuerpo.extent.start.offset + 1, " " + c, f" if ({_ESTE}) {{ {c} }}", pon=c, donde="vuelta")

    def al_final(self, bloque: Any, i: int, c: str, fase: int = 1) -> None:
        """Una orden más, antes de la llave que lo cierra."""
        ordenes = list(bloque.get_children())
        self.orden(fase, ordenes[-1].extent.end.line if ordenes else bloque.extent.start.line, i, i, c + " ", f"if ({_ESTE}) {{ {c} }} ", pon=c, donde="detras")

    def sin_contar(self) -> None:
        """int cuantos = 0; y no cambia nunca."""
        todo = self.raw.decode(errors="replace")
        for x, tipo, _, desde, hasta in self._de_fuera():
            if tipo != "suelta" or x in self.sies or self.cambia(x, todo[len(self.raw[:desde].decode(errors="replace")):]) or not re.search(rb"[={]\s*[01]\s*\}?$", self.raw[:desde]):
                continue
            for f in self.inst.propios():
                for c in f.walk_preorder() if f.kind in FUNCIONES else ():
                    if c.kind in (K.IF_STMT, *BUCLES) and desde <= c.extent.start.offset < hasta:
                        for h in c.get_children():
                            if h.kind == K.COMPOUND_STMT and self.inst.es_llave(h):
                                suma = [y for y in [self.mueve(c)] if y and c.kind == K.CXX_FOR_RANGE_STMT] + re.findall(r"cin\s*>>\s*(\w+)\s*;", self.texto(h))[:1]
                                for o in [f"{x}++;"] + [f"{x} += {y};" for y in suma]:
                                    self.al_final(h, h.extent.end.offset - 1, o)

    def sin_marcar(self, s: Any, cond: Any, si: Any, fin: int) -> None:
        """if (!visto[v]) ve(v); y nadie apunta que ya se ha visto."""
        van, sin = [cond], re.sub(r"\s", "", self.raw.decode(errors="replace"))
        while van:
            c = self.pela(van.pop())
            hs, no = self.hijos(c), False
            if c.kind == K.BINARY_OPERATOR and len(hs) == 2:
                op = self.signo(*hs)
                if op in ("&&", "||"):
                    van += hs
                    continue
                if op != "==" or self.texto(hs[1]) not in ("0", "false"):
                    continue
                c, no = self.pela(hs[0]), True
            elif c.kind == K.UNARY_OPERATOR and self.texto(c).startswith("!") and len(hs) == 1:
                c, no = self.pela(hs[0]), True
            if c.kind == K.CALL_EXPR and c.spelling == "operator bool":      # en un vector<bool>
                c = next((x for x in c.walk_preorder() if x.kind == K.CALL_EXPR and x.spelling == "operator[]"), c)
            if not (c.kind == K.ARRAY_SUBSCRIPT_EXPR or c.kind == K.CALL_EXPR and c.spelling == "operator[]") or c.type.get_canonical().get_pointee().kind == TK.INVALID and c.type.get_canonical().kind not in NUMEROS | {TK.RECORD}:
                continue
            e = self.texto(c)
            if re.sub(r"\s", "", e) + "=" in sin.replace("==", ""):
                continue
            o = f"{e} = true;"
            if no and si.kind == K.COMPOUND_STMT and self.inst.es_llave(si):
                i = si.extent.start.offset + 1
                self.orden(1, s.extent.start.line, i, i, " " + o, f" if ({_ESTE}) {{ {o} }}", pon=o, donde="detras")
            elif no and si.kind.is_expression():
                a, b = si.extent.start.offset, self.inst.fin(si)
                self.orden(1, s.extent.start.line, a, b, f"{{ {o} {self.raw[a:b].decode(errors='replace')} }}", f"{{ if ({_ESTE}) {{ {o} }} ", " }")
            elif not no and fin and re.search(r"\b(?:continue|return|break)\b[^;]*;\s*\}?$", self.raw[si.extent.start.offset:fin].decode(errors="replace")):
                self.orden(1, s.extent.end.line, fin, fin, " " + o, f" if ({_ESTE}) {{ {o} }}", pon=o, donde="detras")

    def sin_vaciar(self, cuerpo: Any, bucle: Any) -> None:
        """while (t--) { … }: algo de fuera que en cada caso tenía que empezar otra vez."""
        i = cuerpo.extent.start.offset + 1
        for x, tipo, empieza, desde, hasta in self._de_fuera():
            if desde <= bucle.extent.start.offset and i < hasta and re.search(rf"\b{x}\b", self.raw[desde:].decode(errors="replace")):
                cada_una = f"for (auto& vz_x : {x}) vz_x = {{}};"
                for c in {"suelta": [f"{x} = {empieza};"], "lista": [f"{x}.clear();", f"{x}.assign({x}.size(), {{}});"], "clear": [f"{x}.clear();"], "varias": [cada_una], "array": [f"memset({x}, 0, sizeof {x});"]}[tipo]:
                    self.orden(1, bucle.extent.start.line, i, i, " " + c, f" if ({_ESTE}) {{ {c} }}", pon=c.replace("vz_x", "y"), donde="vuelta")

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
                    if t.kind == TK.BOOL:
                        self.sies.add(v.spelling)
                    de = t
                    while de.kind == TK.CONSTANTARRAY:
                        de = de.get_array_element_type().get_canonical()
                    como = "suelta" if t.kind in NUMEROS else "array" if t.kind == TK.CONSTANTARRAY and de.kind in NUMEROS else "varias" if t.kind == TK.CONSTANTARRAY else "lista" if re.match(r"(?:std::)?(?:__\w+::)?vector<", t.spelling) else \
                        "clear" if re.match(r"(?:std::)?(?:__\w+::)?(?:unordered_)?(?:multi)?(?:map|set|basic_string|deque)<|(?:std::)?string$", t.spelling) else ""
                    m = re.search(rb"=\s*([^=,;]+)$", self.raw[v.location.offset:v.extent.end.offset])
                    if como:
                        self.fuera.append((v.spelling, como, m[1].decode(errors="replace").strip() if m and como == "suelta" else "0", v.extent.end.offset, len(self.raw) if cuerpo is None else cuerpo.extent.end.offset))
        return self.fuera

    def se_ordena(self, x: str) -> bool:
        """¿Es una lista, o un texto, y lo que lleva dentro se puede comparar? Un struct, solo si dice cómo."""
        tipo = next((c.type.get_canonical().spelling for f in self.inst.propios() for c in f.walk_preorder() if c.kind == K.VAR_DECL and c.spelling == x), "")
        suyos = {c.spelling for c in self.inst.propios() if c.kind in STRUCTS}
        return bool(re.match(r"(?:std::)?(?:__\w+::)?(?:(?:vector|basic_string|deque)<|string$)", tipo)) and "complex<" not in tipo and (not suyos & set(re.findall(r"\w+", tipo)) or b"operator<" in self.raw.replace(b" ", b""))

    def sin_ordenar(self, s: Any) -> None:
        """Una lista que se recorre, o de la que se mira una casilla, sin haberla ordenado."""
        a = s.extent.start.offset
        dentro = self.raw[a:s.extent.end.offset].decode(errors="replace")
        for x, tipo, _, desde, hasta in self._de_fuera():
            mira = rf"\b{x}\b" if s.kind in BUCLES else rf"\b{x}(?:\[[^\]]*\](?!\s*[-+*/]?=[^=])|\.(?:front|back)\()"
            if tipo in ("lista", "clear") and desde <= a < hasta and re.search(mira, dentro) and not re.search(rf">>\s*{x}\b|&\s*(\w+)\s*:\s*{x}\s*\).*>>\s*\1\b", dentro, re.S) and (s.kind in BUCLES or x not in self.miradas) and self.se_ordena(x):
                self.miradas.add(x)
                for c in (f"sort({x}.begin(), {x}.end());", f"sort({x}.rbegin(), {x}.rend());"):
                    self.orden(1, s.extent.start.line, a, a, c + " ", f"if ({_ESTE}) {c} ", pon=c, donde="delante")

    def sin_empezar(self, bucle: Any) -> None:
        """Una tabla que se va rellenando a partir de la primera casilla, y a la primera casilla no se le ha dado nada."""
        a, todo = bucle.extent.start.offset, self.raw.decode(errors="replace")
        dentro = self.raw[a:bucle.extent.end.offset].decode(errors="replace")
        for x, cuantos, tipo, desde, hasta in sorted(set(self.lista_de_casillas())):
            if cuantos <= 2 and x not in self.quietas and tipo in ("int", "long long", "long", "bool", "double") and desde <= a < hasta and re.search(rf"\b{x}\[", dentro) and not re.search(rf">>\s*{x}\b|&\s*\w+\s*:\s*{x}\s*\)", todo) \
                    and not re.search(rf"\b{x}(\[\s*0\s*\]){{{cuantos}}}\s*=[^=]", todo):
                for c in ([f"{x}[0] = 1;", f"{x}[0] = 0;", f"{x}[1] = 1;", f"{x}[1] = 0;"] if cuantos == 1 else [f"{x}[0][0] = 1;", f"{x}[0][0] = 0;"]):
                    self.orden(2, bucle.extent.start.line, a, a, c + " ", f"if ({_ESTE}) {c} ", pon=c, donde="delante")

    def y_al_acabar(self, bucle: Any, cuerpo: Any, b: int) -> None:
        """mejor = max(mejor, racha), en cada vuelta en que se corta. Y después de la última, también."""
        a, van = bucle.extent.start.offset, [cuerpo] if cuerpo is not None else []
        while van:
            s = van.pop(0)
            if s.kind in (K.COMPOUND_STMT, K.IF_STMT):
                van += [h for h in s.get_children() if h.kind == K.COMPOUND_STMT or h.kind == K.IF_STMT or h.kind.is_expression()][1 if s.kind == K.IF_STMT else 0:]
            t = self.raw[s.extent.start.offset:self.inst.fin(s)].decode(errors="replace")
            if (s.kind == K.IF_STMT or s.kind.is_expression()) and "\n" not in t and len(t) < 100 and t.endswith((";", "}")) and not t.startswith(("cin", "++", "--")) and not re.search(r"\b(?:break|continue|return)\b|>>|^\w+(?:\+\+|--);", t) \
                    and not any(self.de_aqui(c.referenced) and a <= c.referenced.location.offset < b for c in s.walk_preorder() if c.kind == K.DECL_REF_EXPR):
                self.orden(1, bucle.extent.end.line, b, b, " " + t, f" if ({_ESTE}) {{ {t} }}", pon=t, donde="detras")

    def otras_vueltas(self, s: Any, hs: List[Any], bucles: List[Any]) -> None:
        """for (int j = 0; j < n; j++), dentro del de la i: a lo mejor era desde i, o solo hasta i. Y uno solo, a lo mejor era al revés."""
        d, cond, paso, _ = hs
        v = next((h for h in self.hijos(d) if h.kind == K.VAR_DECL), None) if d.kind == K.DECL_STMT else None
        empieza = next((h for h in self.hijos(v) if h.kind.is_expression()), None) if v is not None else self.hijos(d)[1] if d.kind == K.BINARY_OPERATOR else None
        lados = self.hijos(cond)
        if empieza is None or v is not None and v.type.kind == TK.LVALUEREFERENCE or cond.kind != K.BINARY_OPERATOR or len(lados) != 2 or v is not None and len(self.hijos(d)) != 1:
            return
        op, j, hasta = self.signo(*lados), self.texto(lados[0]), lados[1]
        for i in [x for x in map(self.mueve, bucles[-1:]) if x and re.search(rf"\b{x}\b", self.texto(empieza)) and "*" in self.texto(empieza)]:
            if self.texto(paso) in (f"{j}++", f"++{j}", f"{j} += 1"):     # los múltiplos van de i en i
                self.pon(1, paso, f"{j} += {i}")
        for i in [x for x in map(self.mueve, bucles[-2:]) if x and x != j]:
            if self.pela(empieza).kind == K.INTEGER_LITERAL:
                self.pon(0, empieza, f"{i} + 1", i)
            if self.pela(hasta).kind in (K.DECL_REF_EXPR, K.INTEGER_LITERAL) and op in ("<", "<="):
                self.pon(1, hasta, i, f"{i} + 1")
        self.uno_mas_o_menos(1, hasta)
        p, sube = self.texto(paso), op in ("<", "<=")
        if self.texto(empieza) == "0" and op == "<":
            piezas = [_Pieza(*self.de(empieza), "1"), _Pieza(*self.de(cond), f"{j} <= {self.texto(hasta)}")]
            if not any(self.en_macro(q) for x in piezas for q in (x.ini, x.fin - 1)):
                nuevo = "1" + self.raw[piezas[0].fin:piezas[1].ini].decode(errors="replace") + str(piezas[1].nuevo)
                self.van.append((Retoque(1, s.extent.start.line, piezas[0].ini, piezas[1].fin, nuevo), piezas))
        if p in ((f"{j}++", f"++{j}", f"{j} += 1") if sube else (f"{j}--", f"--{j}", f"{j} -= 1")) and op in ("<", "<=", ">", ">="):
            uno = {"<": " - 1", ">": " + 1"}.get(op, "")
            piezas = [_Pieza(*self.de(empieza), (self.mas(hasta) if uno else self.texto(hasta)) + uno), _Pieza(*self.de(cond), f"{j} {'>=' if sube else '<='} {self.texto(empieza)}"), _Pieza(*self.de(paso), f"{j}{'--' if sube else '++'}")]
            a, b = self.de(empieza)[0], self.de(paso)[1]
            if not any(self.en_macro(q) for x in piezas for q in (x.ini, x.fin - 1)):
                nuevo = f"{piezas[0].nuevo}{self.raw[piezas[0].fin:piezas[1].ini].decode(errors='replace')}{piezas[1].nuevo}{self.raw[piezas[1].fin:piezas[2].ini].decode(errors='replace')}{piezas[2].nuevo}"
                self.van.append((Retoque(1, s.extent.start.line, a, b, nuevo), piezas))

    def el_de_dentro_fuera(self, s: Any, a: int) -> None:
        """for i, for j, for k: d[i][j] = min(d[i][j], d[i][k] + d[k][j]), y el de la k iba el primero."""
        van, cabezas, c = [], [], s
        while c is not None and c.kind in (K.FOR_STMT, K.CXX_FOR_RANGE_STMT):
            cuerpo = self.hijos(c)[-1]
            cabezas.append(self.raw[c.extent.start.offset:cuerpo.extent.start.offset].decode(errors="replace"))
            van.append((c, cuerpo))
            solo = list(cuerpo.get_children()) if cuerpo.kind == K.COMPOUND_STMT else [cuerpo]
            c = solo[0] if len(solo) == 1 else None
        if len(van) != 3 or any("//" in x or "\n" in x.strip() for x in cabezas) or any(a <= q < van[2][1].extent.start.offset for q, _ in self.macros):
            return
        suyas = [v.spelling for c, _ in van[:2] for v in c.walk_preorder() if v.kind == K.VAR_DECL and v.extent.start.offset < van[2][0].extent.start.offset]
        if any(re.search(rf"\b{re.escape(v)}\b", cabezas[2]) for v in suyas if v):
            return
        uno, dos, tres = (x.strip() for x in cabezas)
        entre = [self.raw[c.extent.start.offset:(van[i + 1][0] if i < 2 else cuerpo).extent.start.offset].decode(errors="replace")[len(x):] for i, ((c, cuerpo), x) in enumerate(zip(van, (uno, dos, tres)))]
        hace = self.raw[van[2][1].extent.start.offset:self.inst.fin(van[2][0])].decode(errors="replace")
        self.orden(1, s.extent.start.line, a, van[2][1].extent.start.offset, tres + entre[0] + uno + entre[1] + dos + entre[2], f"if ({_ESTE}) {{ {tres} {uno} {dos} {hace} }} else ")

    def uno_por_otro(self, s: Any, cuerpo: Any, a: int, b: int) -> None:
        """Dos bucles, uno dentro del otro, y era al revés: primero las monedas y luego cada cantidad."""
        dentro = next(iter(cuerpo.get_children()), None) if cuerpo.kind == K.COMPOUND_STMT and len(list(cuerpo.get_children())) == 1 else cuerpo
        if dentro is None or s.kind not in (K.FOR_STMT, K.CXX_FOR_RANGE_STMT) or dentro.kind not in (K.FOR_STMT, K.CXX_FOR_RANGE_STMT):
            return
        i, j = dentro.extent.start.offset, self.hijos(dentro)[-1].extent.start.offset
        if any(a <= q < j for q, _ in self.macros):
            return
        uno, otro, hace = (self.raw[x:y].decode(errors="replace") for x, y in ((a, cuerpo.extent.start.offset), (i, j), (j, self.inst.fin(dentro))))
        entre = self.raw[cuerpo.extent.start.offset:i].decode(errors="replace")
        suyas = [v.spelling for d in s.get_children() for v in ([d] if d.kind == K.VAR_DECL else d.get_children() if d.kind == K.DECL_STMT and d is not cuerpo else []) if v.kind == K.VAR_DECL]
        if "\n" not in uno.strip() + otro.strip() and "//" not in uno + otro and not any(re.search(rf"\b{re.escape(v)}\b", otro) for v in suyas if v):
            self.orden(1, s.extent.start.line, a, j, otro.rstrip() + " " + entre + uno.rstrip() + " ", f"if ({_ESTE}) {{ {otro} {uno} {hace} }} else ")

    def mueve(self, f: Any) -> str:
        """La variable de un bucle, si es un número."""
        d = next(iter(f.get_children()), None)
        if f.kind == K.FOR_STMT and d is not None and d.kind == K.DECL_STMT:
            return next((v.spelling for v in d.get_children() if v.kind == K.VAR_DECL and v.type.get_canonical().kind in _ENTEROS), "")
        return d.spelling if f.kind == K.CXX_FOR_RANGE_STMT and d is not None and d.kind == K.VAR_DECL and d.type.get_canonical().kind in _ENTEROS else ""

    def del_reves(self, s: Any, a: int, b: int, t: str) -> None:
        """g[a].push_back(b), y en un grafo que no tiene sentidos hace falta también g[b].push_back(a)."""
        m = re.fullmatch(r"([\w.]+)\[([^\[\]]+)\]\.(push_back|emplace_back|insert|emplace|push)\((.*)\);", t) or re.fullmatch(r"([\w.]+)\[([^\[\]]+)\]()\[([^\[\]]+)\]\s*(=\s*[^=].*);", t)
        if not m:
            return
        g, i, llama, que = m[1], m[2], m[3], m[4]
        for x in dict.fromkeys(y.strip() for y in re.split(r"[{},]", que) if y.strip() and y.strip() != i):
            otro = re.sub(rf"(?<![\w.]){re.escape(x)}(?![\w.])", lambda _: i, que)
            c = f"{g}[{x}].{llama}({otro});" if llama else f"{g}[{x}][{i}] {m[5]};"
            if re.sub(r"\s", "", c) not in re.sub(r"\s", "", self.raw.decode(errors="replace")):
                self.van.append((Retoque(1, s.extent.end.line, b, b, " " + c, c, "detras"), [_Pieza(a, b, None, "{ ", f" if ({_ESTE}) {c} }}")]))

    def lee(self, s: Any, a: int, b: int, t: str) -> None:
        """cin >> n >> m, al revés."""
        m = re.fullmatch(r"(cin\s*>>\s*)([\w\[\].]+)(\s*>>\s*)([\w\[\].]+)((?:\s*>>\s*[\w\[\].]+)*\s*;)", t)
        if m:
            nuevo = f"{m[1]}{m[4]}{m[3]}{m[2]}{m[5]}"
            self.orden(0, s.extent.start.line, a, b, nuevo, f"if ({_ESTE}) {{ {nuevo} }} else ")
            leidas = [c.spelling for c in s.walk_preorder() if c.kind == K.DECL_REF_EXPR and c.type.get_canonical().kind in _ENTEROS][:3]
            for f in self._finds(b):
                for xs in [[x] for x in leidas] + [[x, y] for k, x in enumerate(leidas) for y in leidas[k + 1:]]:
                    c = ", ".join(f"{x} = {f}({x})" for x in xs) + ";"
                    self.orden(1, s.extent.start.line, b, b, " " + c, f" if ({_ESTE}) {{ {c} }}", pon=c, donde="detras")
            luego = self.raw[b:].decode(errors="replace")                 # se numeran desde 1, y las casillas, desde 0
            enteras = {c.spelling for c in s.walk_preorder() if c.kind == K.DECL_REF_EXPR and self.es_entero(c) and c.type.get_canonical().kind not in _LETRAS}
            indices = [x for x in re.findall(r">>\s*([A-Za-z_]\w*)\s*(?=>>|;)", t) if x in enteras and re.search(rf"\[\s*{x}\s*\]", luego)]
            if indices:
                c = ", ".join(f"{x}--" for x in indices) + ";"
                self.orden(1, s.extent.start.line, b, b, " " + c, f" if ({_ESTE}) {{ {c} }}", pon=c, donde="detras")

    def con_que_empieza(self, v: Any, fin: int) -> None:
        """vector<int> dist(n); empieza con ceros, y tenía que empezar con -1, con 1 o con infinito."""
        t, x = self.texto(v), v.spelling
        m = re.search(rf"\b{re.escape(x)}\(([^(),{{}}]+)\)$", t) if x else None
        dentro = re.search(rf"\b{re.escape(x)}\([^(),{{}}]+,\s*(?:std::)?vector<[^<>]+>\(([^(),{{}}]+)\)\)$", t) if x and not m else None
        q, tipo = m or dentro, re.sub(r"\bstd::|\b__\w+::", "", v.type.get_canonical().spelling)
        if not q or not re.match(rf"{'' if m else 'vector<'}vector<(?:int|long long|long|double)[,>]", tipo):
            return
        a = v.extent.start.offset + len(t[:q.end(1)].encode())
        for z in ("-1", "1", "1e9"):
            c = f"{x}.assign({x}.size(), {z});" if m else f"for (auto& vz_f : {x}) vz_f.assign(vz_f.size(), {z});"
            if not self.en_macro(a):
                self.van.append((Retoque(1, v.extent.start.line, a, a, f", {z}"), [_Pieza(fin, fin, None, "", f" if ({_ESTE}) {{ {c} }}")]))

    def declara(self, v: Any) -> None:
        if v.type.is_const_qualified() or "constexpr" in self.raw[v.extent.start.offset:v.extent.end.offset].decode(errors="replace"):
            return
        for h in self.hijos(v):
            if h.kind.is_expression() and re.search(rb"=|\(|\{", self.raw[v.location.offset:h.extent.start.offset + 1]) and not re.search(rb"\[\s*$", self.raw[v.location.offset:h.extent.start.offset]):
                p = self.pela(h)
                if p.kind == K.INTEGER_LITERAL and self.texto(p) in ("0", "1") and v.type.get_canonical().kind in (TK.INT, TK.LONG, TK.LONGLONG):      # mejor = 0, y no llega ninguno mayor
                    self.pon(0, p, "INT_MIN", "INT_MAX")
                elif v.type.get_canonical().kind in _ENTEROS:
                    self.uno_mas_o_menos(1, h)
                self.expresion(h)

    def guardas(self, cuerpo: Any, bucles: List[Any]) -> None:
        """for (…) for (…) cuantas++; A lo mejor solo tocaba en algunas: if (g[i][j] != '.') continue;"""
        if next((h.kind in BUCLES for h in cuerpo.get_children()), True):      # for i: for j: …, se mira en el de dentro
            return
        mueven, i = [x for x in map(self.mueve, bucles) if x], cuerpo.extent.start.offset + 1
        if not mueven:
            return
        recibe = [h.spelling for h in self.esta.get_children() if h.kind == K.PARM_DECL and h.type.get_canonical().kind in _ENTEROS and h.spelling]
        usa = self.texto(self.esta)
        for x in dict.fromkeys([*mueven[:-1], *recibe]):                  # for (int v : g[u]): el padre también es vecino. O for i, for j: uno consigo mismo
            sin_usar = len(re.findall(rf"\b{re.escape(x)}\b", usa)) < 2
            self.orden(0 if sin_usar else 1, bucles[-1].extent.start.line, i, i, f" if ({mueven[-1]} == {x}) continue;", f" if ({_ESTE} && {mueven[-1]} == {x}) continue;", pon=f"if ({mueven[-1]} == {x}) continue;", donde="vuelta")
        cuenta = any(re.fullmatch(r"(?:\+\+)?\s*\w+\s*(?:\+\+|\+=\s*1)?", t) and ("++" in t or "+=" in t) for t in (self.texto(h) for h in cuerpo.get_children() if h.kind.is_expression()))      # en todas las vueltas, sin mirar nada: es raro
        for x, cuantos, tipo, desde, hasta in sorted(self.lista_de_casillas()):
            if cuantos > len(mueven) or cuantos > 2 or not desde <= i < hasta:
                continue
            e = f"{x}[{mueven[-1]}]" if cuantos == 1 else f"{x}[{mueven[-2]}][{mueven[-1]}]"
            conds = [f"{e} {s} {t}" for t in self.letras for s in ("!=", "==")] if tipo == "char" else [e, "!" + e] if tipo in ("bool", "int", "long long") else []
            if tipo == "char" and cuantos == 2:                           # un muro, o una casilla en la que ya se ha estado
                conds += [f"{c} || {y}[{mueven[-2]}][{mueven[-1]}]" for c in conds for y, n, t, a, b in sorted(self.lista_de_casillas()) if n == 2 and t in ("bool", "int") and a <= i < b]
            for c in conds:
                self.orden(0 if cuenta and cuantos == 2 else 2, bucles[-1].extent.start.line, i, i, f" if ({c}) continue;", f" if ({_ESTE} && ({c})) continue;", pon=f"if ({c}) continue;", donde="vuelta")

    def lista_de_casillas(self) -> List[Tuple[str, int, str, int, int]]:
        """Las listas y las tablas que se miran por posición: cuántos índices llevan, qué hay en cada casilla, y desde dónde hasta dónde existen."""
        if self.casillas is None:
            self.casillas = []

            def mira(c: Any, a: int, b: int) -> None:
                for h in c.get_children():
                    if h.kind in (K.VAR_DECL, K.PARM_DECL, K.FIELD_DECL):
                        n, tipo = _cuantos_indices(h.type.get_canonical().spelling)
                        if h.type.get_canonical().spelling.startswith("const "):
                            self.quietas.add(h.spelling)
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
            m = re.fullmatch(r"(\d{1,3})([uUlL]*)", self.texto(hs[1])) if op in ("+", "-", "*", "/", "%") else None
            if not m:
                return self.expresion(hs[1])
            v = int(m[1])
            if op in ("+", "-") and v == 1:                               # m + 1, y era m
                self.pon(0, c, self.texto(hs[0]))
                return self.pon(1, hs[1], f"2{m[2]}")
            return self.pon(1 if op in ("+", "-") else 2, hs[1], *(f"{x}{m[2]}" for x in (v + 1, v - 1) if x > 1 or x and op in ("+", "-")))      # por 1, o entre 1, no lo escribe nadie
        if k == K.COMPOUND_ASSIGNMENT_OPERATOR and len(hs) == 2:
            op, x, y = self.signo(*hs), *map(self.texto, hs)
            if op in ("+=", "-="):
                self.pon(1, c, f"{x} {'-=' if op == '+=' else '+='} {y}", f"{x} = {y}")
                if y != "1" and self.es_entero(hs[0]):                    # se pedía cuántos, y no cuánto suman
                    self.pon(2, c, f"{x} {op} 1")
                m = re.fullmatch(r"(\w+)\[(\w+)\]", y) if op == "+=" else None
                de = re.search(rf"\b{m[2]}\s*=\s*([A-Za-z_]\w*)\s*;[^;]*;[^;]*$", self.raw[:c.extent.start.offset].decode(errors="replace").rsplit("for", 1)[-1].split(")")[0]) if m else None
                if m and de:                                              # una ventana de k: entra a[i], y sale a[i - k]
                    self.pon(1, c, f"{x} += {y} - {m[1]}[{m[2]} - {de[1]}]")
            self.expresion(hs[0])
            return self.expresion(hs[1])
        if k == K.UNARY_OPERATOR and len(hs) == 1:
            t = self.texto(c)
            if t.startswith("!="):                                        # en C++20, it != v.end() es !(it == v.end())
                self.pon(1, hs[0], self.texto(hs[0]).replace("!=", "==", 1))
            elif t.startswith("!"):
                self.un_si(1, c, self.texto(hs[0]))
            elif t.startswith(("++", "--")) or t.endswith(("++", "--")):
                self.pon(1, c, t.replace("++", "--") if "++" in t else t.replace("--", "++"))
                return self.expresion(hs[0])
            return self.expresion(hs[0])
        if k == K.INTEGER_LITERAL:
            m = re.fullmatch(r"(\d{1,3})([uUlL]*)", self.texto(c))
            if m and not re.search(rb"\b(?:array|bitset|get)\s*<[^;(){}]*$", self.raw[max(0, c.extent.start.offset - 80):c.extent.start.offset]):
                v = int(m[1])
                self.pon(0 if v < 2 else 1, c, f"{v + 1}{m[2]}")
                self.pon(0 if v == 1 else 1, c, f"{v - 1}{m[2]}")
                if v == 1 and re.search(rb"[{,]\s*(-?)\s*$", self.raw[max(0, c.extent.start.offset - 20):c.extent.start.offset]):      # dx[] = {0, 0, 1, 1}
                    a = c.extent.start.offset
                    menos = re.search(rb"-\s*$", self.raw[max(0, a - 20):a])
                    if not menos:
                        self.pon(1, c, "-1")
            return
        if k == K.CHARACTER_LITERAL and self.texto(c) in self.letras:
            return self.pon(1, c, *(x for x in self.letras if x != self.texto(c)))
        if k == K.CXX_BOOL_LITERAL_EXPR:
            return self.pon(1, c, "false" if self.texto(c) == "true" else "true")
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
            self.pon(1, c, f"{self.texto(hs[0])} ? {self.texto(hs[2])} : {self.texto(hs[1])}")
        if k == K.UNEXPOSED_EXPR and len(hs) == 1 and c.type.get_canonical().kind in (TK.FLOAT, TK.DOUBLE, TK.LONGDOUBLE) and self.es_entero(hs[0]):      # la mitad de 5 no es 2
            d = self.pela(hs[0])
            lados = self.hijos(d)
            if d.kind == K.BINARY_OPERATOR and len(lados) == 2 and self.signo(*lados) == "/":
                self.pon(1, c, f"1.0 * {self.mas(lados[0])} / {self.mas(lados[1])}")
        if k == K.CXX_NEW_EXPR or k == K.INIT_LIST_EXPR and any(self.pela(h).kind == K.LAMBDA_EXPR for h in hs):
            return
        for h in hs:
            if h.kind.is_expression():
                self.expresion(h)

    def cuenta(self, c: Any, op: str, izq: Any, der: Any) -> None:
        x, y = self.texto(izq), self.texto(der)
        if op in _COMPARA:
            m = re.fullmatch(r"(\w+)\[[^\[\]]+\]", x) if op == "==" and y in ("0", "1") else None
            todo = self.raw.decode(errors="replace") if m else ""
            if m and re.search(rf"(?<!\w){m[1]}\[[^\[\];]*\]\s*(?:\+\+|\+=)|\+\+\s*{m[1]}\[", todo) and not re.search(rf"(?<!\w){m[1]}\[[^\[\];]*\]\s*(?:--|-=)|--\s*{m[1]}\[", todo):
                self.pon(1, c, f"--{x} == {y}")                           # se cuenta cuántos le faltan, y no se le resta ninguno
            self.pon(0 if op not in ("==", "!=") else 1, c, f"{x} {_COMPARA[op][0]} {y}")
            self.pon(1, c, *(f"{x} {o} {y}" for o in _COMPARA[op][1:] if op != "==" or self.es_entero(izq)))
            if op not in ("==", "!=") and self.es_entero(izq):
                self.uno_mas_o_menos(1, der)
        elif op in _CUENTAS and c.type.get_canonical().kind in NUMEROS:
            fase, otros = _CUENTAS[op]
            self.pon(fase, c, *(f"{x} {o} {y}" for o in otros if o != "%" or self.es_entero(izq) and self.es_entero(der)))
            self.otro_orden(c, op, izq, der)
            if op == "-" and self.pela(der).kind != K.INTEGER_LITERAL:
                self.pon(1, c, f"{self.mas(der)} - {self.mas(izq)}", *([f"abs({x} {op} {y})"] if c.type.get_canonical().kind in (TK.INT, TK.LONG, TK.LONGLONG, TK.DOUBLE) else []))
            if op == "-" and self.pela(der).kind != K.INTEGER_LITERAL and self.es_entero(c):      # de l a r hay r - l + 1
                self.pon(0, c, f"{x} - {y} + 1")
                self.pon(1, c, f"{x} - {y} - 1")
            if op == "/" and self.es_entero(c):
                self.pon(1, c, f"({x} + {self.mas(der)} - 1) / {y}")
            if op == "%" and c.type.get_canonical().kind in (TK.INT, TK.LONG, TK.LONGLONG):      # en C++, -1 % 5 es -1
                self.pon(1, c, f"({x} % {y} + {self.mas(der)}) % {y}")
        elif op in ("&&", "||"):
            self.primero_mira(c, op)
            self.pon(0, c, f"{x} {'||' if op == '&&' else '&&'} {y}")
            self.un_si(1, c, x)
            self.un_si(1, c, y)
        elif op == "=" and self.pela(izq).kind != K.DECL_REF_EXPR or op == "=" and x not in y:
            m = re.fullmatch(r"(\w+)\[(\w+)\]", x)
            for f in [f.spelling for f in self.inst.propios() if m and f.kind == K.FUNCTION_DECL and f.spelling != self.esta.spelling and f.result_type.kind in _ENTEROS and re.fullmatch(r"\w+", y) and not y.isdigit()
                      and len(list(f.get_arguments())) == 1 and self.es_entero(next(iter(f.get_arguments()))) and re.search(rf"\b{m[1]}\s*\[", self.texto(f))]:
                self.pon(1, c, f"{m[1]}[{f}({m[2]})] = {f}({y})")         # type: ignore[index]
            if izq.type.get_canonical().kind in _ENTEROS:
                self.uno_mas_o_menos(1, der)
            literal = self.pela(der).kind in (K.INTEGER_LITERAL, K.CXX_BOOL_LITERAL_EXPR, K.CHARACTER_LITERAL)
            if izq.type.get_canonical().kind == TK.BOOL and not literal and not re.search(r"(?<![=!<>])=(?!=)", y):      # ok = a[i] < a[i + 1]; en cada vuelta, y se queda con la última
                z = f"({y})" if re.search(r"\|\||\?", y) else y
                self.pon(0, c, f"{x} = {x} && {z}", f"{x} = {x} || {y}")
            elif izq.type.get_canonical().kind in NUMEROS and not literal:
                self.pon(1, c, f"{x} += {y}")
                self.pon_otro(1, c, {f"{x} = {f}({x}, {y})": f"{x} = {f}<decltype({x} + 0)>({x}, {y})" for f in ("max", "min")})
            elif izq.type.get_canonical().kind in _ENTEROS and y == "1":  # hay = 1, y eran cuántos
                self.pon(1, c, f"{x} += 1")
            if self.mod and self.mod not in y and self.pela(der).kind in (K.BINARY_OPERATOR, K.CALL_EXPR) and izq.type.get_canonical().kind in _ENTEROS:
                self.pon(1, der, f"({y}) % {self.mod}")

    def primero_mira(self, c: Any, op: str) -> None:
        """g[x][y] == '#' || x < 0 || …: mira la casilla antes de saber si existe."""
        lados, van = [], [c]
        while van:
            h = van.pop()
            hs = self.hijos(h)
            if h.kind == K.BINARY_OPERATOR and len(hs) == 2 and self.signo(*hs) == op:
                van += hs[::-1]
            else:
                lados.append(h)
        ts = [self.texto(h) for h in lados]
        usa = set(re.findall(r"\w+", " ".join(re.findall(r"\[([^\[\]]*)\]", ts[0]))))
        if usa and any("[" not in t and re.search(r"[<>]", t) and usa & set(re.findall(r"\w+", t)) for t in ts[1:]):
            a, b = self.de(c)
            if not self.en_macro(a) and not self.en_macro(b - 1):
                nuevo = f" {op} ".join([*ts[1:], ts[0]])
                self.van.append((Retoque(0, c.extent.start.line, a, b, nuevo), [_Pieza(a, b, f"bool({nuevo})")]))

    def otro_orden(self, c: Any, op: str, izq: Any, der: Any) -> None:
        """l + r / 2 y (l + r) / 2."""
        for x, dentro, z, primero in ((izq, der, None, True), (None, izq, der, False)):
            p = self.pela(dentro)
            hs = self.hijos(p)
            if p.kind != K.BINARY_OPERATOR or len(hs) != 2:
                continue
            o, sin = self.signo(*hs), dentro.kind != K.PAREN_EXPR and self.texto(dentro) == self.texto(p)
            a, b = map(self.texto, hs)
            if primero and op in "+-" and o in ("*", "/", "%") and sin and (o != "%" or self.es_entero(c)):
                self.pon(0 if o == "/" else 1, c, f"({self.texto(x)} {op} {a}) {o} {b}")
            elif not primero and op in "+-" and o in ("*", "/", "%") and sin and (o != "%" or self.es_entero(c)):
                self.pon(1, c, f"{a} {o} ({b} {op} {self.texto(z)})")
            elif not primero and op in ("*", "/", "%") and o in ("+", "-"):
                self.pon(1, c, f"{a} {o} {b} {op} {self.texto(z)}")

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
                self.pon(0 if f.endswith("_bound") else 1, c, t[:i] + _PARECIDAS[f] + t[i + len(f):])
        if f in ("sort", "stable_sort") and len(args) in (2, 3):
            a, b = c.extent.start.offset, self.inst.fin(c)
            if self.raw[b - 1:b] == b";":
                otra = f"{t[:-1]}, greater<>());" if len(args) == 2 else re.sub(r",\s*(?:std::)?greater<\w*(?: \w+)?>\(\)\s*\)$", ");", t)
                if otra != t:
                    self.orden(0, c.extent.start.line, a, b, otra, f"if ({_ESTE}) {{ {otra} }} else ")
        if f == "operator<<" and len(args) == 2 and self.pela(args[1]).kind in (K.DECL_REF_EXPR, K.BINARY_OPERATOR, K.ARRAY_SUBSCRIPT_EXPR, K.CALL_EXPR, K.MEMBER_REF_EXPR):      # contando desde 0, y se pedía desde 1
            self.uno_mas_o_menos(1, args[1])
        if f in ("min", "max") or self.de_aqui(c.referenced):
            recibe = [p.type for p in c.referenced.walk_preorder() if p.kind == K.PARM_DECL] if f not in ("min", "max") else []
            for i, x in enumerate(args[1:] if f == "operator()" else args):
                de_verdad = i < len(recibe) and recibe[i].kind == TK.LVALUEREFERENCE and not recibe[i].get_pointee().is_const_qualified()      # f(int& x): x + 1 no es ninguna variable
                if not de_verdad and (recibe or x.kind != K.DECL_REF_EXPR):
                    self.uno_mas_o_menos(1, x)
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
    return (n + 1, "char") if re.match(r"(?:std::)?(?:__\w+::)?basic_string<|(?:std::)?string$", s) else (n, s)      # en un Mac se llama std::string


def _con_todo(p: _Programa, quita: Set[int]) -> Tuple[str, List[Tuple[int, int, int]]]:
    """El programa con todos los cambios dentro, cada uno con su número, y vz_es() para saber cuál toca. Y en qué bytes ha quedado cada uno: (desde, hasta, cuál)."""
    expresiones: Dict[Tuple[int, int], List[Tuple[int, str]]] = {}
    ordenes: List[Tuple[int, _Pieza]] = []
    for k, (_, piezas) in enumerate(p.van):
        for q in piezas if k not in quita else ():
            if q.nuevo is None:
                ordenes.append((k, q))
            else:
                expresiones.setdefault((q.ini, q.fin), []).append((k, q.nuevo))
    mete: List[Tuple[int, int, Tuple[int, int, int], List[Tuple[int, str]]]] = []      # (dónde, ¿abre o cierra?, orden, [(de cuál es, texto), …]). Se abre primero lo que acaba más lejos, y se cierra primero lo que empezó más cerca
    for (a, b), alts in expresiones.items():
        mete.append((a, 1, (2, -b, 0), [(-1, "("), *((k, f"vz_es({k}) ? ({x}) : ") for k, x in alts), (-1, "(")]))
        mete.append((b, 0, (-a, 0, 0), [(-1, "))")]))
    juntas: Dict[Tuple[int, int], List[Tuple[int, str]]] = {}             # las que van detrás de una orden sin llaves: todas dentro de las mismas, que si no, son demasiadas unas dentro de otras
    for i, (k, q) in enumerate(ordenes):                                  # por fuera de las expresiones que empiecen en el mismo sitio
        if q.antes == "{ " and q.luego.endswith(" }"):
            juntas.setdefault((q.ini, q.fin), []).append((k, q.luego[:-2].replace("\0", str(k))))
            continue
        mete.append((q.ini, 1, (1, -q.fin, i) if q.ini != q.fin else (0, -i, 0), [(k, q.antes.replace("\0", str(k)))]))
        if q.luego:
            mete.append((q.fin, 0, (-q.ini, 1, -i), [(k, q.luego.replace("\0", str(k)))]))
    for i, ((a, b), van_juntas) in enumerate(juntas.items(), len(ordenes)):
        mete.append((a, 1, (1, -b, i), [(-1, "{ ")]))
        mete.append((b, 0, (-a, 1, -i), [*van_juntas, (-1, " }")]))
    delante = _DELANTE + _MEMORIA * (b"operator new" not in p.raw) + _EMPIEZA
    res, van, en, va = [delante.encode()], len(delante), [], 0
    for donde, _, _, textos in sorted(mete, key=lambda q: q[:3]):
        for k, x in [(-1, p.raw[va:donde]), *((k, x.encode()) for k, x in textos)]:
            res.append(x)
            en += [(van, van + len(x), k)] if k >= 0 else []
            van += len(x)
        va = donde
    return b"".join([*res, p.raw[va:]]).decode(errors="replace"), en


def _malos(donde: Iterable[int], en: List[Tuple[int, int, int]]) -> Set[int]:
    """De quién es cada queja: del que esté escrito ahí o, si no hay ninguno, de nadie."""
    return {k for i in donde for a, b, k in en if a <= i < b}


def prepara_en_su_estandar(codigo: str, entrada: str = "") -> Tuple[List[Retoque], Corre, List[cabos.Cosa]]:
    from traza import NoCompila
    try:
        return motor().en_su_estandar(lambda: prepara(codigo, entrada))
    except ErrorDeCompilacion as e:
        raise NoCompila(*explica(e, codigo), e.mensaje) from None


def prepara(codigo: str, entrada: str = "") -> Tuple[List[Retoque], Corre, List[cabos.Cosa]]:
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
        p = _Programa(inst, entrada)
        sueltos = _lo_que_falta(p)
        p.van = _sin_repetir(p.van)
        quita: Set[int] = set()
        for intento in range(8):
            todo, en = _con_todo(p, quita)
            try:
                hecho = m.compilar(delante + todo + juez)
                break
            except ErrorDeCompilacion as e:
                if intento == 7:
                    raise
                malos = _malos(inst.fallos("//" + todo[2:]), en) if intento < 5 else set()      # sin el #include de delante. Si no se sabe cuál es, los de esa línea; y si tampoco, los menos probables, y todos
                malos = malos or {k for k, (r, _) in enumerate(p.van) if r.linea == e.linea or analizado.encode()[:r.ini].count(b"\n") + 1 == e.linea} - quita
                quita |= malos if malos and intento < 6 else {k for k, (r, _) in enumerate(p.van) if r.fase} if intento < 6 else set(range(len(p.van)))
        exe = shutil.copy(hecho, sistema.para_programa(m.dir, "retoques"))
    letra = _letras(analizado)
    todos = [(k, r._replace(ini=letra(r.ini), fin=letra(r.fin))) for k, (r, _) in enumerate(p.van) if k not in quita]
    todos.sort(key=lambda x: x[1].fase)
    tope, tarda, cuelga, pide = [3000000], [.2], [], [1 << 30]            # cuántas veces se le deja llamar a vz_es() (eso son unos milisegundos), cuánto se le espera y cuánta memoria: mucho más que al programa sin cambiar

    def hace(k: Optional[int], entrada: str, del_todo: bool = False) -> Dict[str, Any]:
        poco = max([200000, *tope[1:]]) if 0 in tope and not del_todo else max(tope)      # si se llama a sí mismo sin parar, llegar al final de la pila tarda: casi todos los cambios lo dejan igual
        env = {"VIZ_CUENTA": "1", "VIZ_TOPE": "20000000" if cuelga else "200000000"} if k is None else {"VIZ_RETOQUE": str(todos[k][0]), "VIZ_TOPE": str(poco), "VIZ_CABE": str(max(pide))}
        t0 = time.monotonic()
        with m.cerrojo:
            pasos, salida, stderr, rc = m.ejecutar(exe, entrada, 0, (.1 + len(entrada) * 2e-6 if cuelga else 2.0) if k is None else 2.0 if del_todo else max(tarda), None, env, espera=1.5)
        no_acaba = rc in (9, -9) or any(x.get("error") == "timeout" for x in pasos)
        a_medias = poco < max(tope) if rc == 9 else no_acaba and not del_todo      # si lo ha parado la hora, y no la cuenta, puede que fuera el ordenador: se vuelve, si no sirve ninguno
        if k is None:
            van, pedida = (re.findall(r"VIZ_VAN (\d+) (\d+)", stderr) or [("", "0")])[-1]      # si se rompe, no lo dice
            pide.append(4 * int(pedida))
            tope.append(20 * int(van or 0))
            tarda.append(min(20 * (time.monotonic() - t0), 1.0) if van else .3)
            cuelga.extend([k] * no_acaba)                                 # con los demás casos ya no hace falta esperar tanto para saberlo
        return {"salida": salida, "error": {"tipo": "timeout" if no_acaba else "roto", "corto": a_medias} if rc or any("error" in x for x in pasos) else None}
    return [r for _, r in todos], hace, sueltos


def _lo_que_falta(p: _Programa) -> List[cabos.Cosa]:
    """Pone delante las líneas que podrían faltar (ver cabos.py), y devuelve los cabos sueltos. Si algo de eso falla, se sigue sin ello."""
    van = p.van
    sueltos = sin_fallar(cabos_cpp.pon, p, _ESTE)
    if sueltos is None:
        p.van = van
    return sueltos or []


def _sin_repetir(van: List[Tuple[Retoque, List[_Pieza]]]) -> List[Tuple[Retoque, List[_Pieza]]]:
    vistos: Set[Tuple[int, int, str]] = set()
    van = sorted(van, key=lambda x: x[0].fase)
    return [x for x in van if (x[0][2:] not in vistos and not vistos.add(x[0][2:]))]      # type: ignore[func-returns-value]


def _letras(texto: str) -> Callable[[int], int]:
    """De un byte del programa a su letra."""
    if texto.isascii():
        return lambda i: i
    crudo = texto.encode()
    return lambda i: len(crudo[:i].decode(errors="ignore"))
