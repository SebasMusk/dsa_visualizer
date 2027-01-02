"""retoques/cabos_cpp.py — los cabos sueltos de un programa de C++ (ver cabos.py): qué se hace con cada variable y dónde se podría poner la línea que falta."""
from __future__ import annotations

import re
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

from clang.cindex import CursorKind as K
from clang.cindex import TypeKind as TK

from cpp.instrumentar import BUCLES, FUNCIONES, NUMEROS, STRUCTS

from . import cabos
from .cabos import DE_VARIAS, Camino, Cosa, Orden, Sitio

_LETRAS = {TK.CHAR_S, TK.CHAR_U, TK.SCHAR, TK.UCHAR}
# Qué le hace a una variable cada método, y cada función a lo que se le pasa
_METODOS = {**dict.fromkeys(("push_back", "emplace_back", "push_front", "emplace_front", "push", "emplace", "insert", "append", "set", "flip", "fill", "swap", "merge"), "pone"),
            **dict.fromkeys(("pop", "pop_back", "pop_front", "erase", "clear", "reset"), "quita"), **dict.fromkeys(("reserve", "resize", "assign"), "mueve")}      # resize y assign es como si naciera ahí
_CAMBIAN = {**dict.fromkeys(("sort", "stable_sort", "reverse", "rotate", "shuffle", "random_shuffle", "nth_element", "next_permutation", "prev_permutation", "partial_sort", "make_heap", "push_heap", "pop_heap", "unique", "partition",
                             "stable_partition", "inplace_merge", "remove", "remove_if"), "mueve"),
            **dict.fromkeys(("swap", "exchange", "for_each", "transform", "copy", "merge", "partial_sum", "adjacent_difference", "generate", "back_inserter", "inserter", "ref", "move", "getline", "ws"), "pone")}
_RELLENAN = {"memset", "fill", "fill_n", "iota", "scanf", "tie"}
_CON_UNO = r"\s*=?\s*\{\s*\w+\s*\}\s*"                                 # vector<int> pasos = {n}; y se le van poniendo más
_VUELVE = {TK.VOID: "return;", TK.BOOL: "return false;"}
_FUERA = {K.BREAK_STMT, K.CONTINUE_STMT, K.RETURN_STMT, K.GOTO_STMT}


class _Uso(cabos.Uso):
    """`c`: dónde se declara. `llenada`: cómo se le da su tamaño, si no es ahí."""

    def __init__(self, c: Any, nace: bool = False, hondo: int = 0) -> None:
        super().__init__(nace, hondo)
        self.c, self.llenada = c, ""                                      # type: Any, str


class _Hueco(NamedTuple):
    """Un sitio en el que cabe otra línea: cuál, y en qué byte. `solo`: si es una orden sin llaves, dónde acaba, porque habrá que ponérselas. En los de en «medio» de un bloque
    solo se prueba lo que más promete: son muchos."""
    sitio: Sitio
    linea: int
    en: int
    donde: str
    solo: int = 0
    medio: bool = False


def _trozos(t: str) -> List[str]:
    """Lo que hay entre los < > de fuera, separado por comas."""
    res, hondo, va = [], 0, ""
    for x in t:
        hondo += (x == "<") - (x == ">")
        if x == "," and not hondo:
            res.append(va.strip())
            va = ""
        else:
            va += x
    return [*res, va.strip()]


def que_es(tipo: str, escrito: str) -> str:
    """Qué es una variable de ese tipo. `escrito`: cómo se declara, para saber si unas listas dentro de otra empiezan vacías."""
    t = re.sub(r"\bstd::|\b__\w+::|\bconst\b|\bvolatile\b|&", "", tipo).strip()
    numero = re.compile(r"(?:unsigned |signed )?(?:int|long|long long|short|__int128|double|float|long double)$|unsigned$")
    if numero.match(t):
        return cabos.NUMERO
    if t in ("bool", "char") or re.match(r"(?:basic_)?string\b", t):
        return {"b": cabos.SI, "c": cabos.LETRA}.get(t[0], cabos.TEXTO) if t in ("bool", "char") else cabos.TEXTO
    m = re.fullmatch(r"(.*?) ?\[(\d*)\]((?:\[\d+\])*)", t)
    fuera, args = ("array", [m[1] + m[3]]) if m else ("", [])
    if not m:
        m = re.fullmatch(r"(\w+)<(.*)>", t)
        fuera, args = (m[1], _trozos(m[2])) if m else ("", [])
    if not fuera or not args:
        return cabos.OTRA
    dentro = que_es(args[0], escrito)
    es_par = re.match(r"(?:pair|tuple)<|array<\w[\w ]*, 2>", args[0]) is not None and all(numero.match(x) for x in _trozos(re.sub(r"^\w+<(.*)>$", r"\1", args[0]))[:2])
    vacia = fuera in ("vector", "deque") and (not re.search(r"[({]\s*[^\s)}]", escrito) or re.fullmatch(_CON_UNO, escrito) is not None)
    if fuera in ("queue", "stack", "priority_queue", "deque"):
        return cabos.COLA if dentro in (cabos.NUMERO, cabos.LETRA) else cabos.COLA_PARES if es_par else cabos.OTRA
    if fuera in ("set", "multiset", "unordered_set", "unordered_multiset"):
        return cabos.CONJUNTO if dentro in (cabos.NUMERO, cabos.LETRA, cabos.TEXTO) else cabos.OTRA
    if fuera in ("map", "unordered_map"):
        return cabos.MAPA if len(args) > 1 and que_es(args[1], "") == cabos.NUMERO else cabos.OTRA
    if fuera == "bitset":
        return cabos.SIES
    if fuera not in ("vector", "array"):
        return cabos.OTRA
    if dentro == cabos.NUMERO:
        return cabos.VACIA if vacia else cabos.LISTA
    if dentro == cabos.SI:
        return cabos.OTRA if vacia else cabos.SIES
    if es_par:
        return cabos.PARES if vacia else cabos.OTRA
    if dentro == cabos.TEXTO or re.match(r"vector<char>$|array<char|char ?\[", args[0]):
        return cabos.LABERINTO
    de_listas = re.match(r"vector<", args[0]) is not None and not re.search(r",\s*(?:std::)?vector\s*<[^()]*>\s*[({]|,\s*v\w*\s*\(", escrito)      # vector<vector<int>> d(n, vector<int>(m)) es una tabla
    if dentro in (cabos.LISTA, cabos.VACIA):
        return cabos.CUBOS if de_listas else cabos.TABLA
    if dentro in (cabos.SIES, cabos.OTRA) and re.match(r"(?:vector|array|bitset)<bool|bitset<|bool ?\[", args[0]):
        return cabos.TABLA_SIES
    return cabos.CUBOS_PARES if dentro in (cabos.PARES, cabos.OTRA) and re.match(r"vector<(?:pair|tuple|array)<", args[0]) and de_listas and que_es(args[0], "") == cabos.PARES else cabos.OTRA


