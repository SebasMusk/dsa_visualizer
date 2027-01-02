"""retoques/cabos_python.py — los cabos sueltos de un programa de Python (ver cabos.py): qué se hace con cada variable y dónde se podría poner la línea que falta."""
from __future__ import annotations

import ast
import re
from typing import Any, Dict, Iterator, List, NamedTuple, Optional, Sequence, Set, Tuple

from . import Retoque, cabos
from .cabos import DE_VARIAS, Camino, Cosa, Orden, Sitio

_METODOS = {**dict.fromkeys(("append", "appendleft", "add", "insert", "extend", "extendleft", "update", "setdefault", "symmetric_difference_update"), "pone"),
            **dict.fromkeys(("pop", "popleft", "popitem", "remove", "discard", "clear", "difference_update", "intersection_update"), "quita"), **dict.fromkeys(("sort", "reverse", "rotate"), "mueve")}
_FUNCIONES = {"heappush": "pone", "heappushpop": "pone", "heapreplace": "pone", "insort": "pone", "insort_left": "pone", "insort_right": "pone", "shuffle": "mueve", "heapify": "mueve", "heappop": "quita"}
_SALEN = (ast.Break, ast.Continue, ast.Return, ast.Raise)


class _Uso(cabos.Uso):
    """`valor`: con qué empieza. `de`: de qué función es. `que`: qué es, si se sabe por otro lado. `toca`: lo que se le hace a lo que lleva dentro, y dónde: si es un trozo de otra, se le hace a la otra."""

    def __init__(self, linea: int, de: Any, nace: bool = False) -> None:
        super().__init__(nace, 0)
        self.linea, self.de, self.valor, self.que = linea, de, None, ""   # type: int, Any, Any, str
        self.toca: Set[Tuple[str, Camino]] = set()


class _Hueco(NamedTuple):
    sitio: Sitio
    linea: int
    en: int
    donde: str
    sangria: int
    medio: bool = False


def _es_entrada(v: Any) -> bool:
    return any(isinstance(x, ast.Name) and x.id in ("input", "stdin", "open") or isinstance(x, ast.Attribute) and x.attr in ("stdin", "readline") for x in ast.walk(v))


def _llama(v: Any) -> str:
    return (v.func.id if isinstance(v.func, ast.Name) else getattr(v.func, "attr", "")) if isinstance(v, ast.Call) else ""


def _es_corto(v: Any) -> str:
    """Una variable o un número escrito, tal como se escriben."""
    return v.id if isinstance(v, ast.Name) else str(v.value) if isinstance(v, ast.Constant) and type(v.value) is int else ""


def _lo_de_dentro(v: Any) -> List[Any]:
    """Lo que tiene al nacer deque([1]), [(0, s)], {s} o {s: 0}."""
    v = v.args[0] if _llama(v) in ("deque", "set", "list") and v.args else v
    return v.keys if isinstance(v, ast.Dict) else v.elts if isinstance(v, (ast.List, ast.Set)) else []


def _indices_de(x: Any) -> Tuple[str, ...]:
    """De visto[i][j], (i, j). Si alguno no es una variable ni un número, nada."""
    res: List[str] = []
    while isinstance(x, ast.Subscript):
        res = [*map(_es_corto, x.slice.elts if isinstance(x.slice, ast.Tuple) else [x.slice]), *res]
        x = x.value
    return tuple(res) if all(res) else ()


def _con_que(v: Any) -> str:
    """Con qué se llena una lista, si no es con ceros: [-1] * n, [[INF] * m for _ in range(n)]."""
    v = v.elt if isinstance(v, ast.ListComp) else v
    if not isinstance(v, ast.BinOp) or not isinstance(v.op, ast.Mult) or not isinstance(v.left, ast.List) or len(v.left.elts) != 1:
        return ""
    return ast.unparse(v.left.elts[0]) if _es_numero(v.left.elts[0]) and ast.unparse(v.left.elts[0]) != "0" else ""


def _sitio(n: Any) -> int:
    return n.lineno * 1000 + n.col_offset


def _es_numero(v: Any) -> bool:
    """Un número escrito, o INF."""
    return isinstance(v, ast.Name) and v.id.isupper() or isinstance(v, ast.Constant) and type(v.value) in (int, float) or isinstance(v, ast.UnaryOp) and isinstance(v.op, (ast.USub, ast.UAdd)) and _es_numero(v.operand) or _llama(v) == "float" and bool(v.args) and isinstance(v.args[0], ast.Constant) \
        or isinstance(v, ast.BinOp) and isinstance(v.op, (ast.Pow, ast.LShift, ast.Mult)) and _es_numero(v.left) and _es_numero(v.right)


def _es_cuenta(v: Any) -> bool:
    """n + 1, 2 * n: seguro que es un número."""
    return isinstance(v, ast.BinOp) and isinstance(v.op, (ast.Add, ast.Sub, ast.Mult, ast.FloorDiv)) and all(isinstance(x, ast.Name) or _es_numero(x) or _es_cuenta(x) for x in (v.left, v.right)) and any(_es_numero(x) or _es_cuenta(x) for x in (v.left, v.right))


