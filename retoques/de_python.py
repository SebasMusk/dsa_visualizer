"""retoques/de_python.py — los cambios pequeños que se prueban en un programa de Python, uno a uno."""
from __future__ import annotations

import ast
import re
from typing import Any, Dict, List, Optional, Set, Tuple

from . import Corre, Retoque

_COMPARA = {ast.Lt: ("<", ["<=", ">"]), ast.LtE: ("<=", ["<", ">="]), ast.Gt: (">", [">=", "<"]), ast.GtE: (">=", [">", "<="]), ast.Eq: ("==", ["!="]), ast.NotEq: ("!=", ["=="]),
            ast.In: ("in", ["not in"]), ast.NotIn: ("not in", ["in"])}
_CUENTAS = {ast.Add: ("+", ["-"]), ast.Sub: ("-", ["+"]), ast.Mult: ("*", ["+"]), ast.FloorDiv: ("//", ["/", "%"]), ast.Div: ("/", ["//"]), ast.Mod: ("%", ["//"])}
# Una función o un método por otro que se le parece
_PARECIDAS = {"min": ["max"], "max": ["min"], "any": ["all"], "all": ["any"], "bisect_left": ["bisect_right"], "bisect_right": ["bisect_left"], "bisect": ["bisect_left"], "popleft": ["pop"], "append": ["appendleft"],
              "appendleft": ["append"], "ceil": ["floor"], "floor": ["ceil"], "nsmallest": ["nlargest"], "nlargest": ["nsmallest"], "find": ["rfind"], "lower": ["upper"], "union": ["intersection"]}
_SUELTAS = (ast.Name, ast.Constant, ast.Call, ast.Subscript, ast.Attribute)