class _Mira:
    """Qué se hace con cada variable, y en qué sitios cabe otra línea."""

    def __init__(self, p: Any) -> None:
        self.p, self.usos = p, {}                                         # type: Any, Dict[int, _Uso]
        self.refs: Dict[int, List[int]] = {}                              # auto& fila = g[i]: lo que se le dé a fila se lo queda g
        self.crudos: List[Tuple[Any, List[Any], List[str], List[str], bool, List[Any], Camino, List[str], int, Tuple[List[str], Camino]]] = []
        self.colas: List[Tuple[Any, List[Any], List[str], List[str], Camino, List[Tuple[str, ...]], List[Tuple[str, ...]]]] = []      # while (!q.empty())
        self.hay: List[Any] = []
        self.quien, self.vuelve, self.camino, self.arriba = "", "", (), []      # type: str, str, Camino, List[List[str]]
        self.casillas: List[Tuple[str, ...]] = []                         # dist[1] = 0, visto[x][y] = true: en cuáles se ha escrito
        self.metidas: List[Tuple[str, ...]] = []                          # q.push(1), q.push({x, y}): y qué se ha metido
        self.miradas: List[Tuple[Tuple[str, ...], List[Any], int, int, str, str]] = []      # dónde se podría mirar si toca esa casilla: (cuál, lo que se conoce, línea, byte, dónde es eso, qué se hace si no toca)
        self.iguales: List[Tuple[Tuple[str, str], int, int, str, List[Tuple[int, int]]]] = []      # int a = raiz(x), b = raiz(y); y detrás, a lo mejor, if (a == b) return; y luego, padre[a] = b
        self.sueltas: List[Tuple[Any, List[Any]]] = []                    # cada orden, y lo que se conoce en ella
        self.caminos: List[Tuple[Any, List[Any], Any]] = []               # cada while o for, y su cuerpo
        self.llaman: Set[int] = set()                                     # las funciones a las que llama alguien que no es ella
        self.para: Tuple[List[str], Camino] = ([], ())                    # lo que mira el while en el que se está, y cuál es
        self.de_si: Dict[int, List[str]] = {}                             # de lo que hay dentro de un if, qué mira el if
        self.casilla = 0                                                  # ¿es una casilla lo que se mira, y no la lista entera?
        self.escrito = ""                                                 # lo que se le está dando a una variable, si es un número escrito
        self.sigue: Dict[str, List[str]] = {}                             # de cada struct, los campos que llevan a otro igual
        self.campos: Dict[str, List[str]] = {}                            # y los que son números
        for c in p.inst.propios():
            if c.kind in STRUCTS:
                self.campos[c.spelling] = [h.spelling for h in c.get_children() if h.kind == K.FIELD_DECL and h.type.get_canonical().kind in NUMEROS and h.type.kind not in _LETRAS][:3]
                self.sigue[c.spelling] = [f"->{h.spelling}" for h in c.get_children() if h.kind == K.FIELD_DECL and h.type.kind == TK.POINTER and h.type.get_pointee().get_canonical().spelling == c.type.get_canonical().spelling][:2]
        fuera: List[Any] = []
        for c in p.inst.propios():
            if c.kind == K.VAR_DECL:
                self.declara(c)
                fuera.append(c)
            elif c.kind in FUNCIONES:
                self.funcion(c, fuera)
            elif c.kind in STRUCTS:
                for h in c.get_children():
                    if h.kind in FUNCIONES:
                        self.funcion(h, fuera)
        for _ in range(4):                                                # una referencia a otra referencia
            for ref, de in self.refs.items():
                if ref in self.usos and self.usos[ref].hace:
                    self.usos[ref].lee = True
                    for x in de:
                        self.usos[x].hace |= self.usos[ref].hace
                        self.usos[x].cambia |= self.usos[ref].cambia
                        self.usos[x].cuenta = self.usos[x].crece = True

    @property
    def hondo(self) -> int:
        return max(len(self.camino) - 1, 0)

    # ── Qué se hace con cada variable ─────────────────────────────────────────
    def declara(self, v: Any, nace: bool = False) -> None:
        if not v.spelling or not self.p.de_aqui(v):
            return
        self.usos.setdefault(v.location.offset, _Uso(v, nace, self.hondo))
        for h in self.p.hijos(v):
            if h.kind.is_expression():
                antes, self.quien = self.quien, v.spelling if self.p.pela(h).kind == K.LAMBDA_EXPR or "[" in self.p.texto(h)[:1] else self.quien
                self.anda(h)
                self.quien = antes
                self.es_otra(v, h)

    @staticmethod
    def lo_cambia(t: Any) -> bool:
        """¿Lo que se haga con una variable de este tipo se le hace a otra?"""
        return t.kind in (TK.LVALUEREFERENCE, TK.POINTER, TK.RVALUEREFERENCE) and not t.get_pointee().is_const_qualified() or t.kind in (TK.INCOMPLETEARRAY, TK.CONSTANTARRAY)

    def es_otra(self, v: Any, de: Any) -> None:
        """v es, o puede ser, un trozo de lo que hay en esa expresión."""
        if self.lo_cambia(v.type) or v.kind == K.UNEXPOSED_DECL:
            self.refs.setdefault(v.location.offset, []).extend(self.raices(de))

    def raices(self, c: Any) -> List[int]:
        c = self.p.pela(c)
        hs = self.p.hijos(c)
        if c.kind == K.DECL_REF_EXPR:
            return [c.referenced.location.offset] if c.referenced is not None and self.p.de_aqui(c.referenced) and c.referenced.location.offset in self.usos else []
        if c.kind == K.CONDITIONAL_OPERATOR:
            return [x for h in hs[1:] for x in self.raices(h)]
        if c.kind == K.CALL_EXPR and list(c.get_arguments()) and c.spelling.startswith("operator"):
            return self.raices(next(iter(c.get_arguments())))
        return self.raices(hs[0]) if hs and hs[0].kind.is_expression() else []

    def apunta(self, d: Any, lee: bool, hace: str, cin: bool = False, en: int = 0) -> None:
        if d is not None and self.p.de_aqui(d) and d.location.offset in self.usos:
            u = self.usos[d.location.offset]
            u.lee, u.cin = u.lee or lee, u.cin or cin
            u.hace |= {"cin" if cin else hace} if hace else set()
            if hace in ("pone", "sube", "baja"):
                u.cambia.add(self.camino)
                u.cuenta = u.cuenta or not self.escrito
                u.valen.add(self.escrito)
                u.crece, u.ultima = u.crece or not self.casilla, max(u.ultima, en)
            if lee or hace == "quita":
                u.mira.add(self.camino)
            if hace == "quita":
                u.saca.add(self.camino)

    def anda(self, c: Any, lee: bool = True, hace: str = "", suelta: bool = False, cin: bool = False) -> None:
        """Lo que pasa con las variables de una expresión: si se `lee` lo que valen y qué se les `hace` (ver _Uso). `suelta`: nadie usa lo que sale de ella."""
        c = self.p.pela(c)
        k, hs = c.kind, self.p.hijos(c)
        if k == K.DECL_REF_EXPR or k == K.UNEXPOSED_EXPR and not hs:
            if c.referenced is None and c.spelling:                       # dentro de una plantilla, a veces solo se sabe el nombre
                for u in self.usos.values():
                    if u.c.spelling == c.spelling:
                        u.lee = True
                        u.hace.add("pone")
                        u.cambia.add(())
                        u.cuenta = True
            self.llama_a(c.referenced)
            return self.apunta(c.referenced, lee, hace, cin, c.location.offset)
        if k == K.MEMBER_REF_EXPR and hs and self.p.pela(hs[0]).type.get_canonical().kind == TK.POINTER:      # p->x = 3: a p no se le hace nada, sino a lo que señala
            for x in self.raices(hs[0]) if hace else []:
                for y in self.refs.get(x, []):
                    self.usos[y].hace.add(hace)
                    self.usos[y].cambia.add(())
                    self.usos[y].cuenta = True
            return self.anda(hs[0])
        if k == K.MEMBER_REF_EXPR:
            return self.anda(hs[0], lee, hace, cin=cin) if hs else None
        if k == K.ARRAY_SUBSCRIPT_EXPR and len(hs) == 2:
            self.casilla += 1
            self.anda(hs[0], lee, hace, cin=cin)
            self.casilla -= 1
            return self.anda(hs[1])
        if k in (K.BINARY_OPERATOR, K.COMPOUND_ASSIGNMENT_OPERATOR) and len(hs) == 2:
            op, macro = self.p.signo(*hs), self.p.en_macro(hs[0].extent.end.offset)
            if k == K.COMPOUND_ASSIGNMENT_OPERATOR or op == "=" or macro:
                sola = self.p.pela(hs[0]).kind == K.DECL_REF_EXPR or self.p.texto(hs[1]) == "1"      # a[i] -= x puede ser dejarla en lo que sea
                self.escrito = self.p.texto(hs[1]) if op == "=" and re.fullmatch(r"-?\d+|true|false", self.p.texto(hs[1])) else ""
                self.anda(hs[0], not suelta and op != "=" or macro, "pone" if macro else {"+=": "sube", "-=": "baja" if sola else "pone"}.get(op, "pone"))
                self.escrito = ""
                return self.anda(hs[1])
            if op == ",":
                self.anda(hs[0], suelta=True)
                return self.anda(hs[1], suelta=suelta)
        if k == K.UNARY_OPERATOR and len(hs) == 1:
            t = self.p.texto(c)
            if t.startswith(("++", "--")) or t.endswith(("++", "--")):
                return self.anda(hs[0], not suelta, "sube" if "++" in t else "baja")
            return self.anda(hs[0], True, "pone" if t.startswith("&") else "")
        if k == K.CALL_EXPR:
            return self.llamada(c, hs, lee, hace, suelta, cin)
        if k == K.LAMBDA_EXPR:
            return self.funcion(c, None)
        if k == K.CONDITIONAL_OPERATOR and len(hs) == 3:                  # vector<int>& f = x > 0 ? suben : bajan;
            self.anda(hs[0])
            self.anda(hs[1], lee, hace)
            return self.anda(hs[2], lee, hace)
        for h in hs:
            if h.kind.is_expression() or h.kind in _FUERA:
                self.anda(h)

    def llama_a(self, f: Any) -> None:
        if f is not None and f.kind in FUNCIONES and self.p.de_aqui(f) and f.location.offset not in self.camino[:1]:
            self.llaman |= {f.location.offset, f.canonical.location.offset}

    def llamada(self, c: Any, hs: List[Any], lee: bool, hace: str, suelta: bool, cin: bool) -> None:
        f, args = c.spelling, list(c.get_arguments())
        self.llama_a(c.referenced)
        if f in ("operator[]", "operator*", "operator->") and args:
            self.casilla += 1
            self.anda(args[0], lee, hace, cin=cin)
            self.casilla -= 1
            for x in args[1:]:
                self.anda(x)
            return
        if re.fullmatch(r"operator(?:[-+*/%&|^]|<<|>>)?=", f) and len(args) == 2:
            self.escrito = self.p.texto(args[1]) if f == "operator=" and re.fullmatch(r"-?\d+|true|false", self.p.texto(args[1])) else ""      # en un vector<bool>
            self.anda(args[0], not suelta and f != "operator=", {"operator+=": "sube", "operator-=": "baja"}.get(f, "pone"))
            self.escrito = ""
            return self.anda(args[1])
        if f == "operator>>" and len(args) == 2:
            self.anda(args[0], True, "pone")                              # un istringstream se va gastando
            return self.anda(args[1], False, "pone", cin=True)
        if f in ("operator++", "operator--") and args:
            return self.anda(args[0], not suelta, "sube" if "+" in f else "baja")
        metodo = next((self.p.pela(h) for h in hs[:1] if self.p.pela(h).kind == K.MEMBER_REF_EXPR), None)
        if metodo is not None:
            base, que = self.p.hijos(metodo), _METODOS.get(metodo.spelling, "pone" if self.p.de_aqui(c.referenced) else "")
            if base:
                self.anda(base[0], not (que and suelta), hace or que)
                de = self.p.pela(base[0])
                if metodo.spelling in ("resize", "assign") and de.kind == K.DECL_REF_EXPR and de.referenced is not None and de.referenced.location.offset in self.usos and args:
                    self.usos[de.referenced.location.offset].llenada = "(" + ", ".join(filter(None, map(self.p.texto, args))) + ")"
            for x in args:
                self.anda(x)
            return
        recibe = [q for q in c.referenced.walk_preorder() if q.kind == K.PARM_DECL and self.p.de_aqui(q)] if c.referenced is not None else []
        if f == "operator()" and args:                                    # una lambda
            self.anda(args[0], True, "" if recibe else "pone")
            args = args[1:]
        elif c.referenced is None and not args:                           # no se sabe qué es: puede que le dé otro valor a lo que se le pasa
            for h in hs:
                self.anda(h, True, "pone" if self.p.pela(h).kind == K.DECL_REF_EXPR else "")
            return
        for i, x in enumerate(args):
            if recibe or c.referenced is None or f == "operator()":
                sabe = i < len(recibe)
                self.anda(x, True, "" if sabe or self.p.pela(x).kind != K.DECL_REF_EXPR else "pone")
                if sabe:
                    self.es_otra(recibe[i], x)
            elif f in _RELLENAN:
                if f != "scanf" or i:
                    self.anda(x, f == "tie", "pone", cin=f == "scanf")
            else:
                self.anda(x, True, _CAMBIAN.get(f, ""))

    # ── Dónde cabe otra línea ─────────────────────────────────────────────────
    def funcion(self, f: Any, fuera: Optional[List[Any]]) -> None:
        """`fuera`: lo que se conoce desde fuera de ella. Una lambda, lo que haya donde está."""
        cuerpo = next((h for h in f.get_children() if h.kind == K.COMPOUND_STMT), None)
        suyos = [h for h in f.get_children() if h.kind == K.PARM_DECL]
        antes, self.quien, self.camino, self.arriba, self.casillas, self.metidas = (self.quien, self.vuelve, self.camino, self.arriba, self.casillas, self.metidas), f.spelling if fuera is not None else self.quien, (f.location.offset,), [], [], []
        for h in suyos:
            self.declara(h, True)
        if cuerpo is not None:
            nums, sale = [h.spelling for h in suyos if h.spelling and h.type.get_canonical().kind in NUMEROS], f.result_type.get_canonical().kind
            if nums and self.p.inst.es_llave(cuerpo) and f.kind != K.LAMBDA_EXPR:      # void dfs(int x, int y) { if (…) return;
                self.miradas += [(q, [*(fuera or []), *suyos], f.extent.start.line, cuerpo.extent.start.offset + 1, "entra", _VUELVE.get(sale, "return 0;")) for q in (tuple(nums[:2]), (nums[0],)) if sale in NUMEROS | {TK.VOID}]
            self.vuelve = _VUELVE.get(sale, "return 0;" if sale in NUMEROS else "")
            self.bloque(cuerpo, [*(self.hay if fuera is None else fuera), *suyos], [], False, f.extent.start.line if f.spelling != "main" else 0)
        self.quien, self.vuelve, self.camino, self.arriba, self.casillas, self.metidas = antes

    def bloque(self, b: Any, hay: Sequence[Any], mueven: List[str], bucle: bool, entra: int = 0) -> None:
        """Las órdenes de un bloque, o la que hay en su lugar. `entra`: es el de una función, y está en esa línea."""
        suyas: List[str] = []
        llaman: List[Any] = []
        cerca = [x for van in self.arriba[::-1] for x in van]
        if self.hondo:
            self.arriba.append(suyas)
        hay = list(hay)
        solo = b.kind != K.COMPOUND_STMT
        ordenes = [b] if solo else list(b.get_children())
        for s in ordenes:
            self.hay = hay
            self.orden(s, hay, mueven, suyas)
            if not solo and s.kind.is_expression() and not self.p.en_macro(s.extent.start.offset):
                self.sueltas.append((s, list(hay)))
            m = re.match(r"(\w+)\.pop\w*\(\)$", self.p.texto(s)) if self.hondo and not solo and s.kind.is_expression() else None
            for de in ordenes[max(ordenes.index(s) - 2, 0):ordenes.index(s)] if m and self.p.raw[self.p.inst.fin(s) - 1:self.p.inst.fin(s)] == b";" else []:      # auto [d, u] = pq.top(); pq.pop(); y a lo mejor, if (visto[u]) continue;
                nums = [h.spelling for v in de.get_children() for h in ([v] if v.kind == K.VAR_DECL else v.get_children()) if h.kind in (K.VAR_DECL, K.UNEXPOSED_DECL) and h.type.get_canonical().kind in NUMEROS][:3] \
                    if de.kind == K.DECL_STMT and re.search(rf"\b{m[1]}\.(?:top|front|back)\(", self.p.texto(de)) else []      # type: ignore[index]
                self.miradas += [(q, list(hay), s.extent.end.line, self.p.inst.fin(s), "detras", "continue;") for q in [*((x,) for x in nums), *([(nums[0], nums[1])] if len(nums) == 2 else [])]]
            if self.quien and s.kind.is_expression() and re.match(rf"{re.escape(self.quien)}\(", self.p.texto(s)):
                llaman.append(s)
        if self.hondo:
            self.arriba.pop()
            self.de_a_dos(ordenes if not solo else [], hay)
        if not solo:
            self.y_son_la_misma(ordenes)
        if solo or self.p.inst.es_llave(b):
            self.crudos.append((b, hay, list(mueven), suyas, bucle, llaman[:3], self.camino, cerca, entra, self.para))

    def de_a_dos(self, ordenes: List[Any], hay: List[Any]) -> None:
        """int nx = x + dx[d], ny = y + dy[d]; Y detrás, a lo mejor, algún if (…) continue;"""
        def nacen(s: Any) -> List[str]:
            return [v.spelling for v in s.get_children() if v.kind == K.VAR_DECL and v.type.get_canonical().kind in NUMEROS and self.p.hijos(v)] if s.kind == K.DECL_STMT else []
        for k, s in enumerate(ordenes):
            van, sig = nacen(s), k + 1
            if len(van) == 1 and sig < len(ordenes) and len(nacen(ordenes[sig])) == 1:
                van, sig = van + nacen(ordenes[sig]), sig + 1
            if len(van) != 2 or not re.search(rf"\[\s*{re.escape(van[0])}\s*\]\s*\[\s*{re.escape(van[1])}\s*\]", " ".join(map(self.p.texto, ordenes[sig:]))):
                continue
            mirados = sig
            while mirados < len(ordenes) and ordenes[mirados].kind == K.IF_STMT and re.search(r"\bcontinue;?\s*\}?$", self.p.texto(ordenes[mirados])):
                mirados += 1
            for j in dict.fromkeys((sig, mirados)):
                fin = self.p.inst.fin(ordenes[j - 1])
                if self.p.raw[fin - 1:fin] in (b";", b"}") and not self.p.en_macro(fin - 1):
                    self.miradas.append(((van[0], van[1]), hay, ordenes[j - 1].extent.end.line, fin, "detras", "continue;"))

    def y_son_la_misma(self, ordenes: List[Any]) -> None:
        """a = raiz(a); b = raiz(b); y si a == b ya estaban juntos."""
        dan = [re.findall(r"([A-Za-z_]\w*)\s*=\s*([A-Za-z_]\w*)\(", self.p.texto(s)) if s.kind == K.DECL_STMT or s.kind.is_expression() else [] for s in ordenes[:6]]
        for k, van in enumerate(dan):
            van = van if len(van) == 2 else dan[k - 1] + van if k and len(van) == len(dan[k - 1]) == 1 else []
            fin = self.p.inst.fin(ordenes[k])
            if len(van) == 2 and van[0][1] == van[1][1] and van[0][0] != van[1][0] and self.p.raw[fin - 1:fin] == b";" and not self.p.en_macro(fin - 1) and (self.hondo or self.vuelve):
                sigue = next((x for x in ordenes[k + 1:] if x.kind != K.IF_STMT), None)      # detrás de los if (…) return; y al acabar
                ultima = ordenes[-1]
                donde = [(ordenes[k].extent.end.line, fin)] + [(x.extent.start.line, x.extent.start.offset) for x in dict.fromkeys(x for x in (sigue, ultima if ultima.kind == K.RETURN_STMT else None) if x is not None)]
                if ultima.kind != K.RETURN_STMT and ultima is not ordenes[k] and self.p.raw[self.p.inst.fin(ultima) - 1:self.p.inst.fin(ultima)] in (b";", b"}"):
                    donde.append((ultima.extent.end.line, self.p.inst.fin(ultima)))
                self.iguales.append(((van[0][0], van[1][0]), ordenes[k].extent.end.line, fin, "continue;" if self.hondo else self.vuelve, donde))

    def orden(self, s: Any, hay: List[Any], mueven: List[str], suyas: List[str]) -> None:
        k, hs = s.kind, self.p.hijos(s)
        if k == K.COMPOUND_STMT:
            return self.bloque(s, hay, mueven, False)
        if k == K.DECL_STMT:
            for v in s.get_children():
                for d in [v] if v.kind == K.VAR_DECL else [h for h in v.get_children() if h.kind == K.UNEXPOSED_DECL]:
                    hay.append(d)                                         # antes de mirar lo que vale: una lambda puede llamarse a sí misma
                    suyas.append(d.spelling)
                    self.declara(d)
                for h in [h for h in v.get_children() if h.kind.is_expression()] if v.kind != K.VAR_DECL else []:      # auto [a, b] = t[i];
                    self.anda(h)
                    for d in [d for d in v.get_children() if d.kind == K.UNEXPOSED_DECL]:
                        self.usos[d.location.offset].nace = True
                        if self.lo_cambia(v.type):
                            self.es_otra(d, h)
            return None
        if k in BUCLES:
            return self.bucle(s, hs, hay, mueven)
        if k == K.IF_STMT:
            for h in hs[1:2]:
                self.de_si[h.extent.start.offset] = re.findall(r"[A-Za-z_]\w*", self.p.texto(hs[0]))
            for i, h in enumerate(hs):
                if h.kind.is_expression() and i == 0:
                    self.anda(h)
                elif h.kind in (K.IF_STMT, K.DECL_STMT, K.VAR_DECL):
                    self.orden(h, hay, mueven, suyas)
                else:
                    self.bloque(h, hay, mueven, False)
            return None
        if k.is_expression():
            t = self.p.texto(s)
            self.casillas = [*(tuple(x for x in m if x) for m in re.findall(r"\w\[(\w+)\](?:\[(\w+)\])?\s*=(?!=)", t)), *self.casillas][:4]
            self.metidas = [*(tuple(x for x in m if x) for m in re.findall(r"\.(?:push|emplace|push_back|emplace_back)\(\s*\{?\s*(\w+)\s*(?:,\s*(\w+)\s*)?\}?\s*\)", t)), *self.metidas][:4]
            suyas += re.findall(r"([A-Za-z_]\w*)(?:\[[^=;]*\])?\s*(?:[-+*/%&|^]|<<|>>)?=(?!=)", t) + re.findall(r">>\s*([A-Za-z_]\w*)\s*(?=>>|$)", t)
            return self.anda(s, suelta=True)
        for h in s.get_children():
            if h.kind.is_expression():
                self.anda(h)
            else:
                self.orden(h, hay, mueven, suyas)
        return None

    def bucle(self, s: Any, hs: List[Any], hay: List[Any], mueven: List[str]) -> None:
        k = s.kind
        cuerpo = hs[0] if k == K.DO_STMT else hs[-1] if hs else None
        dentro, recorre = list(hay), []                                   # type: List[Any], List[Any]
        if k == K.WHILE_STMT and hs:
            self.colas.append((s, list(hay), re.findall(r"\b(\w+)\s*\.\s*(?:empty|size)\s*\(", self.p.texto(hs[0])), list(mueven), self.camino, list(self.casillas), list(self.metidas)))
        self.camino = (*self.camino, s.extent.start.offset)
        antes, self.para = self.para, (re.findall(r"[A-Za-z_]\w*", self.p.texto(hs[0] if k == K.WHILE_STMT else hs[-1])), self.camino) if k in (K.WHILE_STMT, K.DO_STMT) and hs else ([], ())
        for h in s.get_children():
            if h.kind in (K.VAR_DECL, K.UNEXPOSED_DECL) and k == K.CXX_FOR_RANGE_STMT:
                for d in [h] if h.kind == K.VAR_DECL else [q for q in h.get_children() if q.kind == K.UNEXPOSED_DECL]:
                    self.usos.setdefault(d.location.offset, _Uso(d, True, self.hondo))
                    recorre += [d] if self.lo_cambia(h.type) else []
                    dentro.append(d)
            elif h == cuerpo:
                continue
            elif h.kind == K.DECL_STMT:
                self.orden(h, dentro, mueven, [])
                for v in h.get_children():
                    self.apunta(v, True, "pone")                          # la del propio bucle
            elif h.kind.is_expression():
                self.anda(h, suelta=k == K.FOR_STMT)
                for d in recorre:
                    self.refs.setdefault(d.location.offset, []).extend(self.raices(h))
        if cuerpo is not None:
            nuevas = [d.spelling for d in dentro[len(hay):] if d.type.get_canonical().kind in NUMEROS][:3]
            if self.p.inst.es_llave(cuerpo):
                self.miradas += [((x,), dentro, s.extent.start.line, cuerpo.extent.start.offset + 1, "vuelta", "continue;") for x in nuevas]
            self.bloque(cuerpo, dentro, [*mueven, *nuevas], True)
            if k != K.CXX_FOR_RANGE_STMT:
                self.caminos.append((s, hay, cuerpo))
        self.camino, self.para = self.camino[:-1], antes

    # ── Lo que se le cuenta a cabos.py ────────────────────────────────────────
    def cosa(self, d: Any, hondo: int = 0, aqui: Camino = (), para: Tuple[Sequence[str], Camino] = ((), ())) -> Optional[Cosa]:
        """`hondo`: en cuántos bucles está quien pregunta, y cuáles son. `para`: lo que mira el último while, y cuál es."""
        u = self.usos.get(d.location.offset)
        if u is None or not d.spelling:
            return None
        t, i, n = d.type.get_canonical(), d.location.offset, len(d.spelling.encode())
        antes, tras = (self.p.raw[a:b].decode(errors="replace") for a, b in ((d.extent.start.offset, i), (i + n, max(d.extent.end.offset, i + n))))
        que, const = que_es(t.spelling, "(1)" if u.nace else u.llenada or tras), t.is_const_qualified() or "const" in antes
        tipo, copia = re.sub(r"\s|&|\bconst\b", "", t.spelling), re.fullmatch(r"\s*=\s*\w+\s*", tras) is not None
        if copia and que not in (cabos.NUMERO, cabos.SI, cabos.LETRA):    # por = dist: lo mismo que dist
            de = next((c.referenced for c in d.walk_preorder() if c.kind == K.DECL_REF_EXPR and c.referenced is not None and c.referenced.location.offset < i), None)
            otra = self.cosa(de) if de is not None and self.p.de_aqui(de) else None
            que = otra.que if otra is not None else que
        clavada = d.spelling in para[0] and not const and u.clavada(para[1])
        if t.kind == TK.POINTER and self.sigue.get(tipo.rstrip("*")):
            de = tipo.rstrip("*")
            return Cosa(d.spelling, cabos.PUNTERO, not u.nace and not u.hace and u.hondo < hondo, False, d.location.line, tipo, " ".join(self.sigue[de]), campos=tuple("->" + x for x in self.campos.get(de, [])), en=i, clavada=clavada)
        numero = que in (cabos.NUMERO, cabos.SI, cabos.LETRA)
        vale = re.sub(r"^\s*(?:=|\{|\()\s*|\s*[)}]?\s*$", "", tras) if numero else ""
        if numero:                                                        # ¿empieza con un valor cualquiera, a la espera de otro?
            nada = re.fullmatch(r"-?\d{1,18}[uUlL]*|true|false|'.'|", vale) is not None
        elif que == cabos.TEXTO:
            nada = re.fullmatch(r'\s*=?\s*[({]?\s*(?:"")?\s*[)}]?', tras) is not None
        else:
            nada = not re.search(r"=|\{\s*[^\s}]|\bbegin\b", tras) or que == cabos.VACIA and re.fullmatch(_CON_UNO, tras) is not None
            vale = tras.strip(" =") if que == cabos.VACIA and re.fullmatch(_CON_UNO, tras) else ""
        if que == cabos.LABERINTO:
            vacia = re.match(r"(?:std::)?(?:__\w+::)?vector<(?:std::)?(?:__\w+::)?(?:basic_)?string", tipo) is not None and not tras.strip() and not u.hace and not u.cin and u.lee and not u.nace
            return Cosa(d.spelling, que, vacia, linea=d.location.line, tipo=tipo, fija=u.lee and not u.hace & {"pone", "sube"} and not const, en=i)
        valia = vale if que in (cabos.NUMERO, cabos.SI) else "false" if que in (cabos.SIES, cabos.TABLA_SIES) and "true" not in tras else "0" if que in (cabos.LISTA, cabos.TABLA) and nada and "," not in tras else ""
        siempre = u.hace == {"pone"} and not u.cuenta and bool(valia) and u.valen == {valia}      # k = 0, y otra vez k = 0; usado[x] = false, y nunca es true
        nadie = (siempre or not u.hace & {"pone", "sube", "cin"} or que in (cabos.VACIA, cabos.PARES) and not u.crece and not u.cin) and (u.lee or bool(u.hace)) and not const and not u.nace      # nadie le da nada
        fija = (nadie and not nada or u.nace and bool(para[0]) and not const and u.lee) and not u.hace and que == cabos.NUMERO and u.hondo < hondo
        de_uno = re.sub(r"^(?:std::)?(?:__\w+::)?(?:vector|deque|array)<(.*?)(?:,\d+)?>$|^(.*)\[\d+\]$", lambda m: m[1] or m[2], tipo)
        relleno = ""
        if que in (cabos.LISTA, cabos.TABLA, cabos.CUBOS):
            m = re.search(r",\s*(-?\w[\w.]*)\s*\)+\s*$", tras) or re.search(rf"\b(?:memset\(\s*{re.escape(d.spelling)}\s*,|fill\(\s*{re.escape(d.spelling)}\b[^;]*,|{re.escape(d.spelling)}\.assign\([^;]*,)\s*(-?\w[\w.]*)\s*[,)]", self.p.raw.decode(errors="replace"))
            relleno = m[1] if m and m[1] not in ("0", "false", "0x3f") else ""
        campos = tuple("." + x for x in (self.campos.get(de_uno) or (("first", "second") if re.match(r"(?:std::)?(?:__\w+::)?pair<(?:int|long|longlong|double),(?:int|long|longlong|double)>$", de_uno) else ())))
        bucle = u.quieta_dentro(aqui, que in (cabos.COLA, cabos.COLA_PARES)) if que in DE_VARIAS or que == cabos.VACIA and u.hace & {"quita"} else 0
        bucle = bucle or int(bool(aqui) and que in DE_VARIAS and not u.hace and not const and copia)      # y a por no se le pone nada
        return Cosa(d.spelling, que, nadie and nada or bucle > 0, not u.lee and not u.cin and (bool(u.hace) or u.nace or que == cabos.NUMERO and bool(vale) and not nada), d.location.line, tipo, vale or ("0" if que == cabos.NUMERO else ""), fija, u.lee and u.hace == {"sube"}, campos, de_uno != tipo, i, relleno=relleno, const=const, clavada=clavada or d.spelling in para[0] and nadie and nada, leida=u.cin)

    def lo_que_hay(self) -> List[Cosa]:
        """Los cabos que se podrían contar. De un parámetro que no se usa, o de algo que solo se lee de la entrada, no hay nada que decir."""
        res = [self.cosa(u.c) for u in self.usos.values() if not u.nace and u.c.kind == K.VAR_DECL and not (u.cin and not u.lee) and not self.p.en_macro(u.c.location.offset)]
        res = [c for c in res if c is not None and cabos.suelto(c)]
        for s, hay, colas, _, camino, _, _ in self.colas:                    # se vacía, y dentro del bucle, donde se recorren los vecinos, no se mete nada
            solo_eso = any(h.kind in BUCLES for h in self.p.hijos(s)[-1].walk_preorder()) and re.fullmatch(r"!\s*\w+\s*\.\s*empty\(\s*\)|\w+\s*\.\s*size\(\s*\)(?:\s*>\s*0)?", self.p.texto(self.p.hijos(s)[0]))      # en while (!st.empty() && …) st.pop(); se mete después
            for d in (d for d in hay if solo_eso and d.spelling in colas and d.location.offset in self.usos):
                u, c = self.usos[d.location.offset], self.cosa(d)
                if c is not None and not c.quieta and "quita" in u.hace and u.quieta_dentro((*camino, s.extent.start.offset)) == s.extent.start.offset and u.ultima < s.extent.start.offset and c.que in (cabos.COLA, cabos.COLA_PARES):
                    res.append(c._replace(vacio=s.extent.start.line))
        return res + [Cosa(f.spelling, cabos.FUNCION, linea=f.location.line) for f in self.sin_llamar()]

    def sin_llamar(self) -> List[Any]:
        """Las funciones que no devuelven nada, y a las que no llama nadie. Si son muchas, es que se copiaron de algún sitio por si hacían falta."""
        res = [c for c in self.p.inst.propios() if c.kind == K.FUNCTION_DECL and c.is_definition() and c.spelling != "main" and c.result_type.kind == TK.VOID and not {c.location.offset, c.canonical.location.offset} & self.llaman
               and all(a.type.get_canonical().kind in NUMEROS for a in c.get_arguments())]
        return res if len(res) < 3 else []

    def metodos(self) -> Dict[str, List[Tuple[str, int]]]:
        """De cada struct, los métodos que no devuelven nada y a los que no llama nadie: ft.add(i, x). En una plantilla hay muchos así, y no dice nada."""
        res = [(s.type.get_canonical().spelling, f.spelling, len(list(f.get_arguments()))) for s in self.p.inst.propios() if s.kind in STRUCTS for f in s.get_children()
               if f.kind == K.CXX_METHOD and f.is_definition() and f.result_type.kind == TK.VOID and f.location.offset not in self.llaman and all(a.type.get_canonical().kind in NUMEROS for a in f.get_arguments())]
        return {s: [(f, n) for de, f, n in res if de == s] for s, _, _ in res} if len(res) < 3 else {}

    def sitios(self) -> List[_Hueco]:
        res = []
        sin_llamar, metodos = self.sin_llamar(), self.metodos()
        signo = "-" if re.search(r"\bpush\(\s*[{(]?\s*-|\bemplace\(\s*-|make_pair\(\s*-", self.p.raw.decode(errors="replace")) else ""
        restos = list(dict.fromkeys(re.findall(r"%=?\s*([A-Za-z_]\w*)", re.sub(r'"[^"\n]*"', "", self.p.raw.decode(errors="replace")))))
        for b, hay, mueven, suyas, bucle, llaman, camino, cerca, entra, para in self.crudos:
            vistas: Dict[str, Any] = {d.spelling: d for d in hay}         # la de más adentro tapa a la de fuera
            hondo = max([self.usos[d.location.offset].hondo for d in hay if d.location.offset in self.usos] + [len(mueven), int(bucle)])
            cosas = [c for c in (self.cosa(d, hondo, camino, para) for d in vistas.values()) if c is not None]
            llama = [(f.spelling, len(list(f.get_arguments()))) for f in sin_llamar if f.location.offset not in camino[:1] and f.extent.end.offset <= b.extent.start.offset]
            llama += [(f"{d.spelling}.{f}", n) for d in vistas.values() if metodos and d.location.offset < b.extent.start.offset for f, n in metodos.get(d.type.get_canonical().spelling, [])]
            t = self.p.texto(b)
            if bucle:                                                      # cin >> a >> b, y en este bucle no se usan: que en otro sí no quiere decir nada
                leidas = {*re.findall(r">>\s*([A-Za-z_]\w*)\b(?!\s*[\[.(])", t), *mueven[-3:]}
                cosas = [c._replace(muerta=True) if c.nombre in leidas and len(re.findall(rf"\b{re.escape(c.nombre)}\b", t)) == (c.nombre in suyas) else c for c in cosas]
            solo = b.kind != K.COMPOUND_STMT
            ordenes = [] if solo else list(b.get_children())
            acaba = bool(ordenes) and ordenes[-1].kind in _FUERA
            fin = b.extent.start.offset if solo else ordenes[-1].extent.start.offset if acaba else b.extent.end.offset - 1
            linea = b.extent.start.line if solo or not ordenes else (ordenes[-2] if acaba and len(ordenes) > 1 else ordenes[-1]).extent.end.line
            cambian = [x or y for x, y in re.findall(r"\b([A-Za-z_]\w*)\s*(?:\+\+|--|[-+*/%&|^]?=(?!=))|(?:\+\+|--)\s*([A-Za-z_]\w*)", t)]
            s = Sitio(cosas, mueven, suyas, [d.spelling for d in hay if d.kind == K.PARM_DECL and d.type.get_canonical().kind in NUMEROS], self.p.letras, cerca, llama, signo=signo, restos=restos, cambian=cambian, si=self.de_si.get(b.extent.start.offset, []))
            res.append(_Hueco(s, linea, fin, "detras", self.p.inst.fin(b) if solo else 0))
            if (bucle or entra) and not solo:
                res.append(_Hueco(s, entra or b.extent.start.line, b.extent.start.offset + 1, "entra" if entra else "vuelta"))
            elif not solo and len(mueven) + len(camino) > 1 and ordenes and not self.p.en_macro(ordenes[0].extent.start.offset):      # if (…) { aquí; q.push(v); }
                res.append(_Hueco(s, ordenes[0].extent.start.line, ordenes[0].extent.start.offset, "delante"))
            for x in llaman:                                              # camino.push_back(v), justo antes de llamarse otra vez
                if not solo:
                    res.append(_Hueco(s, x.extent.start.line, x.extent.start.offset, "delante"))
            res += [_Hueco(s, x.extent.start.line, x.extent.start.offset, "delante", medio=True) for x in ordenes[1:] if not self.p.en_macro(x.extent.start.offset)]
        for w, hay, colas, mueven, camino, casillas, metidas in self.colas:      # while (!q.empty()), y antes no se mete nada, o no se apunta nada de lo que se ha metido
            en, dentro = w.extent.start.offset, (*camino, w.extent.start.offset)
            vacias = [d for d in hay if d.spelling in colas and d.location.offset in self.usos and self.usos[d.location.offset].cambia and all(c[:len(dentro)] == dentro for c in self.usos[d.location.offset].cambia)]
            if (vacias or metidas and colas) and not self.p.en_macro(en):
                cosas = [c for c in map(self.cosa, {d.spelling: d for d in hay}.values()) if c is not None]
                res.append(_Hueco(Sitio(cosas, mueven, [], [d.spelling for d in hay if d.kind == K.PARM_DECL and d.type.get_canonical().kind in NUMEROS], vacias=[d.spelling for d in vacias], casillas=casillas, metidas=metidas if colas else []), w.extent.start.line, en, "delante"))
        return [h._replace(sitio=h.sitio._replace(hay=[c for c in h.sitio.hay if c.en < h.en])) for h in res]


    # ── Y otras líneas que faltan a menudo ────────────────────────────────────
    def limites(self, hay: Sequence[Cosa]) -> List[Tuple[str, str]]:
        """Cuánto mide la tabla: lo primero que se lee, o lo que diga ella."""
        t, nums = self.p.raw.decode(errors="replace"), {c.nombre for c in hay if c.que == cabos.NUMERO}
        van = [(a, b) for a, b in re.findall(r"\bcin\s*>>\s*(\w+)\s*>>\s*(\w+)", t)[:1]] + [(x, x) for x in re.findall(r"\bcin\s*>>\s*(\w+)\s*;", t)[:1]]
        van = [p for a, b in van if {a, b} <= nums for p in dict.fromkeys(((a, b), (b, a)))]
        return van or [(f"(int){c.nombre}.size()", f"(int){c.nombre}[0].size()") for c in hay if c.que in (cabos.LABERINTO, cabos.TABLA, cabos.CUBOS) and "vector" in c.tipo][:1]

    def otras(self, este: str) -> None:
        """La guarda de una casilla, la hermana de una orden y darle la vuelta a un camino."""
        p, todo = self.p, re.sub(r"\s", "", self.p.raw.decode(errors="replace"))

        def conoce(hay: Sequence[Any], en: int) -> List[Cosa]:
            return [c for c in map(self.cosa, {d.spelling: d for d in hay}.values()) if c is not None and c.en < en]
        for quien, hay, linea, i, donde, si_no in self.miradas:
            cosas = conoce(hay, i)
            for c in cabos.guardas(quien, Sitio(cosas, [], [], letras=p.letras), self.limites(cosas), " || ", "{0}.count({1})"):
                if si_no == "continue;" or si_no == "return;" or len(quien) == 2:
                    p.orden(2 if " || " in c and " != '" in c else 1, linea, i, i, f" if ({c}) {si_no}", f" if ({este} && ({c})) {si_no}", pon=f"if ({c}) {si_no}", donde=donde)
        for (a, b), linea, i, si_no, sitios in self.iguales:
            p.orden(1, linea, i, i, f" if ({a} == {b}) {si_no}", f" if ({este} && {a} == {b}) {si_no}", pon=f"if ({a} == {b}) {si_no}", donde="detras")
            for x in dict.fromkeys(x for x, n, tipo, desde, hasta in p.lista_de_casillas() if n == 1 and tipo in ("int", "long long") and desde <= i < hasta):
                for c in (f"{x}[{a}] = {b};", f"{x}[{b}] = {a};", f"{x}[{a}] += {x}[{b}];", f"{x}[{b}] += {x}[{a}];"):
                    if re.sub(r"\s", "", c) not in todo:
                        for k, (linea, j) in enumerate(sitios):
                            detras = p.raw[j - 1:j] in (b";", b"}")
                            p.orden(1, linea, j, j, f" {c}" if detras else f"{c} ", f" if ({este}) {{ {c} }} ", pon=c, donde="detras" if detras else "delante")
        for s, hay in self.sueltas:
            t, fin = p.texto(s) + ";", p.inst.fin(s)
            if len(t) > 100 or "\n" in t or re.search(r"\bc(?:in|out|err)\b|\bprintf|\bscanf|\bgetline", t) or p.raw[fin - 1:fin] != b";":
                continue
            for x in dict.fromkeys(re.findall(r"\b(\w+)\.(?:front|top)\(\)", t)):      # q.push(q.front()); y detrás no se saca
                if not re.match(rf"\s*{x}\.pop", p.raw[fin:fin + 200].decode(errors="replace")) and f"{x}.pop" not in t:
                    p.orden(1, s.extent.end.line, fin, fin, f" {x}.pop();", f" if ({este}) {x}.pop();", pon=f"{x}.pop();", donde="detras")
            for c in cabos.hermanas(t, conoce(hay, s.extent.start.offset)):
                if re.sub(r"\s", "", c) not in todo:
                    p.orden(1, s.extent.end.line, fin, fin, " " + c, f" if ({este}) {{ {c} }}", pon=c, donde="detras")
        for s, hay, cuerpo in self.caminos:                               # while (v != 1) { camino.push_back(v); v = padre[v]; }, y sale al revés
            fin = p.inst.fin(s)
            for x in dict.fromkeys(re.findall(r"\b(\w+)(?:\.push_back\(|\s*\+=\s*)", p.texto(cuerpo))):
                c = next((c for c in conoce(hay, fin) if c.nombre == x and c.que in (cabos.VACIA, cabos.TEXTO, cabos.PARES)), None)
                if c is not None and f"reverse({x}." not in todo and not p.en_macro(fin - 1):
                    t = f"reverse({x}.begin(), {x}.end());"
                    p.orden(1, s.extent.end.line, fin, fin, " " + t, f" if ({este}) {t}", pon=t, donde="detras")