def que_es(v: Any) -> Tuple[str, bool]:
    """(qué es lo que empieza valiendo eso, ¿es un valor cualquiera, a la espera de otro?)."""
    if v is None:
        return cabos.OTRA, False
    if isinstance(v, ast.Constant) and type(v.value) is bool:
        return cabos.SI, True
    if _es_numero(v):
        return cabos.NUMERO, True
    if isinstance(v, (ast.Constant, ast.JoinedStr)):
        return cabos.TEXTO if isinstance(v, ast.JoinedStr) or isinstance(v.value, str) else cabos.OTRA, isinstance(v, ast.Constant) and v.value == ""
    f = _llama(v)
    if f in ("set", "dict", "deque", "Counter", "list") and not v.args or isinstance(v, (ast.List, ast.Dict)) and not (v.elts if isinstance(v, ast.List) else v.keys):
        return {"set": cabos.CONJUNTO, "dict": cabos.MAPA, "deque": cabos.COLA, "Counter": cabos.MAPA}.get(f, cabos.MAPA if isinstance(v, ast.Dict) else cabos.VACIA), True
    if isinstance(v, ast.List) and len(v.elts) == 1 and not isinstance(v.elts[0], (ast.List, ast.Tuple, ast.ListComp, ast.Starred)):      # pasos = [n], y se le van poniendo más
        return cabos.VACIA, True
    if f == "defaultdict":
        de = v.args[0] if v.args else None
        return (cabos.CUBOS if isinstance(de, ast.Name) and de.id in ("list", "set") else cabos.MAPA), True
    if isinstance(v, ast.ListComp) and _llama(v.elt) == "list" and v.elt.args and que_es(v.elt.args[0])[0] == cabos.TEXTO:
        return cabos.LABERINTO, False
    if isinstance(v, ast.ListComp) and que_es(v.elt) == (cabos.TEXTO, False):
        return cabos.TEXTOS, False
    if isinstance(v, (ast.Dict, ast.Set)):
        return cabos.MAPA if isinstance(v, ast.Dict) else cabos.CONJUNTO, False
    dentro = v.elt if isinstance(v, ast.ListComp) else v.left.elts[0] if isinstance(v, ast.BinOp) and isinstance(v.op, ast.Mult) and isinstance(v.left, ast.List) and len(v.left.elts) == 1 else None
    if dentro is not None:
        que, nada = que_es(dentro) if not _es_cuenta(dentro) else (cabos.NUMERO, isinstance(v, ast.BinOp))      # [n + 1] * m
        return {cabos.NUMERO: cabos.LISTA, cabos.SI: cabos.SIES, cabos.LISTA: cabos.TABLA, cabos.SIES: cabos.TABLA_SIES, cabos.VACIA: cabos.CUBOS}.get(que, cabos.OTRA), nada
    if f == "deque":
        return cabos.COLA, False
    if isinstance(v, ast.List) and len({ast.dump(x) for x in v.elts}) == 1 and que_es(v.elts[0])[1]:      # [INF, INF]
        return {cabos.NUMERO: cabos.LISTA, cabos.SI: cabos.SIES, cabos.VACIA: cabos.CUBOS}.get(que_es(v.elts[0])[0], cabos.OTRA), len(v.elts) > 1
    if f in ("list", "sorted") or isinstance(v, (ast.List, ast.ListComp)):
        return cabos.LISTA, False
    if f in ("int", "len", "sum", "max", "min", "abs", "gcd", "round", "ord", "pow", "bisect", "bisect_left", "bisect_right", "popleft", "pop", "heappop", "find", "index", "count", "bit_length", "isqrt", "comb", "lcm", "factorial"):
        return cabos.NUMERO, False
    if isinstance(v, (ast.Compare, ast.BoolOp)) or isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.Not):
        return cabos.SI, False
    return (cabos.TEXTO, False) if f in ("input", "strip", "readline", "rstrip", "str", "join") else (cabos.OTRA, False)


# De qué es cada una de las cosas que hay dentro
_DENTRO = {cabos.LISTA: cabos.NUMERO, cabos.COLA: cabos.NUMERO, cabos.VACIA: cabos.NUMERO, cabos.CONJUNTO: cabos.NUMERO, cabos.MAPA: cabos.NUMERO, cabos.SIES: cabos.SI, cabos.TABLA: cabos.LISTA, cabos.TABLA_SIES: cabos.SIES, cabos.CUBOS: cabos.LISTA,
           cabos.TEXTO: cabos.LETRA, cabos.TEXTOS: cabos.TEXTO, cabos.LABERINTO: cabos.TEXTO}


