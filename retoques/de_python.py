"""retoques/de_python.py — los cambios pequeños que se prueban en un programa de Python, uno a uno."""
from __future__ import annotations

import ast
import re
from typing import Any, Dict, List, Optional, Set, Tuple

from vistas.hechos import sin_fallar

from . import Corre, Retoque, cabos, cabos_python, letras_de

_COMPARA = {ast.Lt: ("<", ["<=", ">"]), ast.LtE: ("<=", ["<", ">="]), ast.Gt: (">", [">=", "<"]), ast.GtE: (">=", [">", "<="]), ast.Eq: ("==", ["!=", "<=", ">="]), ast.NotEq: ("!=", ["=="]),
            ast.In: ("in", ["not in"]), ast.NotIn: ("not in", ["in"])}
_CUENTAS = {ast.Add: ("+", ["-"]), ast.Sub: ("-", ["+"]), ast.Mult: ("*", ["+"]), ast.FloorDiv: ("//", ["/", "%"]), ast.Div: ("/", ["//"]), ast.Mod: ("%", ["//"])}
# Una función o un método por otro que se le parece
_PARECIDAS = {"min": ["max"], "max": ["min"], "any": ["all"], "all": ["any"], "bisect_left": ["bisect_right"], "bisect_right": ["bisect_left"], "bisect": ["bisect_left"], "popleft": ["pop"], "append": ["appendleft"],
              "appendleft": ["append"], "ceil": ["floor"], "floor": ["ceil"], "nsmallest": ["nlargest"], "nlargest": ["nsmallest"], "find": ["rfind"], "lower": ["upper"], "union": ["intersection"]}
_SUELTAS = (ast.Name, ast.Constant, ast.Call, ast.Subscript, ast.Attribute)
_MAS, _POR = (ast.Add, ast.Sub), (ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)
_SENCILLAS = (ast.Expr, ast.AugAssign, ast.Assign)