def escribe(o: Orden, cosas: Sequence[Cosa]) -> Tuple[str, str]:
    """(cómo se enseña, cómo se compila)."""
    def fuera(x: str) -> str:
        return re.sub(r"\bstd::|\b__\w+::", "", next((c.tipo for c in cosas if c.nombre == x), "")).split("<")[0]
    como, a, b = o
    b = re.sub(r"(\w+)\[-1\]", lambda m: f"{m[1]}.{ {'queue': 'front', 'stack': 'top', 'priority_queue': 'top'}.get(fuera(m[1]), 'back')}()", {"sí": "true", "no": "false"}.get(b, b))
    if como == "sigue":
        return f"{a} = max({b}, {a} + {b});", f"{a} += {b}; if ({a} < {b}) {a} = {b};"
    if como in ("max", "min"):                                            # que valga aunque uno sea long long y el otro no
        return f"{a} = {como}({a}, {b});", f"if ({a} {'<' if como == 'max' else '>'} {b}) {a} = {b};"
    if como == "llama":
        return f"{a}({b});", f"{a}({b});"
    if como == "resta":
        t = ", ".join(f"{x}--" for x in a.split(", ")) + ";"
        return t, t
    if como == "gira":
        t = {"queue": f"{a}.push({a}.front()); {a}.pop();", "deque": f"{a}.push_back({a}.front()); {a}.pop_front();"}.get(fuera(a), "")
        return t, t
    if como == "saca":
        t = f"{a}.pop{'' if fuera(a) not in ('vector', 'deque') else '_front' if b and fuera(a) == 'deque' else '_back'}();"
        return t, t
    if como != "mete":
        t = f"{a}{'++' if como == '+=' else '--'};" if como in ("+=", "-=") and b == "1" else f"{a} {como} {b};"
        return t, t
    llama = "push_back" if "[" in a or fuera(a) in ("vector", "deque") else "insert" if "set" in fuera(a) else "push"
    t = f"{a}.{llama}({'{' + b + '}' if ', ' in b else b});"
    return t, t