class _Mira:
    def __init__(self, p: Any) -> None:
        self.p, self.arbol = p, p.arbol
        self.de: Dict[Any, Dict[str, _Uso]] = {}                          # función (o el programa) → sus variables
        self.fuera_de: Dict[Any, Any] = {}                                # función → la función en la que está escrita, o el programa
        self.globales: Dict[Any, Set[str]] = {}
        self.refs: List[Tuple[_Uso, _Uso]] = []                           # (lo que recibe una función, lo que se le pasa)
        self.crudos: List[Tuple[Any, List[Any], Any, List[str], bool, Camino, List[str], Tuple[List[str], Camino]]] = []
        self.colas: List[Tuple[Any, Any, List[str], List[str], Camino, List[Tuple[str, ...]], List[Tuple[str, ...]]]] = []      # while q: …
        self.camino, self.arriba, self.escrito, self.entera = (0,), [], "", False      # type: Camino, List[List[str]], str, bool
        self.casilla = 0                                                  # ¿es una casilla lo que se mira, y no la lista entera?
        self.para: Tuple[List[str], Camino] = ([], ())                    # lo que mira el while en el que se está, y cuál es
        self.casillas: List[Tuple[str, ...]] = []                         # dist[1] = 0, visto[x][y] = True: en cuáles se acaba de escribir
        self.metidas: List[Tuple[str, ...]] = []                          # q.append(1), heappush(q, (0, s)): y qué se acaba de meter
        self.miradas: List[Tuple[Tuple[str, ...], Any, int, int, int, str, str]] = []      # dónde se podría mirar si toca esa casilla: (cuál, función, línea, dónde, sangría, dónde es eso, qué se hace si no toca)
        self.iguales: List[Tuple[Tuple[str, str], Any, int, List[Tuple[int, int, str]], str]] = []      # a, b = raiz(a), raiz(b); y detrás, a lo mejor, if a == b: return; y luego, padre[a] = b
        self.sigue = sorted({"." + t.attr for c in ast.walk(self.arbol) if isinstance(c, ast.ClassDef) for n in ast.walk(c) if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Attribute)
                             and (isinstance(n.value, ast.Constant) and n.value.value is None or isinstance(n.value, ast.Name) and n.value.id == t.attr and re.search(rf"\b{t.attr}\s*=\s*None", p.codigo))})[:2]
        self.campos = sorted({"." + t.attr for c in ast.walk(self.arbol) if isinstance(c, ast.ClassDef) for n in ast.walk(c) if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Attribute)
                              and (isinstance(n.value, ast.Name) and n.value.id == t.attr or _es_numero(n.value))} - set(self.sigue))[:2]
        self.funciones = {f.name: f for f in ast.walk(self.arbol) if isinstance(f, ast.FunctionDef)}
        self.declara(self.arbol, None)
        self.bloque(self.arbol, self.arbol.body, self.arbol, [], 0, False)
        for _ in range(3):
            for recibe, da in self.refs:
                if que_es(da.valor)[0] not in (cabos.NUMERO, cabos.SI, cabos.TEXTO):
                    da.hace |= {x for x, _ in recibe.toca}
                    da.toca |= recibe.toca
                    da.cambia |= {x for hace, x in recibe.toca if hace in ("pone", "sube", "baja")}
                    da.cuenta = da.cuenta or bool(recibe.toca)
                    da.crece = da.crece or bool(recibe.toca)
                    recibe.lee = recibe.lee or bool(recibe.hace)

    # ── Qué variables hay ─────────────────────────────────────────────────────
    def declara(self, f: Any, fuera: Any) -> None:
        self.de[f], self.fuera_de[f], self.globales[f] = {}, fuera, set()
        if isinstance(f, ast.FunctionDef):
            for a in [*f.args.args, *f.args.kwonlyargs, *(x for x in (f.args.vararg, f.args.kwarg) if x)]:
                self.de[f][a.arg] = _Uso(f.lineno, f, True)
        van = list(ast.iter_child_nodes(f)) if isinstance(f, ast.Module) else list(f.body)
        while van:
            n = van.pop(0)
            if isinstance(n, ast.FunctionDef):
                self.declara(n, f)
            elif isinstance(n, (ast.Global, ast.Nonlocal)):
                self.globales[f] |= set(n.names)
            elif not isinstance(n, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id not in self.globales[f]:
                    self.de[f].setdefault(n.id, _Uso(n.lineno, f))
                van += ast.iter_child_nodes(n)

    def busca(self, x: str, f: Any) -> Optional[_Uso]:
        while f is not None:
            if x in self.de[f] and x not in self.globales[f]:
                return self.de[f][x]
            f = self.fuera_de[f]
        return None

    # ── Qué se hace con cada una ──────────────────────────────────────────────
    def anda(self, n: Any, f: Any, lee: bool = True, hace: str = "", suelta: bool = False, tapadas: Sequence[str] = (), menos: str = "") -> None:
        """`tapadas`: las que son de una lista por comprensión. `menos`: x = x + 1 no cuenta como mirar x."""
        if isinstance(n, ast.Name):
            u = self.busca(n.id, f) if n.id not in tapadas else None
            if u is not None:
                mira = lee and n.id != menos
                u.lee = u.lee or mira
                u.hace |= {hace} if hace else set()
                u.toca |= {(hace, self.camino)} if hace and not self.entera else set()
                if hace in ("pone", "sube", "baja"):
                    u.cambia.add(self.camino)
                    u.cuenta = u.cuenta or not self.escrito
                    u.valen.add(self.escrito)
                    u.crece = u.crece or not self.casilla
                    u.ultima = max(u.ultima, n.lineno)
                if mira or hace == "quita":
                    u.mira.add(self.camino)
                if hace == "quita":
                    u.saca.add(self.camino)
            return
        mas = {"tapadas": tapadas, "menos": menos}                        # type: Dict[str, Any]
        if isinstance(n, ast.Subscript):
            self.casilla += 1
            self.anda(n.value, f, lee, hace, **mas)
            self.casilla -= 1
            return self.anda(n.slice, f, **mas)
        if isinstance(n, ast.Attribute):
            return self.anda(n.value, f, True, **mas)
        if isinstance(n, ast.IfExp):                                      # (suben if x > 0 else bajan).append(x)
            self.anda(n.test, f, **mas)
            self.anda(n.body, f, lee, hace, **mas)
            return self.anda(n.orelse, f, lee, hace, **mas)
        if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            for g in n.generators:
                self.anda(g.iter, f, tapadas=tapadas, menos=menos)
                tapadas = [*tapadas, *(x.id for x in ast.walk(g.target) if isinstance(x, ast.Name))]
            for h in [*(x for g in n.generators for x in g.ifs), *([n.key, n.value] if isinstance(n, ast.DictComp) else [n.elt])]:
                self.anda(h, f, tapadas=tapadas, menos=menos)
            return
        if isinstance(n, ast.Lambda):
            return self.anda(n.body, f, tapadas=[*tapadas, *(a.arg for a in n.args.args)], menos=menos)
        if isinstance(n, ast.Call):
            nombre = _llama(n)
            if nombre in ("append", "appendleft", "heappush") and n.args and suelta:
                mete = n.args[-1].elts if isinstance(n.args[-1], ast.Tuple) else [n.args[-1]]
                self.metidas = [tuple(map(_es_corto, mete)), *self.metidas][:4] if len(mete) < 3 and all(map(_es_corto, mete)) else self.metidas
            if isinstance(n.func, ast.Attribute) and nombre in _METODOS:
                self.anda(n.func.value, f, not suelta, _METODOS[nombre], **mas)
            else:
                self.anda(n.func, f, **mas)
            suya = self.funciones.get(nombre) if isinstance(n.func, ast.Name) else None
            for i, x in enumerate(n.args):
                self.anda(x, f, not (nombre in _FUNCIONES and suelta and not i), _FUNCIONES.get(nombre, "") if not i else "", **mas)
                de = x.value if isinstance(x, ast.Subscript) else x
                u = self.busca(de.id, f) if isinstance(de, ast.Name) and de.id not in tapadas else None
                if suya is not None and u is not None and i < len(suya.args.args) and suya.args.args[i].arg in self.de[suya] and que_es(u.valor)[0] != cabos.NUMERO:
                    self.refs.append((self.de[suya][suya.args.args[i].arg], u))
            for k in n.keywords:
                self.anda(k.value, f, **mas)
            return
        for h in ast.iter_child_nodes(n):
            self.anda(h, f, **mas)

    def da(self, t: Any, v: Any, f: Any, hondo: int) -> None:
        """t = v. La primera vez que se le da algo a una variable es con lo que empieza."""
        if isinstance(t, (ast.Tuple, ast.List)):
            vs = v.elts if isinstance(v, (ast.Tuple, ast.List)) and len(v.elts) == len(t.elts) else [None] * len(t.elts)
            for x, y in zip(t.elts, vs):
                self.da(x, y if y is not None else v if v is not None and _es_entrada(v) else None, f, hondo)
                u = self.busca(x.id, f) if isinstance(x, ast.Name) else None
                if u is not None and y is None and _llama(v) in ("popleft", "pop", "heappop"):      # d, u = heappop(q)
                    u.que = cabos.NUMERO
                if u is not None and y is None and v is not None and _es_entrada(v) and u.valor is v:
                    u.que = cabos.NUMERO if "int" in {z.id for z in ast.walk(v) if isinstance(z, ast.Name)} else cabos.TEXTO
        elif isinstance(t, ast.Name):
            u = self.busca(t.id, f)
            if u is not None and u.valor is None and not u.nace:
                u.valor, u.hondo, u.cin, u.linea = v if v is not None else ast.Constant(None), hondo, v is not None and _es_entrada(v), t.lineno
                u.nacio = self.camino
                for x in _lo_de_dentro(v)[:3]:                            # q = deque([1])
                    u.cambia.add(self.camino)
                    mete = x.elts if isinstance(x, ast.Tuple) else [x]
                    self.metidas = [tuple(map(_es_corto, mete)), *self.metidas][:4] if len(mete) < 3 and all(map(_es_corto, mete)) else self.metidas
            elif u is not None:
                u.hace.add("pone")
                u.crece, u.ultima = True, max(u.ultima, t.lineno)
                u.cambia.add(self.camino)
                u.cuenta = u.cuenta or not self.escrito
                u.valen.add(self.escrito)
        elif isinstance(t, ast.Starred):
            self.da(t.value, None, f, hondo)
        elif isinstance(t, ast.Attribute):
            self.anda(t.value, f)
        else:
            i = _indices_de(t)
            self.casillas = [i, *self.casillas][:4] if i else self.casillas
            self.anda(t, f, False, "pone")

    # ── Dónde cabe otra línea ─────────────────────────────────────────────────
    def bloque(self, de: Any, cuerpo: List[Any], f: Any, mueven: List[str], hondo: int, bucle: bool) -> None:
        cerca = [x for van in self.arriba[::-1] for x in van]
        if hondo:
            self.arriba.append([])
        for s in cuerpo:
            self.orden(s, f, mueven, hondo)
            v = s.value if isinstance(s, ast.Assign) and hondo else None
            if _llama(v.value if isinstance(v, ast.Subscript) else v) in ("heappop", "popleft", "pop") and s.end_lineno == s.lineno == self.p.linea_de(s):      # d, u = heappop(pq), y a lo mejor, if visto[u]: continue
                nums = [x.id for x in ast.walk(s.targets[0]) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)][:3]
                self.miradas += [(q, f, s.lineno, self.p.empieza[s.lineno] - 1, s.col_offset, "detras", "continue") for q in [*((x,) for x in nums), *([(nums[0], nums[1])] if len(nums) == 2 else [])]]
        if hondo:
            self.arriba.pop()
        if not isinstance(de, ast.Module) and cuerpo[0].lineno > de.lineno:
            self.crudos.append((de, cuerpo, f, list(mueven), bucle, self.camino, cerca, self.para))
            self.de_a_dos(cuerpo, f, hondo)

    def de_a_dos(self, cuerpo: List[Any], f: Any, hondo: int) -> None:
        """nx, ny = x + dx, y + dy; y detrás, a lo mejor, algún if …: continue. O a, b = raiz(a), raiz(b), y si a == b ya estaban juntos."""
        def nacen(s: Any) -> List[Tuple[str, Any]]:
            t = s.targets[0] if isinstance(s, ast.Assign) and len(s.targets) == 1 else None
            if isinstance(t, ast.Name):
                return [(t.id, s.value)]
            return [(x.id, v) for x, v in zip(t.elts, s.value.elts) if isinstance(x, ast.Name)] if isinstance(t, ast.Tuple) and isinstance(s.value, ast.Tuple) and len(t.elts) == len(s.value.elts) == 2 else []
        sale = "continue" if hondo else self.vuelve(f)
        col, empieza = cuerpo[0].col_offset, self.p.empieza
        for k, s in enumerate(cuerpo):
            van, sig = nacen(s), k + 1
            if len(van) == 1 and sig < len(cuerpo) and len(nacen(cuerpo[sig])) == 1:
                van, sig = van + nacen(cuerpo[sig]), sig + 1
            if len(van) != 2 or van[0][0] == van[1][0] or not sale:
                continue
            detras = cuerpo[sig - 1]
            if _llama(van[0][1]) and _llama(van[0][1]) == _llama(van[1][1]):
                otras = [x for x in cuerpo[sig:] if not isinstance(x, ast.If)][:1] + [x for x in cuerpo[-1:] if isinstance(x, ast.Return)]
                sitios = [(detras.end_lineno, empieza[detras.end_lineno] - 1, "detras")] + [(x.lineno, empieza[x.lineno - 1], "delante") for x in otras]
                if not isinstance(cuerpo[-1], ast.Return):
                    sitios.append((cuerpo[-1].end_lineno, empieza[cuerpo[-1].end_lineno] - 1, "detras"))
                self.iguales.append(((van[0][0], van[1][0]), f, col, list(dict.fromkeys(sitios)), sale))
            elif hondo and re.search(rf"\[\s*{van[0][0]}\s*\]\s*\[\s*{van[1][0]}\s*\]|{van[0][0]}\s*,\s*{van[1][0]}\b", "\n".join(map(self.p.texto, cuerpo[sig:]))):
                mirados = sig
                while mirados < len(cuerpo) and isinstance(cuerpo[mirados], ast.If) and isinstance(cuerpo[mirados].body[-1], ast.Continue):
                    mirados += 1
                for j in dict.fromkeys((sig, mirados)):
                    fin = cuerpo[j - 1].end_lineno
                    self.miradas.append(((van[0][0], van[1][0]), f, fin, empieza[fin] - 1, col, "detras", "continue"))

    def vuelve(self, f: Any) -> str:
        """Cómo se sale de esa función sin hacer nada. Si devuelve algo, con lo que devuelve cuando no."""
        vale = [x.value for x in ast.walk(f) if isinstance(x, ast.Return)] if isinstance(f, ast.FunctionDef) else []
        return "" if not isinstance(f, ast.FunctionDef) else "return" if all(x is None for x in vale) else "return False" if any(isinstance(x, ast.Constant) and type(x.value) is bool for x in vale) else "return 0"

    def orden(self, s: Any, f: Any, mueven: List[str], hondo: int) -> None:
        if isinstance(s, ast.FunctionDef):
            antes, self.camino, self.arriba, self.casillas, self.metidas = (self.camino, self.arriba, self.casillas, self.metidas), (_sitio(s),), [], [], []
            suyos = [a.arg for a in s.args.args if a.arg != "self"]
            if suyos and s.body[0].lineno > s.lineno:
                for q in (tuple(suyos[:2]), (suyos[0],)):
                    self.miradas.append((q, s, s.lineno, self.p.empieza[s.body[0].lineno - 1], s.body[0].col_offset, "entra", self.vuelve(s)))
            self.bloque(s, s.body, s, [], 0, False)
            self.camino, self.arriba, self.casillas, self.metidas = antes
            return None
        if isinstance(s, ast.ClassDef):
            for h in s.body:
                if isinstance(h, ast.FunctionDef) and h in self.de:
                    self.orden(h, f, [], 0)
            return None
        if isinstance(s, (ast.Assign, ast.AnnAssign)):
            ts = s.targets if isinstance(s, ast.Assign) else [s.target]
            if s.value is not None:
                if self.arriba:
                    self.arriba[-1] += [x.id for t in ts for x in ast.walk(t) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)]
                self.escrito = ast.unparse(s.value) if isinstance(s.value, ast.Constant) or _es_numero(s.value) else ""
                self.anda(s.value, f, menos=ts[0].id if len(ts) == 1 and isinstance(ts[0], ast.Name) else "")
                for t in ts:
                    self.da(t, s.value, f, hondo)
                    for de in [s.value.body, s.value.orelse] if isinstance(s.value, ast.IfExp) else [s.value]:
                        while isinstance(de, (ast.Subscript, ast.Attribute)):
                            de = de.value
                        a, b = (self.busca(x.id, f) if isinstance(x, ast.Name) else None for x in (t, de))
                        if a is not None and b is not None and a is not b:      # nodo = trie: lo que se le haga a nodo se le hace a trie
                            self.refs.append((a, b))
                self.escrito = ""
            return None
        if isinstance(s, ast.AugAssign):
            self.anda(s.value, f)
            suma = isinstance(s.op, ast.Add) or isinstance(s.op, ast.Sub) and (isinstance(s.target, ast.Name) or isinstance(s.value, ast.Constant) and s.value.value == 1)      # a[i] -= x puede ser dejarla en lo que sea
            self.entera = isinstance(s.target, ast.Name) and not isinstance(s.value, (ast.List, ast.ListComp)) and not (isinstance(s.value, ast.BinOp) and isinstance(s.value.left, ast.List))      # x += 1: es otro valor, y no algo que se le hace al que tenía. Con x += [1], sí
            self.anda(s.target, f, False, ("sube" if isinstance(s.op, ast.Add) else "baja") if suma else "pone")
            self.entera = False
            return None
        if isinstance(s, (ast.For, ast.While)):
            nuevas: List[str] = []
            if isinstance(s, ast.While):
                q = [s.test, *(s.test.left.args if isinstance(s.test, ast.Compare) and _llama(s.test.left) == "len" else []), *(s.test.args if _llama(s.test) == "len" else [])]
                self.colas.append((s, f, [x.id for x in q if isinstance(x, ast.Name)], list(mueven), self.camino, list(self.casillas), list(self.metidas)))
            self.camino = (*self.camino, _sitio(s))
            antes, self.para = self.para, ([x.id for x in ast.walk(s.test) if isinstance(x, ast.Name)], self.camino) if isinstance(s, ast.While) else ([], ())
            if isinstance(s, ast.For):
                self.anda(s.iter, f)
                for x in ast.walk(s.target):
                    if isinstance(x, ast.Name) and self.busca(x.id, f) is not None:
                        u = self.busca(x.id, f)
                        u.nace, u.que = True, _DENTRO.get(self.de_que(s.iter, f), cabos.NUMERO) if x is s.target else cabos.NUMERO      # type: ignore[union-attr]
                        nuevas += [x.id] if not x.id.startswith("_") else []
                    elif isinstance(x, ast.Subscript):
                        self.anda(x, f, False, "pone")
                suyos = [x.id for x in ast.walk(s.target) if isinstance(x, ast.Name)]
                if s.body[0].lineno > s.lineno:
                    en = self.p.empieza[s.body[0].lineno - 1]
                    self.miradas += [(q, f, s.lineno, en, s.body[0].col_offset, "vuelta", "continue") for q in ([(x,) for x in suyos[:3]] + ([(suyos[0], suyos[1])] if len(suyos) == 2 else []))]
            else:
                self.anda(s.test, f)
                cambian = {x.id for h in s.body for x in ast.walk(h) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
                nuevas = [x for x in dict.fromkeys(x.id for x in ast.walk(s.test) if isinstance(x, ast.Name)) if x in cambian]
            self.bloque(s, s.body, f, [*mueven, *nuevas[:3]], hondo + 1, True)
            self.camino, self.para = self.camino[:-1], antes
            for x in s.orelse:
                self.orden(x, f, mueven, hondo)
            return None
        if isinstance(s, ast.If):
            self.anda(s.test, f)
            self.bloque(s, s.body, f, mueven, hondo, False)
            if s.orelse:
                if len(s.orelse) == 1 and isinstance(s.orelse[0], ast.If):
                    self.orden(s.orelse[0], f, mueven, hondo)
                else:
                    self.bloque(s, s.orelse, f, mueven, hondo, False)
            return None
        if isinstance(s, ast.Expr):
            return self.anda(s.value, f, suelta=True)
        for h in ast.iter_child_nodes(s):
            if isinstance(h, ast.stmt):
                self.orden(h, f, mueven, hondo)
            else:
                self.anda(h, f)
        return None

    # ── Lo que se le cuenta a cabos.py ────────────────────────────────────────
    def de_que(self, v: Any, f: Any, hondo: int = 0) -> str:
        """Qué es lo que vale una expresión, hasta donde se puede saber."""
        if isinstance(v, ast.Name) and not v.id.isupper():
            u = self.busca(v.id, f)
            if u is not None and u.nace and not u.que:                    # un parámetro: por cómo se usa
                return cabos.LISTA if re.search(rf"\b{re.escape(v.id)}\[|\blen\({re.escape(v.id)}\)", self.p.codigo) else cabos.NUMERO
            return cabos.OTRA if u is None or hondo > 6 else u.que or self.de_que(u.valor, f, hondo + 1)
        if isinstance(v, ast.Subscript):
            que = self.de_que(v.value, f, hondo + 1)
            return que if isinstance(v.slice, ast.Slice) else _DENTRO.get(que, cabos.NUMERO)
        if isinstance(v, ast.IfExp):
            return self.de_que(v.body, f, hondo + 1)
        if isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.USub):
            return self.de_que(v.operand, f, hondo + 1)
        que = que_es(v)[0]
        if que == cabos.OTRA and isinstance(v, ast.BinOp):                # [0] + list(…) es una lista
            lados = {self.de_que(x, f, hondo + 1) for x in (v.left, v.right)}
            return next((x for x in (cabos.LISTA, cabos.TEXTO, cabos.TABLA, cabos.CUBOS) if x in lados), cabos.NUMERO)
        return que if que != cabos.OTRA or not isinstance(v, ast.Call) or not isinstance(v.func, ast.Name) or v.func.id not in self.funciones else cabos.NUMERO

    def cosa(self, x: str, u: _Uso, hondo: int = 0, aqui: Camino = (), para: Tuple[Sequence[str], Camino] = ((), ())) -> Cosa:
        """`hondo`: en cuántos bucles está quien pregunta, y cuáles son. `para`: lo que mira el último while, y cuál es."""
        clavada = x in para[0] and u.clavada(para[1])
        que, nada = que_es(u.valor)
        que = u.que or (self.de_que(u.valor, u.de) if u.valor is not None else que)
        if u.nace and not u.que:                                          # un parámetro: por cómo se usa
            que = cabos.LISTA if re.search(rf"\b{re.escape(x)}\[|\blen\({re.escape(x)}\)", self.p.codigo) else cabos.NUMERO
        if que in (cabos.CUBOS, cabos.VACIA) and re.search(rf"\bfor \(?\w+, \w+\)? in {re.escape(x)}\b", self.p.codigo):
            que = cabos.CUBOS_PARES if que == cabos.CUBOS else cabos.PARES
        if que == cabos.COLA and re.search(rf"\w+, \w+ = (?:heapq\.)?(?:heappop\({re.escape(x)}\)|{re.escape(x)}\.pop)", self.p.codigo):
            que = cabos.COLA_PARES
        if self.sigue and re.search(rf"\b{re.escape(x)}(?:{'|'.join(map(re.escape, [*self.sigue, *self.campos]))})\b", self.p.codigo) and que in (cabos.OTRA, cabos.NUMERO):
            return Cosa(x, cabos.PUNTERO, not u.nace and not u.hace and u.hondo < hondo, False, u.linea, "", " ".join(self.sigue), campos=tuple(self.campos), clavada=clavada)
        if que == cabos.LABERINTO:
            return Cosa(x, que, linea=u.linea, fija=u.lee and not u.hace & {"pone", "sube"})
        es_cola = que in (cabos.COLA, cabos.COLA_PARES) or que in (cabos.VACIA, cabos.PARES, cabos.LISTA, cabos.OTRA) and ("quita" in u.hace or re.search(rf"\bwhile {re.escape(x)}\b(?![\[.(])", self.p.codigo) is not None)
        bucle = u.quieta_dentro(aqui, es_cola) if que in DE_VARIAS or es_cola else 0
        if es_cola:                                                       # una lista de la que se va sacando
            que = {cabos.VACIA: cabos.COLA, cabos.LISTA: cabos.COLA, cabos.PARES: cabos.COLA_PARES}.get(que, que)
        if que == cabos.COLA and re.search(rf"\w+, \w+ = (?:heapq\.)?(?:heappop\({re.escape(x)}\)|{re.escape(x)}\.pop)", self.p.codigo):
            que = cabos.COLA_PARES
        valia = "" if u.valor is None else ast.unparse(u.valor) if que in (cabos.NUMERO, cabos.SI) else "False" if que in (cabos.SIES, cabos.TABLA_SIES) and "True" not in ast.unparse(u.valor) else "0" if que in (cabos.LISTA, cabos.TABLA) and nada and not _con_que(u.valor) else ""
        siempre = u.hace == {"pone"} and not u.cuenta and bool(valia) and u.valen == {valia}      # k = 0, y otra vez k = 0; usado[x] = False, y nunca es True
        nadie = (siempre or not u.hace & {"pone", "sube"} or que in (cabos.VACIA, cabos.PARES) and not u.crece) and (u.lee or bool(u.hace)) and not u.nace and not u.cin and u.valor is not None and not x.isupper()      # INF y MOD son para que no cambien
        vale = ast.unparse(u.valor) if nada and (que in (cabos.NUMERO, cabos.SI) or que == cabos.VACIA and isinstance(u.valor, ast.List) and u.valor.elts) else ""
        return Cosa(x, que, nadie and nada or bucle > 0, not u.lee and not u.cin and (bool(u.hace) or u.nace or u.valor is not None), u.linea, {cabos.OTRA: "", cabos.VACIA: cabos.LISTA, cabos.PARES: cabos.LISTA}.get(que, que), vale,
                    (nadie and not nada or u.nace and bool(para[0]) and u.lee) and not u.hace and que == cabos.NUMERO and u.hondo < hondo, u.lee and u.hace == {"sube"}, relleno=_con_que(u.valor), const=x.isupper(), clavada=clavada or x in para[0] and nadie and nada, leida=u.cin)

    def lo_que_hay(self) -> List[Cosa]:
        res = [self.cosa(x, u) for f in self.de for x, u in self.de[f].items() if not u.nace and not (u.cin and not u.lee) and not x.startswith("_")]
        res = [c for c in res if cabos.suelto(c) and not (c.muerta and c.que == cabos.OTRA)]
        for s, f, colas, _, camino, _, _ in self.colas:                   # se vacía, y dentro del bucle, donde se recorren los vecinos, no se mete nada
            for x, u in [(x, self.busca(x, f)) for x in colas] if isinstance(s.test, ast.Name) and any(isinstance(h, (ast.For, ast.While)) for h in ast.walk(s) if h is not s) else []:
                if u is not None and "quita" in u.hace and u.quieta_dentro((*camino, _sitio(s))) == _sitio(s) and u.ultima < s.lineno and all(c.nombre != x for c in res) and f"heappop({x})" not in self.p.codigo:
                    res.append(Cosa(x, cabos.COLA, vacio=s.lineno))
        return res + [Cosa(f.name, cabos.FUNCION, linea=f.lineno) for f in self.sin_llamar()]

    def sin_llamar(self) -> List[Any]:
        """Las funciones que no devuelven nada, y a las que no llama nadie. Si son muchas, es que se copiaron de algún sitio por si hacían falta."""
        usan = {(x.id, self.p.funcion_de(x)) for x in ast.walk(self.arbol) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load) and x.id in self.funciones}
        res = [f for f in self.arbol.body if isinstance(f, ast.FunctionDef) and not f.decorator_list and self.vuelve(f) == "return" and not any(isinstance(x, (ast.Yield, ast.YieldFrom)) for x in ast.walk(f))
               and all(de is f for x, de in usan if x == f.name)]
        return res if len(res) < 3 else []

    def metodos(self) -> Dict[str, List[Tuple[str, int]]]:
        """De cada variable que es un objeto, los métodos de su clase que no devuelven nada y a los que no llama nadie: ft.add(i, x). En una plantilla hay muchos así, y no dice nada."""
        llaman = {(x.attr, self.p.funcion_de(x)) for x in ast.walk(self.arbol) if isinstance(x, ast.Attribute)}
        res = [(s.name, f.name, len(f.args.args) - 1) for s in self.arbol.body if isinstance(s, ast.ClassDef) for f in s.body if isinstance(f, ast.FunctionDef) and not f.name.startswith("_") and not f.decorator_list and f.args.args
               and self.vuelve(f) == "return" and not any(isinstance(x, (ast.Yield, ast.YieldFrom)) for x in ast.walk(f)) and all(de is f for x, de in llaman if x == f.name)]
        es = {t.id: _llama(s.value) for s in ast.walk(self.arbol) if isinstance(s, ast.Assign) for t in s.targets if isinstance(t, ast.Name)}
        return {x: [(f"{x}.{f}", n) for de, f, n in res if de == clase] for x, clase in es.items() if any(de == clase for de, _, _ in res)} if 0 < len(res) < 3 else {}

    def visibles(self, f: Any, linea: int, hondo: int, aqui: Camino = (), para: Tuple[Sequence[str], Camino] = ((), ())) -> List[Cosa]:
        """Las que existen en esa línea de esa función. Un número de fuera, solo si lo ha pedido con global: sin eso, darle un valor sería estrenar otro."""
        res, de = {}, f                                                   # type: Dict[str, Cosa], Any
        while de is not None:
            for x, u in self.de[de].items():
                c = self.cosa(x, u, hondo, aqui, para)._replace(en=u.linea if de is f and not u.nace else 0)
                if x not in res and not x.startswith("_") and (de is not f or u.nace or u.linea < linea) and (de is f or x in self.globales[f] or c.que not in (cabos.NUMERO, cabos.SI, cabos.LETRA, cabos.TEXTO)):
                    res[x] = c
                elif x not in res and de is not f and not x.startswith("_") and c.que == cabos.NUMERO:
                    res[x] = c._replace(quieta=False, fija=False)         # se puede mirar, pero no cambiar
            de = self.fuera_de[de]
        return list(res.values())

    def sitios(self) -> Iterator[_Hueco]:
        p, sin_llamar, metodos = self.p, self.sin_llamar(), self.metodos()
        signo = "-" if re.search(r"heappush\(\w+,\s*\(?\s*-", p.codigo) else ""
        letras = [repr(x) for x in p.letras]
        restos = list(dict.fromkeys(n.right.id for n in ast.walk(self.arbol) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mod) and isinstance(n.right, ast.Name)))

        def ya(s: Sitio, linea: int) -> Sitio:
            """Con las que ya existen en esa línea."""
            return s._replace(hay=[c for c in s.hay if c.en < linea])
        for de, cuerpo, f, mueven, bucle, camino, cerca, para in self.crudos:
            hondo = len(camino) - 1
            ultima, col = cuerpo[-1], cuerpo[0].col_offset
            cosas = self.visibles(f, ultima.end_lineno + 1, hondo, camino, para)
            nombres = [x for h in cuerpo for x in ast.walk(h) if isinstance(x, ast.Name)]
            suyas = [x.id for x in nombres if isinstance(x.ctx, ast.Store)]
            entra = {x.id for h in cuerpo if isinstance(h, ast.Assign) and _es_entrada(h.value) for t in h.targets for x in ast.walk(t) if isinstance(x, ast.Name)}
            leidas = entra | (set(mueven[-3:]) if not entra or not mueven or not mueven[-1].startswith(("i", "_", "k")) else set())      # for i in range(m): a, b = …; la i no hace falta para nada
            sin_usar = leidas - {x.id for x in nombres if isinstance(x.ctx, ast.Load)} if bucle else set()      # a, b, w = …, y en este bucle no se usan: que en otro sí no quiere decir nada
            for x in [x for h in cuerpo for x in ast.walk(h) if isinstance(x, ast.Subscript) and isinstance(x.ctx, ast.Store)]:
                suyas += [p._indices(x, True).id] if isinstance(p._indices(x, True), ast.Name) else []      # entra[u] = reloj
            llama = [(g.name, len(g.args.args)) for g in sin_llamar if g is not f and g.end_lineno < cuerpo[0].lineno] + [x for c in cosas if c.en < cuerpo[0].lineno for x in metodos.get(c.nombre, [])]
            s = Sitio([c._replace(muerta=True) if c.nombre in sin_usar else c for c in cosas], mueven, suyas, self.recibe(f), letras, cerca, llama, signo=signo, restos=restos,
                      si=[x.id for x in ast.walk(de.test) if isinstance(x, ast.Name)] if isinstance(de, ast.If) and cuerpo is de.body else [])
            if isinstance(ultima, _SALEN):
                yield _Hueco(ya(s, ultima.lineno), ultima.lineno, p.empieza[ultima.lineno - 1], "delante", col)
            else:
                yield _Hueco(s, ultima.end_lineno, p.empieza[ultima.end_lineno] - 1, "detras", col)
            yield _Hueco(ya(s, cuerpo[0].lineno), de.lineno if bucle or de is f else cuerpo[0].lineno, p.empieza[cuerpo[0].lineno - 1], "vuelta" if bucle else "entra" if de is f else "delante", col)
            for x in [x for x in cuerpo if isinstance(f, ast.FunctionDef) and isinstance(x, ast.Expr) and _llama(x.value) == f.name][:3]:
                yield _Hueco(ya(s, x.lineno), x.lineno, p.empieza[x.lineno - 1], "delante", col)
            for x in cuerpo[1:]:
                yield _Hueco(ya(s, x.lineno), x.lineno, p.empieza[x.lineno - 1], "delante", col, True)
        for s, f, colas, mueven, camino, casillas, metidas in self.colas:      # while q: …, y antes no se mete nada, o no se apunta nada de lo que se ha metido
            usos = {x: u for x in colas for u in [self.busca(x, f)] if u is not None and u.hace & {"quita"}}
            dentro = (*camino, _sitio(s))
            vacias = [x for x, u in usos.items() if u.cambia and all(c[:len(dentro)] == dentro for c in u.cambia)]
            if vacias or metidas and usos:
                yield _Hueco(ya(Sitio(self.visibles(f, s.lineno, len(camino) - 1, camino), mueven, [], self.recibe(f), vacias=vacias, casillas=casillas, metidas=metidas if usos else []), s.lineno), s.lineno, p.empieza[s.lineno - 1], "delante", s.col_offset)
        for g in sin_llamar:                                              # def main(): …, y nadie llama a main()
            for x in [x for x in self.arbol.body if x.lineno > g.end_lineno and x.lineno == p.linea_de(x)] if len(g.args.args) < 3 else []:
                yield _Hueco(Sitio(self.visibles(self.arbol, x.lineno, 0), [], [], llama=[(g.name, len(g.args.args))]), x.lineno, p.empieza[x.lineno - 1], "delante", 0)
            fin = self.arbol.body[-1].end_lineno
            yield _Hueco(Sitio(self.visibles(self.arbol, fin + 1, 0), [], [], llama=[(g.name, len(g.args.args))]), fin, p.empieza[fin] - 1, "detras", 0)

    @staticmethod
    def recibe(f: Any) -> List[str]:
        return [a.arg for a in f.args.args if a.arg != "self"] if isinstance(f, ast.FunctionDef) else []

    # ── Y otras líneas que faltan a menudo ────────────────────────────────────
    def limites(self, hay: Sequence[Cosa]) -> List[Tuple[str, str]]:
        """Cuánto mide la tabla: lo primero que se lee, o lo que diga ella."""
        nums = {c.nombre for c in hay if c.que == cabos.NUMERO}
        for s in ast.walk(self.arbol):
            if isinstance(s, ast.Assign) and _es_entrada(s.value) and isinstance(s.targets[0], (ast.Tuple, ast.Name)):
                xs = [x.id for x in ast.walk(s.targets[0]) if isinstance(x, ast.Name)][:2]
                if set(xs) <= nums:
                    return [(xs[0], xs[-1]), (xs[-1], xs[0])][:len(xs)]
        return [(f"len({c.nombre})", f"len({c.nombre}[0])") for c in hay if c.que in (cabos.LABERINTO, cabos.TEXTOS, cabos.TABLA)][:1]

    def otras(self) -> None:
        """La guarda de una casilla, la hermana de una orden y darle la vuelta a un camino."""
        p = self.p

        def pon(fase: int, linea: int, en: int, col: int, donde: str, t: str) -> None:
            p.van.append(Retoque(fase, linea, en, en, f"\n{' ' * col}{t}" if donde == "detras" else f"{' ' * col}{t}\n", t, donde))
        for quien, f, linea, en, col, donde, si_no in self.miradas:
            cosas = [c for c in self.visibles(f, linea + 1, 1) if c.en <= linea]
            for c in cabos.guardas(quien, Sitio(cosas, [], [], letras=[repr(x) for x in p.letras]), self.limites(cosas), " or ", "{1} in {0}"):
                if si_no in ("continue", "return") or len(quien) == 2:
                    pon(2 if " or " in c and " != '" in c else 1, linea, en, col, donde, f"if {c}: {si_no}")
        for (a, b), f, col, sitios, si_no in self.iguales:
            linea, en, donde = sitios[0]
            pon(1, linea, en, col, donde, f"if {a} == {b}: {si_no}")
            suyas = list(dict.fromkeys(re.findall(r"\b(self\.\w+)\[", p.codigo))) if self.recibe(f) else []
            for x in [*suyas, *(c.nombre for c in self.visibles(f, linea + 1, 1) if c.que == cabos.LISTA)][:4]:
                for t in (f"{x}[{a}] = {b}", f"{x}[{b}] = {a}", f"{x}[{a}] += {x}[{b}]", f"{x}[{b}] += {x}[{a}]"):
                    if t.replace(" ", "") not in p.seguido:
                        for linea, en, donde in sitios:
                            pon(1, linea, en, col, donde, t)
        for s in ast.walk(self.arbol):
            bloques = [b for b in (getattr(s, "body", None), getattr(s, "orelse", None)) if isinstance(b, list)]
            for x in [x for b in bloques for x in b if isinstance(x, (ast.Assign, ast.AugAssign, ast.Expr)) and x.lineno == x.end_lineno and x.lineno == p.linea_de(x)]:
                t = p.texto(x)
                if len(t) < 100 and not _es_entrada(x) and not re.match(r"print\b|import\b", t) and not isinstance(getattr(x, "value", None), ast.Constant) and p.empieza[x.lineno] - 1 == p.de(x)[1]:
                    for c in cabos.hermanas(t, [c for c in self.visibles(p.funcion_de(x) or self.arbol, x.lineno, 1) if c.en < x.lineno]):
                        if c.replace(" ", "") not in p.seguido:
                            pon(1, x.lineno, p.empieza[x.lineno] - 1, x.col_offset, "detras", c)
            if isinstance(s, ast.While):                                  # while v != 1: camino.append(v); v = padre[v], y sale al revés
                for x in dict.fromkeys(re.findall(r"\b(\w+)(?:\.append\(|\s*\+=\s*)", p.texto(s))):
                    que = next((c.que for c in self.visibles(p.funcion_de(s) or self.arbol, s.lineno, 1) if c.nombre == x), "")
                    if que in (cabos.VACIA, cabos.PARES, cabos.TEXTO) and not re.search(rf"\b{x}\.reverse\(|\breversed\({x}\b|\b{x}\[::-1\]", p.codigo):
                        pon(1, s.end_lineno, p.empieza[s.end_lineno] - 1, s.col_offset, "detras", f"{x} = {x}[::-1]" if que == cabos.TEXTO else f"{x}.reverse()")