class _Programa:
    def __init__(self, codigo: str, entrada: str = "") -> None:
        self.codigo, self.arbol = codigo, ast.parse(codigo)
        self.lineas = codigo.split("\n")
        self.empieza = [0]
        for x in self.lineas:
            self.empieza.append(self.empieza[-1] + len(x) + 1)
        self.van: List[Retoque] = []
        self.letras = sorted({n.value for n in ast.walk(self.arbol) if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) == 1 and n.value.strip()})[:6]
        self.letras += [x for x in letras_de(entrada) if x not in self.letras]
        self.padre: Dict[ast.AST, ast.AST] = {h: n for n in ast.walk(self.arbol) for h in ast.iter_child_nodes(n)}
        self.suyas = {n.name for n in ast.walk(self.arbol) if isinstance(n, ast.FunctionDef)}
        self.seguido = re.sub(r"\s", "", codigo)
        self.se_dan = [x.id for n in ast.walk(self.arbol) for x in ast.walk(n) if isinstance(n, (ast.Assign, ast.AugAssign, ast.For, ast.comprehension, ast.NamedExpr)) and isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)] \
            if codigo else []                                             # cada vez que se le da un valor a una variable

    def letra(self, linea: int, col: int) -> int:
        """`col` cuenta bytes."""
        x = self.lineas[linea - 1]
        return self.empieza[linea - 1] + (col if x.isascii() else len(x.encode()[:col].decode(errors="ignore")))

    def de(self, n: Any) -> Tuple[int, int]:
        return self.letra(n.lineno, n.col_offset), self.letra(n.end_lineno, n.end_col_offset)

    def linea_de(self, n: Any) -> int:
        """Su línea, si no tiene nada delante. En a = 1; b = 2, la de b es 0."""
        return n.lineno if not self.lineas[n.lineno - 1].encode()[:n.col_offset].strip() else 0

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
                        signo, otros = _COMPARA[type(op)]
                        self.entre(0 if "<" in signo or ">" in signo else 1, x, y, signo, otros[:1])
                        self.entre(1, x, y, signo, otros[1:])
                    if isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)):
                        self.uno_mas_o_menos(1, y)
            elif isinstance(n, ast.BinOp) and type(n.op) in _CUENTAS:
                texto = any(isinstance(x, (ast.List, ast.JoinedStr)) or isinstance(x, ast.Constant) and isinstance(x.value, str) for x in (n.left, n.right))
                if not texto:
                    signo, otros = _CUENTAS[type(n.op)]
                    self.entre(1 if signo in "+-/" or signo == "//" else 2, n.left, n.right, signo, otros)
                    self.otro_orden(n, signo)
                    if signo == "-" and not isinstance(n.right, ast.Constant):
                        self.pon(0, n, f"{self.texto(n)} + 1")            # de l a r hay r - l + 1
                        self.pon(1, n, f"{self.texto(n)} - 1")
                        self.pon(1, n, f"{self.mas(n.right)} - {self.mas(n.left)}", f"abs({self.texto(n)})")
                    if signo == "//":
                        self.pon(1, n, f"-(-{self.mas(n.left)} // {self.mas(n.right)})")
            elif isinstance(n, ast.BoolOp):
                for x, y in zip(n.values, n.values[1:]):
                    self.entre(0, x, y, "and" if isinstance(n.op, ast.And) else "or", ["or" if isinstance(n.op, ast.And) else "and"])
                usa = {y.id for x in ast.walk(n.values[0]) if isinstance(x, ast.Subscript) for y in ast.walk(x.slice) if isinstance(y, ast.Name)}
                if any(isinstance(x, ast.Compare) and not any(isinstance(y, ast.Subscript) for y in ast.walk(x)) and any(isinstance(o, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)) for o in x.ops)
                       and usa & {y.id for y in ast.walk(x) if isinstance(y, ast.Name)} for x in n.values[1:]):      # g[x][y] == "#" or x < 0: mira la casilla antes de saber si existe
                    self.pon(0, n, f" {'and' if isinstance(n.op, ast.And) else 'or'} ".join(map(self.texto, [*n.values[1:], n.values[0]])))
                if len(n.values) == 2:                                    # de dos condiciones, sobra una
                    self.pon(1, n, *map(self.texto, n.values))
            elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                self.pon(1, n, self.texto(n.operand))
            elif isinstance(n, ast.Constant) and type(n.value) is int:
                self.un_numero(n)
            elif isinstance(n, ast.Constant) and type(n.value) is bool:
                self.pon(1, n, str(not n.value))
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

    def otro_orden(self, n: Any, signo: str) -> None:
        """l + r // 2 y (l + r) // 2."""
        entre_parentesis = lambda x: self.codigo[self.de(x)[1]:self.de(x)[1] + 1] == ")" and self.codigo[self.de(x)[0] - 1:self.de(x)[0]] == "("      # noqa: E731
        x, y = n.left, n.right
        if isinstance(n.op, _MAS):
            if isinstance(y, ast.BinOp) and isinstance(y.op, _POR) and not entre_parentesis(y):
                self.pon(0 if isinstance(y.op, (ast.Div, ast.FloorDiv)) else 1, n, f"({self.texto(x)} {signo} {self.texto(y.left)}) {_CUENTAS[type(y.op)][0]} {self.texto(y.right)}")
            if isinstance(x, ast.BinOp) and isinstance(x.op, _POR) and not entre_parentesis(x):
                self.pon(1, n, f"{self.texto(x.left)} {_CUENTAS[type(x.op)][0]} ({self.texto(x.right)} {signo} {self.texto(y)})")
        elif isinstance(n.op, _POR) and isinstance(x, ast.BinOp) and isinstance(x.op, _MAS):
            self.pon(1, n, f"{self.texto(x)} {signo} {self.mas(y)}")

    def fuera(self, n: Any) -> List[Any]:
        """Los bucles en los que está, de dentro afuera, sin salir de su función."""
        res, p = [], self.padre.get(n)
        while p is not None and not isinstance(p, (ast.FunctionDef, ast.Lambda)):
            res += [p] if isinstance(p, (ast.For, ast.While)) else []
            p = self.padre.get(p)
        return res

    def otras_vueltas(self, n: Any) -> None:
        """range(n), dentro del bucle de la i: a lo mejor era desde i, o solo hasta i. Y uno solo, a lo mejor era al revés."""
        p = self.padre.get(n)
        if not isinstance(p, ast.For) or p.iter is not n:
            return
        hasta = self.texto(n.args[-1] if len(n.args) < 3 else n.args[1])
        if len(n.args) == 1:                                              # de 0 a n - 1, y era de 1 a n
            self.pon(1, n, f"range(1, {self.mas(n.args[0])} + 1)")
        if len(n.args) == 3:
            self.pon(1, n, f"reversed({self.texto(n)})")
        else:
            uno_menos = lambda x: str(x.value - 1) if isinstance(x, ast.Constant) else self.texto(x.left) if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add) and self.texto(x.right) == "1" else self.mas(x) + " - 1"      # noqa: E731
            self.pon(1, n, f"range({uno_menos(n.args[-1])}, {uno_menos(n.args[0]) if len(n.args) == 2 else '-1'}, -1)")
        for i in [b.target.id for b in self.fuera(p)[:2] if isinstance(b, ast.For) and isinstance(b.target, ast.Name)]:
            if len(n.args) == 1 or len(n.args) == 2 and isinstance(n.args[0], ast.Constant):
                desde = f"{self.texto(n.args[0])}, " if len(n.args) == 2 else ""
                self.pon(0, n, f"range({i} + 1, {hasta})", f"range({i}, {hasta})")
                self.pon(1, n, f"range({desde}{i})", f"range({desde}{i} + 1)")
            if len(n.args) == 2 and isinstance(n.args[0], ast.BinOp) and "*" in self.texto(n.args[0]) and re.search(rf"\b{i}\b", self.texto(n.args[0])):      # los múltiplos van de i en i
                self.pon(1, n, f"range({self.texto(n.args[0])}, {hasta}, {i})")

    def un_numero(self, n: Any) -> None:
        p, v = self.padre.get(n), n.value
        if abs(v) > 100 or isinstance(p, ast.UnaryOp) and isinstance(p.op, ast.USub) and v != 1:
            return
        if isinstance(p, ast.BinOp) and not isinstance(p.op, _MAS):       # por 1, o entre 1, no lo escribe nadie
            return self.pon(2, n, *(str(x) for x in (v + 1, v - 1) if x > 1 or isinstance(p.op, ast.Mod) and p.left is n))
        if isinstance(p, ast.BinOp) and p.right is n and v == 1:
            self.pon(0, p, self.texto(p.left))
            return self.pon(1, n, "2")
        if v == 1 and isinstance(p, (ast.Tuple, ast.List)):               # (0, 1), (0, 1): una de las dos era hacia el otro lado
            self.pon(1, n, "-1")
        self.pon(0 if v in (0, 1) else 1, n, str(v + 1))
        self.pon(0 if v == 1 else 1, n, *([str(v - 1)] if v or not isinstance(p, (ast.UnaryOp, ast.BinOp)) else []))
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
            self.van.append(Retoque(0 if f.startswith("bisect") or f == "popleft" else 1, n.func.end_lineno, b - len(f), b, x))
        if f == "range":
            for x in n.args:
                self.uno_mas_o_menos(0, x)
            self.otras_vueltas(n)
        elif f in ("min", "max") or f in self.suyas:
            for x in n.args:
                if f in self.suyas or not isinstance(x, (ast.Name, ast.GeneratorExp, ast.Starred)):
                    self.uno_mas_o_menos(1, x)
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
        if f in ("append", "add") and len(n.args) == 1 and isinstance(n.args[0], ast.Name) and re.search(rf"(?<![\w.]){n.args[0].id}(?:\.(?:pop|append|remove|sort|reverse)\(|\[[^\]]*\]\s*=[^=])", self.codigo) and f == "append":
            self.pon(0, n.args[0], f"{n.args[0].id}[:]")                  # la guarda, y luego la sigue cambiando
        if f == "pop" and not n.args:
            self.van.append(Retoque(1, n.end_lineno, self.de(n)[1] - 1, self.de(n)[1] - 1, "0"))
        elif f == "pop" and len(n.args) == 1 and isinstance(n.args[0], ast.Constant) and n.args[0].value == 0:
            self.pon(1, n.args[0], "")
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
                self.entre(1, n.target, n.value, "+=" if isinstance(n.op, ast.Add) else "-=", ["-=" if isinstance(n.op, ast.Add) else "+=", "="])
                if not isinstance(n.value, (ast.Constant, ast.List, ast.JoinedStr)):      # se pedía cuántos, y no cuánto suman
                    self.pon(2, n.value, "1")
                self.la_ventana(n)
            elif isinstance(n, ast.Assign) and len(n.targets) == 1:
                d, v = n.targets[0], n.value
                if isinstance(d, ast.Tuple) and len(d.elts) == 2 and isinstance(v, ast.Call):      # n, m = map(int, input().split())
                    self.pon(0, d, f"{self.texto(d.elts[1])}, {self.texto(d.elts[0])}")
                if isinstance(d, (ast.Name, ast.Subscript, ast.Attribute)) and not isinstance(v, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.Tuple)):
                    x, y = self.texto(d), self.texto(v)
                    dentro = not isinstance(self.padre.get(n), ast.Module)
                    if not isinstance(v, (ast.Constant, ast.JoinedStr, ast.Lambda)):
                        self.uno_mas_o_menos(1, v)
                    si_no = isinstance(v, (ast.Compare, ast.BoolOp)) or isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.Not)
                    if dentro and si_no and x not in y:                   # ok = a[i] < a[i + 1] en cada vuelta, y se queda con la última
                        self.pon(0, n, f"{x} = {x} and {y}" if not isinstance(v, ast.BoolOp) else f"{x} = {x} and ({y})", f"{x} = {x} or {y}")
                    else:
                        self.pon(1, n, *([f"{x} += {y}", f"{x} = max({x}, {y})", f"{x} = min({x}, {y})"] if dentro and not isinstance(v, ast.Constant) and x not in y else []))
                    if dentro and isinstance(v, ast.Constant) and v.value == 1 and type(v.value) is int:      # hay = 1, y eran cuántos
                        self.pon(1, n, f"{x} += 1")
                    self.a_las_raices(n, d, v)
                if isinstance(d, ast.Tuple) and all(isinstance(x, ast.Name) for x in d.elts) and "input" in self.texto(v):      # se numeran desde 1, y las casillas, desde 0
                    indices = [x.id for x in d.elts if isinstance(x, ast.Name) and re.search(rf"\[\s*{x.id}\s*\]", self.codigo[self.de(n)[1]:])]
                    if indices:
                        self.detras(n, f"{', '.join(indices)} = {', '.join(x + ' - 1' for x in indices)}")
                    if mod and mod not in y and isinstance(v, (ast.BinOp, ast.Call)):
                        self.pon(1, v, f"({y}) % {mod}")
            elif isinstance(n, ast.Return) and n.value is not None:
                if mod and mod not in self.texto(n.value) and isinstance(n.value, ast.BinOp):
                    self.pon(1, n.value, f"({self.texto(n.value)}) % {mod}")
                self.uno_mas_o_menos(1, n.value)

    def la_ventana(self, n: Any) -> None:
        """s += a[i], para i desde k: entra a[i], y sale a[i - k]."""
        m = re.fullmatch(r"(\w+)\[(\w+)\]", self.texto(n.value)) if isinstance(n.op, ast.Add) else None
        f = next((f for f in self.fuera(n) if isinstance(f, ast.For) and m and self.texto(f.target) == m[2]), None)
        if m and f is not None and isinstance(f.iter, ast.Call) and self.texto(f.iter.func) == "range" and len(f.iter.args) == 2 and isinstance(f.iter.args[0], ast.Name):
            self.pon(1, n.value, f"{self.texto(n.value)} - {m[1]}[{m[2]} - {f.iter.args[0].id}]")

    def a_las_raices(self, n: Any, d: Any, v: Any) -> None:
        """p[a] = b, y tenía que ser p[find(a)] = find(b)."""
        if not isinstance(d, ast.Subscript) or not isinstance(d.value, ast.Name) or not isinstance(v, ast.Name):
            return
        i = d.slice.value if type(d.slice).__name__ == "Index" else d.slice
        for f in ast.walk(self.arbol):
            if isinstance(i, ast.Name) and isinstance(f, ast.FunctionDef) and len(f.args.args) == 1 and f is not self.funcion_de(n) and any(isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == d.value.id for x in ast.walk(f)):
                self.pon(1, n, f"{d.value.id}[{f.name}({i.id})] = {f.name}({v.id})")

    def detras(self, s: Any, orden: str, fase: int = 1) -> None:
        """Una línea más, justo detrás de otra."""
        i = self.empieza[s.end_lineno] - 1
        self.van.append(Retoque(fase, s.end_lineno, i, i, "\n" + " " * s.col_offset + orden, orden, "detras"))

    def se_llama(self, s: Any) -> bool:
        """¿Llama a la función en la que está?"""
        f = self.padre.get(s)
        while f is not None and not isinstance(f, ast.FunctionDef):
            f = self.padre.get(f)
        return f is not None and any(isinstance(x, ast.Call) and (x.func.id if isinstance(x.func, ast.Name) else getattr(x.func, "attr", "")) == f.name for x in ast.walk(s))

    def sin_deshacer(self, s: Any, luego: Any) -> None:
        """usada[i] = True; prueba(i + 1); y al volver había que dejarlo como estaba."""
        if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Subscript) and isinstance(s.value, ast.Constant) and s.value.value in (True, 1):
            self.detras(luego, f"{self.texto(s.targets[0])} = {'False' if s.value.value is True else '0'}")
        elif isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and isinstance(s.value.func, ast.Attribute) and s.value.func.attr in ("append", "add") and s.value.args:
            self.detras(luego, f"{self.texto(s.value.func.value)}.{'pop()' if s.value.func.attr == 'append' else 'remove(' + self.texto(s.value.args[0]) + ')'}")

    def del_reves(self, s: Any) -> None:
        """g[a].append(b), y en un grafo que no tiene sentidos hace falta también g[b].append(a)."""
        t = self.texto(s)
        m = re.fullmatch(r"([\w.]+)\[([^\[\]]+)\]\.(append|add|appendleft)\((.*)\)", t) or re.fullmatch(r"([\w.]+)\[([^\[\]]+)\]()\[([^\[\]]+)\]\s*(=\s*[^=].*)", t)
        if m:
            g, i, llama, que = m[1], m[2], m[3], m[4]
            for x in dict.fromkeys(y.strip() for y in re.split(r"[(),]", que) if y.strip() and y.strip() != i):
                otro = re.sub(rf"(?<![\w.]){re.escape(x)}(?![\w.])", lambda _: i, que)
                c = f"{g}[{x}].{llama}({otro})" if llama else f"{g}[{x}][{i}] {m[5]}"
                if re.sub(r"\s", "", c) not in self.seguido:
                    self.detras(s, c)

    def y_al_acabar(self, bucle: Any) -> None:
        """mejor = max(mejor, racha), en cada vuelta en que se corta. Y después de la última, también."""
        van = list(bucle.body)
        while van:
            s = van.pop(0)
            if isinstance(s, ast.If):
                van += [*s.body, *s.orelse]
            if s.lineno == s.end_lineno and (isinstance(s, _SENCILLAS) or isinstance(s, ast.If)) and not re.search(r"\binput\(|\+= 1$|\b(?:break|continue|return)\b", self.texto(s)):
                self.detras(bucle, self.texto(s))

    def el_de_dentro_fuera(self, s: Any) -> None:
        """for i, for j, for k: d[i][j] = min(d[i][j], d[i][k] + d[k][j]), y el de la k iba el primero."""
        van = [s]
        while len(van) < 4 and isinstance(van[-1], ast.For) and len(van[-1].body) == 1 and isinstance(van[-1].body[0], ast.For) and van[-1].body[0].lineno == van[-1].lineno + 1:
            van.append(van[-1].body[0])
        if len(van) != 3 or van[2].body[0].lineno == van[2].lineno or {x.id for f in van[:2] for x in ast.walk(f.target) if isinstance(x, ast.Name)} & {x.id for x in ast.walk(van[2].iter) if isinstance(x, ast.Name)}:
            return
        uno, dos, tres = (self.lineas[f.lineno - 1].strip() for f in van)
        a, b = self.empieza[s.lineno - 1], self.empieza[van[2].lineno] - 1
        self.van.append(Retoque(1, s.lineno, a, b, "\n".join(" " * f.col_offset + x for f, x in zip(van, (tres, uno, dos)))))

    def uno_por_otro(self, s: Any) -> None:
        """Dos bucles, uno dentro del otro, y era al revés: primero las monedas y luego cada cantidad."""
        x = s.body[0]
        if isinstance(s, ast.For) and isinstance(x, ast.For) and x.lineno == s.lineno + 1 and x.body[0].lineno == x.lineno + 1:
            uno, otro = self.lineas[s.lineno - 1], self.lineas[x.lineno - 1]
            a, b = " " * s.col_offset, " " * x.col_offset
            i = self.empieza[s.lineno - 1]
            j = 0 if s.lineno - 1 == 0 else i
            if len(s.body) == 1:
                self.van.append(Retoque(1, s.lineno, j, self.empieza[x.lineno] - 1, a + otro.strip() + "\n" + b + uno.strip()))

    def un_bloque(self, n: Any, bloque: List[Any]) -> None:
        dentro = isinstance(n, (ast.For, ast.While, ast.If)) and bloque[0].lineno > n.lineno
        for k, s in enumerate(bloque):
            if isinstance(s, (ast.For, ast.While)):
                self.uno_por_otro(s)
                self.el_de_dentro_fuera(s)
                self.y_al_acabar(s)
            if isinstance(s, _SENCILLAS):
                self.del_reves(s)
                luego = next((x for x in bloque[k + 1:] if self.se_llama(x)), None)
                if luego is not None:
                    self.sin_deshacer(s, luego)
            if k and isinstance(s, ast.If) and isinstance(bloque[k - 1], ast.If) and not bloque[k - 1].orelse and self.lineas[s.lineno - 1][s.col_offset:s.col_offset + 2] == "if":      # a lo mejor, solo para cuando no pasa la primera
                i = self.empieza[s.lineno - 1] + s.col_offset
                self.van.append(Retoque(1, s.lineno, i, i, "el"))
            if isinstance(s, (ast.Break, ast.Continue)):
                self.pon(1, s, "continue" if isinstance(s, ast.Break) else "break", "pass")
            elif isinstance(s, (ast.Expr, ast.AugAssign, ast.Assign)) and not isinstance(getattr(s, "value", None), ast.Constant):
                self.pon(2, s, "pass")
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
        ultima = bloque[-1]
        if isinstance(n, ast.If) and ultima.lineno > n.lineno:
            if not isinstance(ultima, (ast.Break, ast.Continue, ast.Return, ast.Raise, ast.If, ast.For, ast.While)):      # y ahí había que dejarlo
                for c in (["break", "continue"] if self.fuera(n) else []) + (["return"] if self.funcion_de(n) is not None else ["exit()"] if self.escribe(ultima) else []):
                    self.detras(ultima, c)
            elif isinstance(ultima, ast.Break) and len(bloque) > 1 and self.escribe(bloque[-2]):      # escribe el NO, sale del bucle, y luego escribe también el SI
                self.pon(1, ultima, "exit()" if self.funcion_de(n) is None else "return")
            if bloque is n.body:
                self.sin_marcar(n)
                self.y_si_no(n)
                m = re.match(r"(\w+)(\[[^\[\]]+\]) == [01]\b", self.texto(n.test))      # se cuenta cuántos le faltan, y no se le resta ninguno
                if m and re.search(rf"\b{m[1]}\[[^\[\]]*\] \+= 1", self.codigo) and not re.search(rf"\b{m[1]}\[[^\[\]]*\] -= 1", self.codigo):
                    i = self.empieza[n.lineno - 1]
                    self.van.append(Retoque(1, n.lineno, i, i, f"{' ' * n.col_offset}{m[1]}{m[2]} -= 1\n", f"{m[1]}{m[2]} -= 1", "delante"))
            elif len(bloque) == 1 and isinstance(ultima, ast.Assign) and isinstance(ultima.value, ast.Constant) and n.body[-1].end_lineno < ultima.lineno - 1:      # else: ok = True
                self.van.append(Retoque(1, ultima.lineno, self.empieza[n.body[-1].end_lineno] - 1, self.empieza[ultima.end_lineno] - 1, ""))
        if isinstance(n, (ast.For, ast.While)) and isinstance(ultima, ast.If) and ultima.orelse and dentro:
            self.else_del_bucle(n, ultima)
        if isinstance(n, ast.While) and dentro:                           # while i < n: …, y a la i no se le suma nada
            cambian = {x.id for s in bloque for x in ast.walk(s) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
            mira = list(dict.fromkeys(x.id for y in ast.walk(n.test) if isinstance(y, ast.Compare) for x in (y.left, *y.comparators) if isinstance(x, ast.Name)))
            llaman = {id(x.func) for x in ast.walk(n) if isinstance(x, ast.Call)} | {id(x.value) for x in ast.walk(n) if isinstance(x, (ast.Subscript, ast.Attribute))}
            usa = dict.fromkeys(x.id for x in ast.walk(n) if isinstance(x, ast.Name) and id(x) not in llaman and x.id in self.se_dan and x.id not in mira)
            for x in [*mira, *[x for x in usa if x not in cambian][:3]]:  # while repite(y): …, o y solo sale dentro
                for c in [] if x in cambian else [f"{x} += 1", f"{x} -= 1"]:
                    self.detras(ultima, c, 0 if x in mira else 2)
                    if x not in mira:
                        i = self.empieza[bloque[0].lineno - 1]
                        self.van.append(Retoque(2, n.lineno, i, i, " " * bloque[0].col_offset + c + "\n", c, "vuelta"))
            self.sin_sacar(n)
        if isinstance(n, ast.If) and bloque is n.body and self.fuera(n) and ultima.lineno > n.lineno:
            self.sin_guardar(n, ultima)
        if isinstance(n, (ast.For, ast.While, ast.If)) and dentro:
            self.sin_contar(n, bloque)
        if isinstance(n, (ast.Module, ast.FunctionDef)):
            self.sin_ordenar(bloque)
        if dentro and len(bloque) > 1:
            self.muda(bloque[-1], n.col_offset - bloque[-1].col_offset)      # y la última, fuera

    @staticmethod
    def escribe(s: Any) -> bool:
        return isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and isinstance(s.value.func, ast.Name) and s.value.func.id == "print"

    def sin_sacar(self, n: Any) -> None:
        """while q: u = q[0], y no la saca nadie."""
        q = n.test if isinstance(n.test, ast.Name) else n.test.left.args[0] if isinstance(n.test, ast.Compare) and isinstance(n.test.left, ast.Call) and n.test.left.args else n.test.args[0] if isinstance(n.test, ast.Call) and n.test.args else None
        if not isinstance(q, ast.Name) or re.search(rf"\b{q.id}\.(?:pop|popleft|remove|clear)\(|heappop\(\s*{q.id}\b|del {q.id}\[|\b{q.id}\s*=", "".join(map(self.texto, n.body))):
            return
        for x in ast.walk(n):
            if isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == q.id and re.fullmatch(r"\w+\[\s*(?:0|-1)\s*\]", self.texto(x)):
                monton = re.search(rf"\b(heapq\.)?heappush\(\s*{q.id}\b", self.codigo)
                primera = "-" not in self.texto(x)
                self.pon(0, x, f"{monton[1] or ''}heappop({q.id})" if monton and primera else f"{q.id}.popleft()" if primera and "deque" in self.codigo else f"{q.id}.pop({'0' if primera else ''})")

    def sin_guardar(self, n: Any, ultima: Any) -> None:
        """if x > mejor: en = i, y a mejor no le da nadie el nuevo valor."""
        c, bucle = n.test, self.fuera(n)[0]
        if not isinstance(c, ast.Compare) or len(c.ops) != 1 or not isinstance(c.ops[0], (ast.Lt, ast.LtE, ast.Gt, ast.GtE)) or isinstance(ultima, (ast.Break, ast.Continue, ast.Return)):
            return
        se_dan = {x.id for s in ast.walk(bucle) for x in ast.walk(s) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
        for v, otro in ((c.left, c.comparators[0]), (c.comparators[0], c.left)):
            if isinstance(v, ast.Name) and v.id not in se_dan and not isinstance(otro, ast.Constant) and v.id not in {x.id for x in ast.walk(otro) if isinstance(x, ast.Name)}:
                self.detras(ultima, f"{v.id} = {self.texto(otro)}")

    def y_si_no(self, n: Any) -> None:
        """if x == 1: racha += 1, y cuando no, la racha tenía que volver a empezar."""
        if n.orelse or not self.fuera(n) or n.body[0].lineno == n.lineno:
            return
        for s in n.body:
            x = s.target if isinstance(s, ast.AugAssign) and isinstance(s.op, ast.Add) else s.targets[0] if isinstance(s, ast.Assign) and isinstance(s.value, ast.BinOp) and self.texto(s.value.left) == self.texto(s.targets[0]) else None
            valen = [y.value.value for y in ast.walk(self.arbol) if isinstance(y, ast.Assign) and y.lineno < n.lineno and isinstance(y.value, ast.Constant) and y.value.value in (0, 1) and any(isinstance(t, ast.Name) and t.id == x.id for t in y.targets)] \
                if isinstance(x, ast.Name) else []
            if valen and isinstance(x, ast.Name):
                i, sangria, c = self.empieza[n.end_lineno] - 1, " " * n.col_offset, f"{x.id} = {valen[-1]}"
                self.van.append(Retoque(1, n.end_lineno, i, i, f"\n{sangria}else:\n{sangria}    {c}", f"else: {c}", "detras"))

    def else_del_bucle(self, bucle: Any, s: Any) -> None:
        """El else era del for, que es cuando no ha habido ningún break, y no del if."""
        i = next((l for l in range(s.body[-1].end_lineno + 1, s.orelse[0].lineno + 1) if re.match(r"\s*else\s*:", self.lineas[l - 1])), 0)
        cuanto = s.col_offset - bucle.col_offset
        if i and cuanto > 0 and any(isinstance(x, ast.Break) for x in s.body):
            ls = self.lineas[i - 1:s.end_lineno]
            self.van.append(Retoque(0, i, self.empieza[i - 1], self.empieza[s.end_lineno] - 1, "\n".join(x[cuanto:] if not x[:cuanto].strip() else x for x in ls)))

    def funcion_de(self, n: Any) -> Any:
        p = self.padre.get(n)
        while p is not None and not isinstance(p, ast.FunctionDef):
            p = self.padre.get(p)
        return p

    def sin_contar(self, n: Any, bloque: List[Any]) -> None:
        """cuantos = 0, y no cambia nunca."""
        f = self.funcion_de(n)
        for s in (f or self.arbol).body:
            for t in s.targets if isinstance(s, ast.Assign) and s.lineno < n.lineno else ():
                for x, v in zip(t.elts, s.value.elts) if isinstance(t, ast.Tuple) and isinstance(s.value, ast.Tuple) else [(t, s.value)]:
                    if isinstance(x, ast.Name) and isinstance(v, ast.Constant) and v.value in (0, 1) and self.se_dan.count(x.id) == 1:
                        for c in [f"{x.id} += 1"] + ([f"{x.id} += {n.target.id}"] if isinstance(n, ast.For) and isinstance(n.target, ast.Name) else []):
                            self.detras(bloque[-1], c)

    def sin_marcar(self, n: Any) -> None:
        """if not visto[v]: ve(v), y nadie apunta que ya se ha visto."""
        van = [n.test]
        while van:
            c, no = van.pop(), False
            if isinstance(c, ast.BoolOp):
                van += c.values
                continue
            if isinstance(c, ast.UnaryOp) and isinstance(c.op, ast.Not):
                c, no = c.operand, True
            elif isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.ops[0], ast.Eq) and self.texto(c.comparators[0]) in ("0", "False"):
                c, no = c.left, True
            if isinstance(c, ast.Subscript):
                o = f"{self.texto(c)} = True"
                if re.sub(r"\s", "", o)[:-4] in self.seguido.replace("==", ""):
                    continue
            elif isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.ops[0], (ast.In, ast.NotIn)) and isinstance(c.comparators[0], ast.Name):
                o, no = f"{c.comparators[0].id}.add({self.texto(c.left)})", isinstance(c.ops[0], ast.NotIn)
                if o.replace(" ", "") in self.seguido:
                    continue
            else:
                continue
            if no:
                i = self.empieza[n.body[0].lineno - 1]
                self.van.append(Retoque(1, n.lineno, i, i, " " * n.body[0].col_offset + o + "\n", o, "detras"))
            elif isinstance(n.body[-1], (ast.Continue, ast.Return, ast.Break)):
                self.detras(n, o)

    def sin_ordenar(self, bloque: List[Any]) -> None:
        """Una lista que se recorre, o de la que se mira una casilla, sin haberla ordenado."""
        listas = {t.id: self.texto(s.value) for s in bloque if isinstance(s, ast.Assign) for t in s.targets if isinstance(t, ast.Name) and isinstance(s.value, (ast.List, ast.ListComp, ast.Call, ast.BinOp))}
        vistas: Set[str] = set()
        for s in bloque:
            es_bucle = isinstance(s, (ast.For, ast.While))
            i, sangria = self.empieza[s.lineno - 1], " " * s.col_offset
            mira = {n.id for n in ast.walk(s) if isinstance(n, ast.Name) and n.id in listas} if es_bucle else \
                {n.value.id for n in ast.walk(s) if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load) and isinstance(n.value, ast.Name) and n.value.id in listas} - vistas if isinstance(s, (ast.Assign, ast.Expr)) and s.lineno == self.linea_de(s) else set()
            vistas |= mira
            for x in sorted({n.value.id for n in ast.walk(s) if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name)}) if es_bucle else []:      # veces[0] = 1: el tramo que no quita nada
                if re.search(rf"(?m)^{x}\s*=\s*(?:dict\(\)|\{{\s*\}}|(?:collections\.)?(?:Counter\(\)|defaultdict\(int\)))", self.codigo):
                    self.van.append(Retoque(2, s.lineno, i, i, f"{sangria}{x}[0] = 1\n", f"{x}[0] = 1", "delante"))
            for x in sorted(mira)[:4]:
                self.van += [Retoque(1, s.lineno, i, i, f"{sangria}{x}.sort({c})\n", f"{x}.sort({c})", "delante") for c in ("", "reverse=True")]
            if es_bucle:
                cuantos: Dict[str, int] = {}                              # y una tabla que se va rellenando, y a la primera casilla no se le ha dado nada
                for n in ast.walk(s):
                    if isinstance(n, ast.Subscript) and isinstance(self._indices(n, True), ast.Name) and self._indices(n, True).id in listas:
                        cuantos[self._indices(n, True).id] = max(cuantos.get(self._indices(n, True).id, 0), len(self._indices(n)))
                for x, c in sorted(cuantos.items()):
                    if c <= 2 and x + "[0]" * c + "=" not in self.seguido and "input" not in listas[x] and "stdin" not in listas[x]:
                        self.van += [Retoque(2, s.lineno, i, i, f"{sangria}{y}\n", y, "delante") for y in ([f"{x}[0] = 1", f"{x}[0] = 0", f"{x}[1] = 1", f"{x}[1] = 0"] if c == 1 else [f"{x}[0][0] = 1", f"{x}[0][0] = 0"])]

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
            if not isinstance(n, ast.For) or n.body[0].lineno == n.lineno or isinstance(n.body[0], (ast.For, ast.While)):
                continue
            mueven, p = [], n
            while isinstance(p, ast.For):
                mueven.insert(0, [x.id for x in ast.walk(p.target) if isinstance(x, ast.Name)])
                p = self.padre.get(p)                                     # type: ignore[assignment]
            f = self.funcion_de(n)
            recibe = [a.arg for a in f.args.args if a.arg != "self"] if f is not None else []
            for x in dict.fromkeys([v[0] for v in mueven[:-1] if v] + recibe) if len(mueven[-1]) == 1 else []:      # for v in g[u]: el padre también es vecino. O for i, for j: uno consigo mismo
                sin_usar = f is not None and len(re.findall(rf"\b{re.escape(x)}\b", self.texto(f))) < 2
                i, c = self.empieza[n.body[0].lineno - 1], f"if {mueven[-1][0]} == {x}: continue"
                self.van.append(Retoque(0 if sin_usar else 1, n.lineno, i, i, " " * n.body[0].col_offset + c + "\n", c, "vuelta"))
            cuenta = any(isinstance(h, ast.AugAssign) and isinstance(h.op, ast.Add) and isinstance(h.target, ast.Name) and isinstance(h.value, ast.Constant) and h.value.value == 1 for h in n.body)      # en todas las vueltas, sin mirar nada: es raro
            for x, cuantos in sorted(listas.items()):
                if not re.fullmatch(r"[\w.]+", x) or cuantos > len(mueven) or cuantos > 2:
                    continue
                for v in mueven[-1] if cuantos == 1 else mueven[-1][:1]:
                    e = f"{x}[{v}]" if cuantos == 1 else f"{x}[{mueven[-2][0]}][{v}]"
                    i, sangria = self.empieza[n.body[0].lineno - 1], " " * n.body[0].col_offset
                    de_letras = [f"{e} {s} {t!r}" for t in self.letras for s in ("!=", "==")]
                    otras = [f"{y}[{mueven[-2][0]}][{v}]" for y, k in sorted(listas.items()) if k == 2 and y != x and re.fullmatch(r"[\w.]+", y)][:3] if cuantos == 2 else []      # un muro, o una casilla en la que ya se ha estado
                    for c in [e, f"not {e}", *de_letras, *(f"{a} or {b}" for a in de_letras for b in otras)]:
                        self.van.append(Retoque(0 if cuenta and cuantos == 2 else 2, n.lineno, i, i, f"{sangria}if {c}: continue\n", f"if {c}: continue", "vuelta"))

    # ── Lo que falta al empezar una función ───────────────────────────────────
    def funciones(self) -> None:
        todas = [n for n in ast.walk(self.arbol) if isinstance(n, ast.FunctionDef)]
        finds = [f.name for f in todas if len(f.args.args) == 1 and re.search(rf"\w\[{f.args.args[0].arg}\]", self.texto(f)) and (any(isinstance(x, ast.While) for x in ast.walk(f)) or re.search(rf"\b{f.name}\(\w+\[", self.texto(f)))]
        for f in todas:
            self.sin_caso_base(f)
        for n in ast.walk(self.arbol):
            if isinstance(n, (ast.FunctionDef, ast.For)) and n.body[0].lineno > n.lineno:
                suyas = [a.arg for a in n.args.args if a.arg != "self"] if isinstance(n, ast.FunctionDef) else [x.id for x in ast.walk(n.target) if isinstance(x, ast.Name)]
                self.sin_ir_a_la_raiz([f for f in finds if f != getattr(n, "name", "") and f not in {getattr(self.funcion_de(n), "name", "")}], suyas, n.lineno, self.empieza[n.body[0].lineno - 1], n.body[0].col_offset, "entra" if isinstance(n, ast.FunctionDef) else "vuelta")
            elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple) and "input" in self.texto(n.value) + "input" * ("stdin" in self.texto(n.value)):
                self.sin_ir_a_la_raiz(finds, [x.id for x in n.targets[0].elts if isinstance(x, ast.Name)], n.end_lineno, self.empieza[n.end_lineno], n.col_offset, "detras")      # type: ignore[index, arg-type]

    def sin_caso_base(self, f: Any) -> None:
        """def mueve(n): mueve(n - 1), y en ningún sitio pone cuándo se acaba."""
        def llama(n: Any) -> bool:
            return any(isinstance(x, ast.Call) and (x.func.id if isinstance(x.func, ast.Name) else getattr(x.func, "attr", "")) == f.name for x in ast.walk(n))
        if f.body[0].lineno == f.lineno or not any(llama(s.test if isinstance(s, ast.If) else s) for s in f.body if not isinstance(s, (ast.For, ast.While, ast.FunctionDef))):
            return
        recibe = [a.arg for a in f.args.args if a.arg != "self"][:4]
        fuera = [x for x in dict.fromkeys(self.se_dan) if re.fullmatch(r"[a-z]", x) and x not in recibe][:3]
        conds = [f"{a} {s} {b}" for a, b in zip(recibe, recibe[1:]) for s in (">", ">=", "==")] + [f"{b} - {a} <= 1" for a, b in zip(recibe, recibe[1:])] + [f"{x} {s}" for x in recibe[:3] for s in ("== 0", "<= 0", "< 0", "<= 1", "is None")] + [f"{x} {s} {y}" for x in recibe[:2] for y in [*fuera, *recibe] if x != y for s in ("==", ">=")]
        vuelve = ["", " 0", " 1", *(f" {x}" for x in recibe[:2]), " True", " False"] if any(isinstance(x, ast.Return) and x.value is not None for x in ast.walk(f)) else [""]
        i, sangria = self.empieza[f.body[0].lineno - 1], " " * f.body[0].col_offset
        for c in dict.fromkeys(conds):
            self.van += [Retoque(0, f.lineno, i, i, f"{sangria}if {c}: return{v}\n", f"if {c}: return{v}", "entra") for v in vuelve]

    def sin_ir_a_la_raiz(self, finds: List[str], suyas: List[str], linea: int, i: int, col: int, donde: str) -> None:
        """une(a, b), y se le olvida a = raiz(a)."""
        suyas = suyas[:3]
        for f in finds:
            for xs in [[x] for x in suyas] + [[x, y] for k, x in enumerate(suyas) for y in suyas[k + 1:]]:
                c = f"{', '.join(xs)} = {', '.join(f'{f}({x})' for x in xs)}"
                self.van.append(Retoque(1, linea, i, i, " " * col + c + "\n", c, donde))

    def _indices(self, n: Any, base: bool = False) -> Any:
        res = []
        while isinstance(n, ast.Subscript):
            res.append(n.slice)
            n = n.value
        return n if base else res