class _Programa:
    def __init__(self, codigo: str) -> None:
        self.codigo, self.arbol = codigo, ast.parse(codigo)
        self.lineas = codigo.split("\n")
        self.empieza = [0]
        for x in self.lineas:
            self.empieza.append(self.empieza[-1] + len(x) + 1)
        self.van: List[Retoque] = []
        self.letras = sorted({n.value for n in ast.walk(self.arbol) if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) == 1 and n.value.strip()})[:6]
        self.padre: Dict[ast.AST, ast.AST] = {h: n for n in ast.walk(self.arbol) for h in ast.iter_child_nodes(n)}

    def letra(self, linea: int, col: int) -> int:
        """`col` cuenta bytes."""
        x = self.lineas[linea - 1]
        return self.empieza[linea - 1] + (col if x.isascii() else len(x.encode()[:col].decode(errors="ignore")))

    def de(self, n: Any) -> Tuple[int, int]:
        return self.letra(n.lineno, n.col_offset), self.letra(n.end_lineno, n.end_col_offset)

    def texto(self, n: Any) -> str:
        a, b = self.de(n)
        return self.codigo[a:b]

    def pon(self, fase: int, n: Any, *nuevos: str) -> None:
        a, b = self.de(n)
        self.van += [Retoque(fase, n.lineno, a, b, x) for x in nuevos if x != self.codigo[a:b]]

    def entre(self, fase: int, a: Any, b: Any, signo: str, nuevos: List[str]) -> None:
        """El signo que hay entre dos cosas."""
        ini, fin = self.de(a)[1], self.de(b)[0]
        m = re.search(r"\s+".join(map(re.escape, signo.split())) if signo[0].isalpha() else re.escape(signo), self.codigo[ini:fin])
        if m:
            linea = self.codigo.count("\n", 0, ini + m.start()) + 1
            self.van += [Retoque(fase, linea, ini + m.start(), ini + m.end(), x) for x in nuevos]

    def mas(self, n: Any) -> str:
        """Lo que hay que escribir para sumarle algo."""
        return self.texto(n) if isinstance(n, _SUELTAS) or isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult)) else f"({self.texto(n)})"

    def uno_mas_o_menos(self, fase: int, n: Any) -> None:
        if isinstance(n, ast.Constant) or isinstance(n, ast.UnaryOp) and isinstance(n.operand, ast.Constant) or not isinstance(n, ast.expr) or isinstance(n, (ast.Slice, ast.Tuple)):
            return                                                        # los números van por su cuenta
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)) and isinstance(n.right, ast.Constant) and n.right.value == 1:
            return self.pon(fase, n, self.texto(n.left), self.texto(n.left) + (" - 1" if isinstance(n.op, ast.Add) else " + 1"))
        self.pon(fase, n, self.mas(n) + " + 1", self.mas(n) + " - 1")

    # ── De qué se compone una línea ───────────────────────────────────────────
    def expresiones(self) -> None:
        nombres = self._parientes()
        for n in ast.walk(self.arbol):
            if isinstance(n, ast.Compare):
                for x, op, y in zip([n.left, *n.comparators], n.ops, n.comparators):
                    if type(op) in _COMPARA:
                        self.entre(0, x, y, *_COMPARA[type(op)])
            elif isinstance(n, ast.BinOp) and type(n.op) in _CUENTAS:
                texto = any(isinstance(x, (ast.List, ast.JoinedStr)) or isinstance(x, ast.Constant) and isinstance(x.value, str) for x in (n.left, n.right))
                if not texto:
                    signo, otros = _CUENTAS[type(n.op)]
                    self.entre(0 if signo in "+-" else 1, n.left, n.right, signo, otros)
                    if signo == "-" and not isinstance(n.right, ast.Constant):
                        self.pon(1, n, f"{self.mas(n.right)} - {self.mas(n.left)}", f"abs({self.texto(n)})")
                    if signo == "//":
                        self.pon(1, n, f"-(-{self.mas(n.left)} // {self.mas(n.right)})")
            elif isinstance(n, ast.BoolOp):
                for x, y in zip(n.values, n.values[1:]):
                    self.entre(0, x, y, "and" if isinstance(n.op, ast.And) else "or", ["or" if isinstance(n.op, ast.And) else "and"])
                if len(n.values) == 2:                                    # de dos condiciones, sobra una
                    self.pon(1, n, *map(self.texto, n.values))
            elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                self.pon(0, n, self.texto(n.operand))
            elif isinstance(n, ast.Constant) and type(n.value) is int:
                self.un_numero(n)
            elif isinstance(n, ast.Constant) and type(n.value) is bool:
                self.pon(0, n, str(not n.value))
            elif isinstance(n, ast.Constant) and n.value in self.letras and isinstance(self.padre.get(n), ast.Compare):
                self.pon(1, n, *(repr(x) for x in self.letras if x != n.value))
            elif isinstance(n, ast.Subscript):
                self.una_casilla(n)
            elif isinstance(n, ast.Call):
                self.una_llamada(n)
            elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in nombres:
                self.pon(1, n, *nombres[n.id])
            if isinstance(n, (ast.If, ast.While, ast.IfExp)) and not isinstance(n.test, (ast.Compare, ast.Constant)) and not (isinstance(n.test, ast.UnaryOp) and isinstance(n.test.op, ast.Not)):
                self.pon(1, n.test, f"not ({self.texto(n.test)})")

    def un_numero(self, n: Any) -> None:
        p, v = self.padre.get(n), n.value
        if abs(v) > 100 or isinstance(p, ast.UnaryOp) and isinstance(p.op, ast.USub) and v != 1:
            return
        self.pon(0, n, str(v + 1), str(v - 1) if v or not isinstance(p, (ast.UnaryOp, ast.BinOp)) else "0")
        if isinstance(p, ast.Assign) and p.value is n and v in (0, 1, -1) or isinstance(p, ast.List) and len(p.elts) == 1 and v == 0:      # mejor = 0, y no llega ninguno mayor
            self.pon(0, n, 'float("inf")', '-float("inf")')

    def una_casilla(self, n: Any) -> None:
        i = n.slice.value if type(n.slice).__name__ == "Index" else n.slice      # hasta Python 3.8
        if isinstance(i, ast.Slice):
            for x in (i.lower, i.upper):
                if x is not None:
                    self.uno_mas_o_menos(0, x)
        elif not isinstance(i, ast.Tuple) and not (isinstance(i, ast.Constant) and isinstance(i.value, str)):
            self.uno_mas_o_menos(0, i)
        if isinstance(n.value, ast.Subscript) and not isinstance(i, ast.Slice):
            j = n.value.slice.value if type(n.value.slice).__name__ == "Index" else n.value.slice
            if isinstance(j, ast.expr) and not isinstance(j, ast.Slice) and self.texto(i) != self.texto(j):
                self.pon(1, n, f"{self.texto(n.value.value)}[{self.texto(i)}][{self.texto(j)}]")

    def una_llamada(self, n: Any) -> None:
        f = n.func.id if isinstance(n.func, ast.Name) else n.func.attr if isinstance(n.func, ast.Attribute) else ""
        a, b = self.de(n.func)
        for x in _PARECIDAS.get(f, []):
            self.van.append(Retoque(0, n.func.end_lineno, b - len(f), b, x))
        if f == "range":
            for x in n.args:
                self.uno_mas_o_menos(0, x)
        if f in ("sorted", "sort"):
            al_reves = next((k for k in n.keywords if k.arg == "reverse"), None)
            fin = self.de(n)[1]
            if al_reves is None:
                self.van.append(Retoque(0, n.end_lineno, fin - 1, fin - 1, (", " if n.args or n.keywords else "") + "reverse=True"))
            elif isinstance(al_reves.value, ast.Constant):
                self.pon(0, al_reves.value, str(not al_reves.value.value))
        if f == "print":                                                  # contando desde 0, y se pedía desde 1
            for x in n.args:
                if isinstance(x, (ast.Name, ast.BinOp, ast.Call, ast.Subscript)) and self.texto(x)[-1:] != '"':
                    self.uno_mas_o_menos(1, x)
        if f == "pop" and not n.args:
            self.van.append(Retoque(0, n.end_lineno, self.de(n)[1] - 1, self.de(n)[1] - 1, "0"))
        elif f == "pop" and len(n.args) == 1 and isinstance(n.args[0], ast.Constant) and n.args[0].value == 0:
            self.pon(0, n.args[0], "")
        if len(n.args) == 2 and not n.keywords and f not in ("max", "min") and self.texto(n.args[0]) != self.texto(n.args[1]) and not any(isinstance(x, ast.Starred) for x in n.args):
            (a, b), (c, d) = map(self.de, n.args)
            self.van.append(Retoque(1, n.args[0].lineno, a, d, self.codigo[c:d] + self.codigo[b:c] + self.codigo[a:b]))

    def _parientes(self) -> Dict[str, List[str]]:
        """Con qué otra se puede haber confundido cada variable: las que mueven los bucles, las que recibe la misma función y las que se leen o se declaran juntas."""
        grupos: List[Set[str]] = []
        for f in [self.arbol, *(n for n in ast.walk(self.arbol) if isinstance(n, (ast.FunctionDef, ast.Lambda)))]:
            if not isinstance(f, ast.Module):
                grupos.append({a.arg for a in f.args.args} - {"self"})
            grupos.append({x.id for n in ast.walk(f) if isinstance(n, (ast.For, ast.comprehension)) for x in ast.walk(n.target) if isinstance(x, ast.Name)})
        for n in ast.walk(self.arbol):
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple):
                grupos.append({x.id for x in n.targets[0].elts if isinstance(x, ast.Name)})
        res: Dict[str, List[str]] = {}
        for g in grupos:
            for x in g:
                res[x] = sorted({*res.get(x, []), *g} - {x})
        return {x: ys[:5] for x, ys in res.items() if ys}

    # ── Las líneas enteras ────────────────────────────────────────────────────
    def ordenes(self) -> None:
        mod = next((n.targets[0].id for n in ast.walk(self.arbol) if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and re.search(r"10\s*\*\*\s*9\s*\+\s*7|1000000007|998244353", self.texto(n.value))), "")
        for n in ast.walk(self.arbol):
            for c in ("body", "orelse", "finalbody"):
                bloque = getattr(n, c, None)
                if isinstance(bloque, list) and bloque and isinstance(bloque[0], ast.stmt):
                    self.un_bloque(n, bloque)
            if isinstance(n, ast.AugAssign) and isinstance(n.op, (ast.Add, ast.Sub)):
                self.entre(0, n.target, n.value, "+=" if isinstance(n.op, ast.Add) else "-=", ["-=" if isinstance(n.op, ast.Add) else "+=", "="])
            elif isinstance(n, ast.Assign) and len(n.targets) == 1:
                d, v = n.targets[0], n.value
                if isinstance(d, ast.Tuple) and len(d.elts) == 2 and isinstance(v, ast.Call):      # n, m = map(int, input().split())
                    self.pon(0, d, f"{self.texto(d.elts[1])}, {self.texto(d.elts[0])}")
                if isinstance(d, (ast.Name, ast.Subscript, ast.Attribute)) and not isinstance(v, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.Tuple)):
                    x, y = self.texto(d), self.texto(v)
                    dentro = not isinstance(self.padre.get(n), ast.Module)
                    self.pon(1, n, *([f"{x} += {y}", f"{x} = max({x}, {y})", f"{x} = min({x}, {y})"] if dentro and not isinstance(v, ast.Constant) and x not in y else []))
                    if mod and mod not in y and isinstance(v, (ast.BinOp, ast.Call)):
                        self.pon(1, v, f"({y}) % {mod}")
            elif isinstance(n, ast.Return) and mod and n.value is not None and mod not in self.texto(n.value) and isinstance(n.value, ast.BinOp):
                self.pon(1, n.value, f"({self.texto(n.value)}) % {mod}")

    def un_bloque(self, n: Any, bloque: List[Any]) -> None:
        dentro = isinstance(n, (ast.For, ast.While, ast.If)) and bloque[0].lineno > n.lineno
        for k, s in enumerate(bloque):
            if isinstance(s, (ast.Break, ast.Continue)):
                self.pon(0, s, "continue" if isinstance(s, ast.Break) else "break", "pass")
            elif isinstance(s, (ast.Expr, ast.AugAssign, ast.Assign)) and not isinstance(getattr(s, "value", None), ast.Constant):
                self.pon(1 if not isinstance(s, ast.Assign) else 2, s, "pass")
            if s.lineno == s.end_lineno and s.lineno > 1 and k and bloque[k - 1].end_lineno == s.lineno - 1 and bloque[k - 1].lineno == bloque[k - 1].end_lineno and isinstance(s, (ast.Expr, ast.AugAssign, ast.Assign)) \
                    and isinstance(bloque[k - 1], (ast.Expr, ast.AugAssign, ast.Assign)):      # las dos líneas, al revés
                a, b = self.empieza[s.lineno - 2], self.empieza[s.lineno] - 1
                self.van.append(Retoque(1, s.lineno - 1, a, b, self.lineas[s.lineno - 1] + "\n" + self.lineas[s.lineno - 2]))
            if isinstance(s, (ast.For, ast.While, ast.If)) and s.body[0].lineno > s.lineno and k + 1 < len(bloque) and not s.orelse:      # la de detrás tenía que ir dentro
                self.muda(bloque[k + 1], s.body[0].col_offset - s.col_offset)
            if isinstance(s, (ast.For, ast.While)) and s.body[0].lineno > s.lineno:      # lo que se prepara delante, en cada vuelta
                for de_antes in bloque[max(0, k - 3):k]:
                    if isinstance(de_antes, ast.Assign) and de_antes.lineno == de_antes.end_lineno and not isinstance(de_antes.value, ast.Call):
                        i = self.empieza[s.body[0].lineno - 1]
                        self.van.append(Retoque(1, s.lineno, i, i, " " * s.body[0].col_offset + self.texto(de_antes) + "\n", self.texto(de_antes), "vuelta"))
        en_un_bucle, p = False, self.padre.get(n)
        while p is not None and not isinstance(p, (ast.FunctionDef, ast.Lambda)):
            en_un_bucle, p = en_un_bucle or isinstance(p, (ast.For, ast.While)), self.padre.get(p)
        ultima = bloque[-1]
        if isinstance(n, ast.If) and en_un_bucle and ultima.lineno > n.lineno and not isinstance(ultima, (ast.Break, ast.Continue, ast.Return, ast.Raise, ast.If, ast.For, ast.While)):      # y con el primero bastaba
            i = self.empieza[ultima.end_lineno] - 1
            self.van.append(Retoque(1, ultima.end_lineno, i, i, "\n" + " " * ultima.col_offset + "break", "break", "detras"))
        if isinstance(n, (ast.Module, ast.FunctionDef)):
            self.sin_ordenar(bloque)
        if dentro and len(bloque) > 1:
            self.muda(bloque[-1], n.col_offset - bloque[-1].col_offset)      # y la última, fuera

    def sin_ordenar(self, bloque: List[Any]) -> None:
        """Una lista que se recorre sin haberla ordenado."""
        listas = {t.id for s in bloque if isinstance(s, ast.Assign) for t in s.targets if isinstance(t, ast.Name) and isinstance(s.value, (ast.List, ast.ListComp, ast.Call, ast.BinOp))}
        for s in bloque:
            if isinstance(s, (ast.For, ast.While)):
                for x in sorted({n.id for n in ast.walk(s) if isinstance(n, ast.Name) and n.id in listas})[:4]:
                    i, sangria = self.empieza[s.lineno - 1], " " * s.col_offset
                    self.van += [Retoque(1, s.lineno, i, i, f"{sangria}{x}.sort({c})\n", f"{x}.sort({c})", "delante") for c in ("", "reverse=True")]

    def muda(self, s: Any, cuanto: int) -> None:
        """Con más sangría, o con menos."""
        ls = self.lineas[s.lineno - 1:s.end_lineno]
        if any(x.strip() and (x[:-cuanto].strip() if cuanto < 0 else "") for x in ls) and cuanto < 0 and any(x[:-cuanto].strip() for x in ls if x.strip()):
            return
        nuevas = [x if not x.strip() else " " * cuanto + x if cuanto > 0 else x[-cuanto:] for x in ls]
        self.van.append(Retoque(0, s.lineno, self.empieza[s.lineno - 1], self.empieza[s.end_lineno] - 1, "\n".join(nuevas)))

    # ── Lo que falta mirar al empezar cada vuelta ─────────────────────────────
    def guardas(self) -> None:
        """for i …: for j …: cuantas += 1. A lo mejor solo tocaba en algunas: if g[i][j] != "." : continue."""
        listas: Dict[str, int] = {}                                       # cuántos índices lleva cada una
        for n in ast.walk(self.arbol):
            if isinstance(n, ast.Subscript):
                x = self.texto(self._indices(n, True))
                listas[x] = max(listas.get(x, 0), len(self._indices(n)))
        for n in ast.walk(self.arbol):
            if not isinstance(n, ast.For) or n.body[0].lineno == n.lineno or any(isinstance(x, ast.For) for x in n.body):
                continue
            mueven, p = [], n
            while isinstance(p, ast.For):
                mueven.insert(0, [x.id for x in ast.walk(p.target) if isinstance(x, ast.Name)])
                p = self.padre.get(p)                                     # type: ignore[assignment]
            for x, cuantos in sorted(listas.items()):
                if not re.fullmatch(r"[\w.]+", x) or cuantos > len(mueven) or cuantos > 2:
                    continue
                for v in mueven[-1] if cuantos == 1 else mueven[-1][:1]:
                    e = f"{x}[{v}]" if cuantos == 1 else f"{x}[{mueven[-2][0]}][{v}]"
                    i, sangria = self.empieza[n.body[0].lineno - 1], " " * n.body[0].col_offset
                    for c in [e, f"not {e}", *(f"{e} {s} {t!r}" for t in self.letras for s in ("!=", "=="))]:
                        self.van.append(Retoque(2, n.lineno, i, i, f"{sangria}if {c}: continue\n", f"if {c}: continue", "vuelta"))

    def _indices(self, n: Any, base: bool = False) -> Any:
        res = []
        while isinstance(n, ast.Subscript):
            res.append(n.slice)
            n = n.value
        return n if base else res


def cambios(codigo: str) -> List[Retoque]:
    p = _Programa(codigo)
    p.expresiones()
    p.ordenes()
    p.guardas()
    vistos: Set[Tuple[int, int, str]] = set()
    res = [r for r in p.van if (r[2:] not in vistos and not vistos.add(r[2:]))]      # type: ignore[func-returns-value]
    return sorted(res, key=lambda r: r.fase)


def prepara(codigo: str, _: str = "") -> Tuple[List[Retoque], Corre]:
    from traza import NoCompila, corre
    try:
        todos = cambios(codigo)
    except SyntaxError:
        corre(codigo, "")                                                 # lanza NoCompila, con lo que le pasa
        raise
    tarda = [0.0]                                                         # el programa, con la entrada que más: si con un cambio tarda mucho más, es que ya no acaba

    def hace(k: Optional[int], entrada: str) -> Dict[str, Any]:
        try:
            r = corre(codigo if k is None else todos[k].en(codigo), entrada, 1.0 if k is None else min(max(20 * max(tarda) / 1000, .05), 1.0))
        except NoCompila:
            return {"salida": "", "error": {"tipo": "SyntaxError"}}
        if k is None:
            tarda.append(r["ms"] or 0)
        return r
    return todos, hace