def escribe(o: Orden, cosas: Sequence[Cosa], codigo: str) -> str:
    como, a, b = o
    a = re.sub(r"\[(\w+) - ('.')\]", r"[ord(\1) - ord(\2)]", a)
    if como == "+=" and (m := re.fullmatch(r"(\w+)\[(.+)\]", a)) and re.search(rf"\b{m[1]}\s*=\s*(?:\{{(?:\s*\}}|[^{{}}]*:)|dict\()", codigo):      # en un dict, la primera vez no hay nada a lo que sumar
        return f"{a} = {m[1]}.get({m[2]}, 0) + {b}"
    b = {"sí": "True", "no": "False"}.get(b, b.replace(" / ", " // "))
    if como == "llama":
        return f"{a}({b})"
    if como == "resta":
        xs = a.split(", ")
        return f"{a} = {', '.join(f'{x} - 1' for x in xs)}" if len(xs) > 1 else f"{a} -= 1"
    if como == "gira":
        return f"{a}.append({a}.popleft())" if f"{a}.popleft()" in codigo else ""
    if como == "saca":
        m = re.search(rf"\b(heapq\.)?heappop\({re.escape(a)}\)", codigo)
        return f"{m[1] or ''}heappop({a})" if m else f"{a}.pop()" if not b else f"{a}.popleft()" if re.search(rf"\b{re.escape(a)}\s*=\s*(?:collections\.)?deque\(", codigo) else f"{a}.pop(0)"
    if como in ("max", "min"):
        return f"{a} = {como}({a}, {b})"
    if como == "sigue":
        return f"{a} = max({b}, {a} + {b})"
    if como != "mete":
        return f"{a} {'//=' if como == '/=' else como} {b}"
    b = (f"[{b}]" if re.search(rf"\b{re.escape(a)}\[[^\]]+\]\[[^\]]+\]\s*[-+]?=[^=]", codigo) else f"({b})") if ", " in b else b      # si luego cambia una de las dos, es una lista
    c = next((c for c in cosas if c.nombre == a.split("[")[0]), None)
    m = re.search(rf"\b(heapq\.)?heappop\({re.escape(a)}\)", codigo)
    return f"{m[1] or ''}heappush({a}, {b})" if m else f"{a}.{'add' if c is not None and c.que == cabos.CONJUNTO else 'append'}({b})"