def pon(p: Any, este: str, tope: int = 500) -> List[Cosa]:
    """Pone delante de los cambios de `p` las líneas que podrían faltar por los cabos que quedan sueltos, y detrás, otras que faltan a menudo. Devuelve los cabos."""
    def asi(h: _Hueco, fase: int, t: str, hace: str) -> Tuple[Any, ...]:
        """Lo que hay que decirle a p.orden."""
        if h.solo:
            return fase, h.linea, h.en, h.solo, f"{{ {p.raw[h.en:h.solo].decode(errors='replace')} {t} }}", "{ ", f" if ({este}) {{ {hace} }} }}", t, h.donde
        return fase, h.linea, h.en, h.en, f" {t}" if h.donde == "vuelta" else f"{t} ", f"if ({este}) {{ {hace} }} ", "", t, h.donde
    m, los_demas, p.van = _Mira(p), p.van, []
    van: List[Tuple[int, int, int, Any]] = []                             # de más a menos probable, y de cada sitio, primero los primeros
    ultimas: List[Tuple[int, Any]] = []                                   # y si nada sirve, entre dos líneas (antes[c] = total;, y detrás cambia total), y lo que se hace en otro sitio y ahí no
    vistas: Set[Tuple[int, str]] = set()
    for h in sorted(m.sitios(), key=lambda h: (-len(h.sitio.mueven), h.en)):
        for k, (fase, lejos, o) in enumerate(cabos.ordenes(h.sitio)):
            t, hace = escribe(o, h.sitio.hay)
            if h.medio and fase == 1 and lejos < 2 and h.sitio.mueven and (h.en, t) not in vistas and any(c.quieta and c.nombre == o[1].split("[")[0] for c in h.sitio.hay):
                ultimas.append((0, asi(h, cabos.ULTIMA, t, hace)))
            if (h.en, t) in vistas or h.medio and fase and (o[0] != "-=" or lejos):
                continue
            vistas.add((h.en, t))
            van.append((fase, lejos, k, asi(h, fase, t, hace)))
        for t, hace in [escribe(o, h.sitio.hay) for o in cabos.por_si_acaso(h.sitio)]:
            if t and (h.en, t) not in vistas:
                vistas.add((h.en, t))
                ultimas.append((1 + h.medio, asi(h, cabos.ULTIMA, t, hace)))
    for x in [*(x for *_, x in sorted(van, key=lambda q: q[:3])[:tope]), *(x for _, x in sorted(ultimas, key=lambda q: q[0])[:200])]:
        p.orden(*x)
    p.van += los_demas
    m.otras(este)
    return m.lo_que_hay()