def cambios(codigo: str) -> List[Retoque]:
    return _con_cabos(codigo)[0]


def _con_cabos(codigo: str, entrada: str = "") -> Tuple[List[Retoque], List[cabos.Cosa]]:
    p = _Programa(codigo, entrada)
    p.expresiones()
    p.ordenes()
    p.guardas()
    p.funciones()
    van = p.van
    sueltos = sin_fallar(cabos_python.pon, p)                             # las líneas que podrían faltar
    if sueltos is None:
        p.van = van

    def queda(r: Retoque) -> Tuple[int, int, str]:
        """Detrás de una línea o delante de la siguiente, el programa queda igual."""
        return (r.ini + 1, r.fin + 1, r.nuevo[1:] + "\n") if r.ini == r.fin and r.nuevo.startswith("\n") else (r.ini, r.fin, r.nuevo)
    vistos: Set[Tuple[int, int, str]] = set()
    return [r for r in sorted(p.van, key=lambda r: r.fase) if (queda(r) not in vistos and not vistos.add(queda(r)))], sueltos or []      # type: ignore[func-returns-value]


def prepara(codigo: str, entrada: str = "") -> Tuple[List[Retoque], Corre, List[cabos.Cosa]]:
    from traza import NoCompila, corre
    try:
        todos, sueltos = _con_cabos(codigo, entrada)
    except SyntaxError:
        corre(codigo, "")                                                 # lanza NoCompila, con lo que le pasa
        raise
    cuelga: List[Any] = []
    bien: List[float] = []
    tarda = [.05]                                                         # cuánto se le deja: si con un cambio tarda mucho más que el programa, es que ya no acaba

    def hace(k: Optional[int], entrada: str, del_todo: bool = False) -> Dict[str, Any]:
        espera = (.1 + len(entrada) * 5e-6 if cuelga else 1.0) if k is None else min(max(tarda), 1.0)
        corto = bool(cuelga) and k is not None and not del_todo           # casi todos los cambios lo dejan igual, sin acabar: a los que se corten, si no sirve ninguno, se vuelve
        try:
            r = corre(codigo if k is None else todos[k].en(codigo), entrada, min(espera, max([.01 + len(entrada) * 2e-6, *(x / 4 for x in bien)])) if corto else espera, **({"deepest": 2000 + len(entrada)} if corto else {}))
        except NoCompila:
            return {"salida": "", "error": {"tipo": "SyntaxError"}}
        if corto and (r["error"] or {}).get("tipo") in ("TimeoutError", "RecursionError"):
            return {**r, "error": {**r["error"], "corto": True}}
        if k is None:
            if (r["error"] or {}).get("tipo") in ("TimeoutError", "RecursionError"):      # con los demás casos ya no hace falta esperar tanto para saberlo
                cuelga.append(k)
            tarda.append(.05 + len(entrada) * 5e-6 if r["error"] else 20 * (r["ms"] or 0) / 1000)      # si se rompe, no se sabe lo que habría tardado
            bien.extend([] if r["error"] else tarda[-1:])
        return r
    return todos, hace, sueltos