def pon(p: Any, tope: int = 700) -> List[Cosa]:
    """Pone delante de los cambios de `p` las líneas que podrían faltar por los cabos que quedan sueltos, y detrás, otras que faltan a menudo. Devuelve los cabos."""
    m, los_demas = _Mira(p), p.van
    van: List[Retoque] = []
    ultimas: List[Tuple[int, Retoque]] = []                               # y si nada sirve, entre dos líneas (antes[c] = total, y detrás cambia total), y lo que se hace en otro sitio y ahí no
    vistas: Set[Tuple[int, int, str]] = set()
    orden: Dict[int, Tuple[int, int, int]] = {}                           # de más a menos probable, y de cada sitio, primero los primeros
    for h in sorted(m.sitios(), key=lambda h: (-len(h.sitio.mueven), h.en)):
        for k, (fase, lejos, o) in enumerate(cabos.ordenes(h.sitio)):
            t = escribe(o, h.sitio.hay, p.codigo)
            if h.medio and fase == 1 and lejos < 2 and h.sitio.mueven and (h.en, h.sangria, t) not in vistas and any(c.quieta and c.nombre == o[1].split("[")[0] for c in h.sitio.hay):
                ultimas.append((0, Retoque(cabos.ULTIMA, h.linea, h.en, h.en, f"{' ' * h.sangria}{t}\n", t, h.donde)))
            if (h.en, h.sangria, t) in vistas or h.medio and fase and (o[0] != "-=" or lejos):
                continue
            vistas.add((h.en, h.sangria, t))                              # al acabar un bloque acaba también el de fuera: solo cambia la sangría
            sangria = " " * h.sangria
            orden[len(van)] = fase, lejos, k
            van.append(Retoque(fase, h.linea, h.en, h.en, f"\n{sangria}{t}" if h.donde == "detras" else f"{sangria}{t}\n", t, h.donde))
        for t in [escribe(o, h.sitio.hay, p.codigo) for o in cabos.por_si_acaso(h.sitio)]:
            if t and (h.en, h.sangria, t) not in vistas:
                vistas.add((h.en, h.sangria, t))
                ultimas.append((1 + h.medio, Retoque(cabos.ULTIMA, h.linea, h.en, h.en, f"\n{' ' * h.sangria}{t}" if h.donde == "detras" else f"{' ' * h.sangria}{t}\n", t, h.donde)))
    p.van = [van[k] for k in sorted(orden, key=lambda k: orden[k])[:tope]] + [x for _, x in sorted(ultimas, key=lambda q: q[0])[:400]] + los_demas
    m.otras()
    return m.lo_que_hay()
