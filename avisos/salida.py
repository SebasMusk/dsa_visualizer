"""avisos/salida.py — la salida no es la que se espera: de dónde sale el primer dato que está mal.

    El «40» es rooms, y la línea 22 le suma 1 en todas las vueltas, sin mirar nada antes: ¿no debería ser solo en algunas?

«Sale 40 y se espera 3» no dice por dónde empezar a mirar. La traza sabe qué línea ha escrito ese 40, qué variable era y quién le dio ese valor, y a
ese paso se puede ir. Como ya se sabe que hay algo mal, también se puede preguntar por lo que en un programa que está bien sería un aviso de más: una
cuenta que se suma siempre, un if que no se cumple nunca, algo que no vuelve a empezar en cada caso. Y si los datos son los mismos y solo cambia cómo
se escriben, se dice eso.
"""
from __future__ import annotations

import ast
import math
import re
from typing import Any, Dict, Iterator, List, Optional, Tuple

from vistas.recorte import _lee

from .bucles import _TEXTO, _cierra, _fin_de_frase, _limpio, _que_cuentan
from .cual import corto, nombra, numero
from .estado import Estado

_FORMULA = r"[A-Za-z_]\w*(?:(?:\.|->)[A-Za-z_]\w*(?!\w*\s*\())*"
_COMPARA = {ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b, ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b}
# Lo que en C++ se escribe de otra manera: *max_element(v.begin(), v.end()) es max(v).
_ES_COMO = [(re.compile(patron), da) for patron, da in (
    (r"\*\s*(?:std\s*::\s*)?(max|min)_element\s*\(\s*([^,()]+?)\s*\.\s*begin\s*\(\s*\)\s*,\s*\2\s*\.\s*end\s*\(\s*\)\s*\)", r"\1(\2)"),
    (r"\*\s*(?:std\s*::\s*)?(max|min)_element\s*\(\s*(\w+)\s*,\s*\2\s*\+\s*([\w\s+]+)\)", r"\1(\2[0:\3])"),
    (r"\*\s*(?:std\s*::\s*)?(max|min)_element\s*\(\s*(\w+)\s*\+\s*(\w+)\s*,\s*\2\s*\+\s*([\w\s+]+)\)", r"\1(\2[\3:\4])"),
    (r"\b(?:std\s*::\s*)?accumulate\s*\(\s*([^,()]+?)\s*\.\s*begin\s*\(\s*\)\s*,\s*\1\s*\.\s*end\s*\(\s*\)\s*,\s*0(?:[uUlL]*|\.0*)\s*\)", r"sum(\1)"),
    (r"\b(?:std\s*::\s*)?accumulate\s*\(\s*(\w+)\s*,\s*\1\s*\+\s*([\w\s+]+),\s*0(?:[uUlL]*|\.0*)\s*\)", r"sum(\1[0:\2])"),
    (r"\*\s*(\w+)\s*\.\s*begin\s*\(\s*\)", r"\1[0]"), (r"\*\s*(\w+)\s*\.\s*rbegin\s*\(\s*\)", r"\1[-1]"),
    (r"\.\s*back\s*\(\s*\)", "[-1]"), (r"\.\s*front\s*\(\s*\)", "[0]"), (r"\.\s*at\s*\(([^()]*)\)", r"[\1]"))]
NADA: Any = object()
TAMANO: Any = object()                                                    # en un camino: no una casilla, sino cuántas hay


def _sin_dobles(x: str) -> str:
    """any((x > 3 for x in v)), que es como lo escribe ast.unparse, es any(x > 3 for x in v)."""
    return re.sub(r"\((\([^()]*(?:\([^()]*\)[^()]*)* for [^()]*(?:\([^()]*\)[^()]*)*\))\)", r"\1", x)


def _de_texto(x: str) -> Any:
    return int(x) if re.fullmatch(r"-?\d+", x) else float(x) if _numerico(x) else {"True": True, "true": True, "False": False, "false": False}.get(x, x.strip("'\""))


# ── Los datos ─────────────────────────────────────────────────────────────────
def _numerico(x: str) -> bool:
    return bool(re.fullmatch(r"-?\d*\.?\d+(?:e[-+]?\d+)?", x, re.I))


def _igual(x: str, y: str) -> bool:
    return x == y or "." in y and _numerico(x) and _numerico(y) and abs(float(x) - float(y)) <= 1e-6 * max(1, abs(float(y)))


def _como_se_escribe(da: str, espera: str, py: bool) -> str:
    """Si son los mismos datos escritos de otra manera."""
    a, b = da.split(), espera.split()
    x, y = "".join(a), "".join(b)
    if x == y:
        return "Son los mismos datos, pero " + ("pegados: falta un espacio, o un salto de línea, entre uno y otro" if len(a) < len(b) else "separados: se esperan juntos")
    if x.lower() == y.lower() and len(a) == len(b):
        mal = next(p for p, q in zip(a, b) if p != q)
        return f"Es lo mismo, pero con otras mayúsculas: se espera «{corto(next(q for p, q in zip(a, b) if p != q))}», y sale «{corto(mal)}»"
    limpio = re.sub(r"[\[\](){},'\"]", " ", da).split()
    if limpio == b and re.search(r"[\[({]", da):
        return "Son los mismos datos, pero con corchetes y comas: " + ("print(*lista) los escribe separados por espacios" if py else "sobran esos signos")
    if len(a) > 1 and a == b[::-1]:
        return "Están todos, pero al revés"
    if len(a) == len(b) and len(a) > 2 and sorted(a) == sorted(b):
        return "Están todos, pero en otro orden"
    distintos = [(p, q) for p, q in zip(a, b) if not _igual(p, q)]
    if distintos and len(a) == len(b) and {p for p, _ in distintos} <= {"True", "False", "true", "false", "1", "0"} and {q.upper() for _, q in distintos} <= {"YES", "NO", "SI", "SÍ"}:
        si = next((q for q in b if q.upper() != "NO"), "YES")
        return f"Se espera «{distintos[0][1]}», y sale «{distintos[0][0]}»: hay que escribir la palabra, " + (f"print('{si}' if … else 'NO')" if py else f'cout << (… ? "{si}" : "NO")')
    if distintos and len(a) == len(b) and all("." in p and _numerico(p) and re.fullmatch(r"-?\d+", q) and float(p) == int(q) for p, q in distintos):
        return "Es el mismo número, pero con decimales: " + ("con // en lugar de /, o con int(…), sale entero" if py else "guárdalo en un entero, o con setprecision(0)")
    if distintos and len(a) == len(b) and all("." in p and _numerico(p) and re.fullmatch(r"-?\d+", q) for p, q in distintos):
        if all(math.floor(float(p)) == int(q) for p, q in distintos):
            return "Se espera sin decimales: " + (f"con // en lugar de /, sale {distintos[0][1]}" if py else f"entre dos enteros, / ya da {distintos[0][1]}")
        if all(math.ceil(float(p)) == int(q) for p, q in distintos):
            return "Se espera redondeado hacia arriba: " + ("(a + b - 1) // b" if py else "(a + b - 1) / b, entre enteros")
    if not distintos or len(a) != len(b) or not all(_numerico(p) and _numerico(q) for p, q in distintos):
        return ""
    if all("e" in p.lower() and abs(float(p) - float(q)) <= 1e-5 * max(1, abs(float(q))) for p, q in distintos):
        return "Es el mismo número, pero escrito con una e" + (": cout << fixed << setprecision(0), o guárdalo en un entero" if not py else ": con f\"{x:.0f}\", o con enteros, sale entero")
    if all("." in q and abs(float(p) - float(q)) <= .6 * 10 ** -len((p + ".").split(".")[1]) for p, q in distintos):
        return "Faltan decimales" + (": cout << fixed << setprecision(9)" if not py else ": print(f\"{x:.9f}\")")
    enteros = [(int(p), int(q)) for p, q in distintos if re.fullmatch(r"-?\d+", p) and re.fullmatch(r"-?\d+", q)]
    if len(enteros) == len(distintos):
        for m in (1000000007, 998244353):
            if all(p % m == q for p, q in enteros):
                return f"Es esa respuesta sin acabar de reducir: le falta el % {m}" if all(p >= m for p, q in enteros) else f"Es esa respuesta, pero en negativo: tras restar, ((x % {m}) + {m}) % {m}"
        if all((p - q) % 2 ** 32 == 0 and abs(p) < 2 ** 32 for p, q in enteros):
            return "Es esa respuesta, pero cortada para que quepa en un int: ¿falta algún long long?"
        if all(p == -q for p, q in enteros):
            return "Es esa respuesta, pero con el signo cambiado"
    return ""


# ── El programa ───────────────────────────────────────────────────────────────
class _Codigo:
    """Lo que hace falta saber de cómo está escrito: qué hay dentro de cada if y de cada bucle, y qué líneas cambian una variable."""

    def __init__(self, t: Dict[str, Any]) -> None:
        self.t, self.py, self.lineas = t, t["lenguaje"] != "cpp", t["codigo"]
        self.limpio = _limpio(t) if not self.py else "\n".join(self._sin_textos(x) for x in t["codigo"])
        self.ifs: List[Tuple[int, int, int]] = []                         # (en qué línea está, la primera y la última de las que dependen de él)
        self.bucles: List[Tuple[int, int, bool]] = []                     # (dónde empieza, dónde acaba, ¿es un for que cuenta o que recorre?)
        self.cuentan = {(i, de) for de, _, i, _ in _que_cuentan(t)}       # las variables de los for que cuentan, y en qué línea
        (self._de_python if self.py else self._de_cpp)()

    @staticmethod
    def _sin_textos(x: str) -> str:
        return re.sub(r'"(?:\\.|[^"\\])*"|' + r"'(?:\\.|[^'\\])*'|#.*", lambda m: m[0][0] + " " * (len(m[0]) - 2) + m[0][-1] if m[0][0] != "#" else "", x)

    def _de_python(self) -> None:
        for n in ast.walk(ast.parse("\n".join(self.lineas))):
            if isinstance(n, ast.If):
                self.ifs.append((n.lineno, n.body[0].lineno, n.body[-1].end_lineno or 0))
                if n.orelse:
                    self.ifs.append((n.lineno, n.orelse[0].lineno, n.orelse[-1].end_lineno or 0))
            elif isinstance(n, (ast.For, ast.While)):
                self.bucles.append((n.lineno, n.end_lineno or 0, isinstance(n, ast.For)))
        self.bucles.sort()

    def _de_cpp(self) -> None:
        s = self.limpio
        en = lambda i: s.count("\n", 0, i) + 1                            # noqa: E731
        for m in re.finditer(r"\b(if|for|while)\s*(?:constexpr\s*)?(\()", s):
            c = _cierra(s, m.start(2))
            k = re.compile(r"\s*").match(s, c + 1).end()                  # type: ignore[union-attr]
            fin = _cierra(s, k) if s[k:k + 1] == "{" else _fin_de_frase(s, k)
            if c < 0 or fin < 0 or s[k:k + 1] == ";":
                continue
            if m[1] != "if":
                self.bucles.append((en(m.start()), en(fin), m[1] == "for"))
                continue
            self.ifs.append((en(m.start()), en(k), en(fin)))
            e = re.compile(r"\s*else\b\s*").match(s, fin + 1)
            if e:
                hasta = _cierra(s, e.end()) if s[e.end():e.end() + 1] == "{" else _fin_de_frase(s, e.end())
                self.ifs.append((en(m.start()), en(e.end()), en(max(hasta, e.end()))))
        self.bucles.sort()

    def de_que_if(self, linea: int, desde: int = 0) -> Optional[int]:
        """El if del que depende esa línea, el de más adentro que empieza a partir de `desde`. None si no depende de ninguno."""
        return max((i for i, a, b in self.ifs if a <= linea <= b and i >= desde and (i != linea or not self.py)), default=None)

    def cambian(self, x: str) -> List[int]:
        """Las líneas que le dan un valor a x."""
        n = re.escape(x).replace(r"\.", r"(?:\.|->)")
        pat = re.compile(rf"(?<![\w.]){n}\s*(?:\[[^=\n]*?\]\s*)*(?:[-+*/%&|^]|<<|>>|//|\*\*)?=(?!=)|(?<![\w.]){n}\s*(?:\[[^=\n]*?\]\s*)*(?:\+\+|--)|(?:\+\+|--)\s*{n}\b|>>\s*{n}\b"
                         rf"|(?<![\w.]){n}\s*(?:\[[^=\n]*?\]\s*)*\.(?:push|push_back|emplace|emplace_back|insert|append|add|extend|pop|pop_back|erase|remove)\b")
        return [i for i, l in enumerate(self.limpio.split("\n"), 1) if pat.search(l)]

    def acumula(self, x: str, linea: int, mete: bool = True) -> bool:
        """¿Esa línea parte de lo que ya valía x? Con `mete`, también si le añade algo: v.push_back(3)."""
        n, l = re.escape(x), self.limpio.split("\n")[linea - 1]
        return bool(re.search(rf"(?<![\w.]){n}\s*(?:\[[^=]*?\]\s*)*(?:(?:[-+*/%&|^]|<<|>>|//)=|\+\+|--)|(?:\+\+|--)\s*{n}\b", l)
                    or mete and re.search(rf"(?<![\w.]){n}\s*(?:\[[^=]*?\]\s*)*\.(?:push|push_back|emplace|emplace_back|insert|append|add|extend)\b", l)
                    or re.search(rf"(?<![\w.]){n}\s*=(?!=).*(?<![\w.]){n}\b", l))

    def guarda(self, x: str, linea: int) -> bool:
        """¿Esa línea mete en la lista x algo ya hecho? res.append(r), res[i] = r"""
        n, l = re.escape(x), self.limpio.split("\n")[linea - 1]
        return bool(re.search(rf"(?<![\w.]){n}\s*(?:\.(?:push_back|emplace_back|append)\s*\(|(?:\[[^=]*?\]\s*)+=(?!=))", l))

    def de_uno_en_uno(self, x: str, linea: int) -> bool:
        n, l = rf"(?<![\w.]){re.escape(x)}\s*(?:\[[^=]*?\]\s*)*", self.limpio.split("\n")[linea - 1]
        return bool(re.search(rf"{n}(?:\+\+|--|[-+]=\s*1\b(?!\s*[*/%.<]))|(?:\+\+|--)\s*{n}|(?<![\w.])({re.escape(x)})\s*=\s*\1\s*[-+]\s*1\b(?!\s*[*/%.<])", l))

    def condicion(self, linea: int, que: str = "if") -> str:
        """Lo que mira el if, o el while, de esa línea."""
        if self.py:
            m = re.match(rf"\s*(?:el)?{que}\b(.*?):[^:\]]*$", self.lineas[linea - 1])
            return m[1].strip() if m else ""
        s = "\n".join(self.limpio.split("\n")[linea - 1:])
        m = re.search(rf"\b{que}\s*(\()", s)
        return s[m.end():_cierra(s, m.start(1))].strip() if m else ""


# ── De dónde sale ─────────────────────────────────────────────────────────────
class _Origen:
    def __init__(self, t: Dict[str, Any], entrada: str, espera: str) -> None:
        self.t, self.pasos, self.entrada, self.espera = t, t["pasos"], entrada, espera      # `espera`: el dato que tendría que salir
        self.c = _Codigo(t)
        self.py = self.c.py
        self.a_saltos = any("salta" in p for p in self.pasos)             # hay vueltas que no se ven
        self.k = self.donde_se_ve = 0                                     # el paso del que se está hablando, y el que lo escribe

    # ── cuánto vale un trozo de una línea ─────────────────────────────────────
    def valor(self, n: ast.AST, e: Estado) -> Any:
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, (ast.Name, ast.Attribute)):
            k = e.nombre(ast.unparse(n))
            if k is not None:
                return e.v[k]
            if isinstance(n, ast.Name):
                return self.t.get("constantes", {}).get(n.id, NADA)
            v = self.valor(n.value, e)
            if isinstance(v, dict) and "@" in v and not isinstance(v["@"], list):
                v = (e.nodos.get(str(v["@"])) or {}).get("c", NADA)
            return v.get(n.attr, NADA) if isinstance(v, dict) else v[n.attr == "second"] if isinstance(v, list) and len(v) == 2 and n.attr in ("first", "second") else NADA
        if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice):
            v, de, a = self.valor(n.value, e), *(self.valor(x, e) if x is not None else None for x in (n.slice.lower, n.slice.upper))
            return v[de:a] if isinstance(v, (list, str)) and n.slice.step is None and all(x is None or type(x) is int for x in (de, a)) else NADA
        if isinstance(n, ast.Subscript):
            v, k = self.valor(n.value, e), self.valor(n.slice, e)
            if isinstance(v, dict) and "@" not in v and isinstance(k, (int, str)):
                return v.get(str(k), NADA)
            return v[k] if isinstance(v, (list, str)) and isinstance(k, int) and not isinstance(k, bool) and -len(v) <= k < len(v) else NADA
        if isinstance(n, ast.BinOp):
            a, b = self.valor(n.left, e), self.valor(n.right, e)
            a, b = (int(x) if isinstance(x, str) and re.fullmatch(r"-?\d{16,}", x) else x for x in (a, b))
            if not all(isinstance(x, (int, float)) for x in (a, b)) or isinstance(n.op, (ast.FloorDiv, ast.Mod, ast.Div)) and not b:
                return NADA
            hace = {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.FloorDiv: lambda: a // b if self.py or isinstance(a, float) or isinstance(b, float) else abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1),
                    ast.Mod: lambda: a % b if self.py else a - b * (abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)), ast.Div: lambda: a / b}.get(type(n.op))
            if isinstance(a, int) and isinstance(b, int) and 0 <= b < 100:
                hace = {ast.LShift: lambda: a << b, ast.RShift: lambda: a >> b, ast.BitAnd: lambda: a & b, ast.BitOr: lambda: a | b, ast.BitXor: lambda: a ^ b}.get(type(n.op), hace)
            return hace() if hace else NADA
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            v = self.valor(n.operand, e)
            return -v if isinstance(v, (int, float)) else NADA
        if isinstance(n, ast.Compare) and len(n.ops) == 1:
            a, b = self.valor(n.left, e), self.valor(n.comparators[0], e)
            mira = _COMPARA.get(type(n.ops[0]))
            return mira(a, b) if mira and NADA not in (a, b) and (type(a) is type(b) or all(isinstance(x, (int, float)) for x in (a, b))) else NADA
        if isinstance(n, ast.Call) and not n.keywords:
            f = ast.unparse(n.func).replace("std.", "")
            if f in ("max", "min", "sum", "abs", "set") and n.args and not (isinstance(n.args[0], ast.GeneratorExp) or len(n.args) > 1 and f not in ("max", "min")):
                vs = self.valor(n.args[0], e) if len(n.args) == 1 else [self.valor(a, e) for a in n.args]
                if f == "abs":
                    return abs(vs) if isinstance(vs, (int, float)) else NADA
                if not isinstance(vs, list) or not vs or not all(isinstance(x, (int, float)) for x in vs):
                    return list(dict.fromkeys(vs)) if f == "set" and isinstance(vs, list) and all(isinstance(x, (int, float, str)) for x in vs) else NADA
                return list(dict.fromkeys(vs)) if f == "set" else {"max": max, "min": min, "sum": sum}[f](vs)
            if self.py and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and len(n.args) in (1, 2):      # d.get(x, 0)
                v, x = self.valor(n.func.value, e), self.valor(n.args[0], e)
                return NADA if not isinstance(v, dict) or not isinstance(x, (int, str)) else v[str(x)] if str(x) in v else self.valor(n.args[1], e) if len(n.args) > 1 else None
            v = self.valor(n.args[0], e) if len(n.args) == 1 else self.valor(n.func.value, e) if isinstance(n.func, ast.Attribute) and not n.args else NADA
            if f == "len" or isinstance(n.func, ast.Attribute) and n.func.attr in ("size", "length") and not n.args:
                return len(v) if isinstance(v, (list, dict, str)) and len(v) < 64 else NADA
            if f in ("str", "int", "to_string", "std.to_string"):
                return v
        j = self.devuelve(n)
        return _de_texto(self.pasos[j]["llamada"].get("valor", "")) if j is not None else NADA

    def devuelve(self, n: ast.AST) -> Optional[int]:
        """f(x): en qué paso ha acabado esa llamada, si en la línea solo hay una."""
        if not isinstance(n, ast.Call) or not isinstance(n.func, ast.Name) or len(re.findall(rf"\b{n.func.id}\s*\(", self.frase(self.pasos[self.k].get("tras") or 1))) != 1:
            return None
        nivel = self.pasos[self.k].get("nivel", 0) + 1
        for j in range(self.k, -1, -1):
            p = self.pasos[j]
            if p.get("nivel", 0) == nivel and p.get("llamada", {}).get("tipo") == "sale":
                return j if p["llamada"]["texto"].startswith(n.func.id + "(") else None
        return None

    def es(self, v: Any, dato: str) -> bool:
        """¿Al escribir v sale ese dato?"""
        if isinstance(v, bool):
            return dato == (str(v) if self.py else str(int(v)))
        if isinstance(v, float) or isinstance(v, int) and "." in dato:
            return _numerico(dato) and abs(float(dato) - v) <= 1e-4 * max(1, abs(v))
        return isinstance(v, (int, str)) and str(v) == dato

    # ── qué trozos escribe una línea ──────────────────────────────────────────
    def trozos(self, linea: int) -> List[Tuple[str, ast.AST]]:
        """Lo que escribe o lo que guarda esa línea, trozo a trozo: primero, cada cosa entera, y luego lo que lleva dentro."""
        res: List[Tuple[str, ast.AST]] = []
        for x in self._cosas(linea):
            como = x
            for patron, da in () if self.py else _ES_COMO:
                como = patron.sub(da, como)
            if not self.py and ".top" in como:                            # el de una pila es el último, y el de un montón, el primero
                como = re.sub(r"\b(\w+)\s*\.\s*top\s*\(\s*\)", lambda m: m[1] + ("[0]" if (self.t["variables"].get(m[1]) or {}).get("tipo") == "heap" else "[-1]"), como)
            n = _lee(como, self.py)
            while isinstance(n, ast.Call) and len(n.args) == 1 and ast.unparse(n.func) in ("str", "int", "to_string", "std.to_string"):
                n, x = n.args[0], ast.unparse(n.args[0])
            if n is not None:
                res.append((corto(x[1:-1] if x[:1] + x[-1:] == "()" and isinstance(n, ast.Compare) else x), n))
        for x, n in list(res):
            if isinstance(n, (ast.BinOp, ast.Name, ast.Subscript, ast.Attribute)):
                continue
            mira: List[ast.AST] = [n]
            while mira:                                                   # sin los índices: de max(v[i], 0) interesa v[i], y no i
                h = mira.pop(0)
                if isinstance(h, (ast.Name, ast.Subscript, ast.Attribute, ast.BinOp)):
                    res.append((corto(ast.unparse(h)), h))
                if not isinstance(h, ast.Subscript) and self.deja_pasar(h):
                    mira += list(ast.iter_child_nodes(h)) if not isinstance(h, ast.Call) else [*h.args, *([h.func.value] if isinstance(h.func, ast.Attribute) else [])]
        return res

    @staticmethod
    def deja_pasar(n: ast.AST) -> bool:
        """Si lo que da es, uno a uno, lo que se le ha dado: " ".join(map(str, v)), sí; sum(v), no."""
        if isinstance(n, ast.Call):
            f = ast.unparse(n.func).replace("std.", "")
            return f in ("map", "str", "list", "tuple", "int", "float", "iter", "print", "to_string") or f in ("max", "min") and len(n.args) > 1 or isinstance(n.func, ast.Attribute) and n.func.attr in ("join", "top", "write", "str")
        return not isinstance(n, (ast.GeneratorExp, ast.ListComp)) or not any(g.ifs for g in n.generators)

    def frase(self, linea: int) -> str:
        """La instrucción que empieza ahí, aunque siga en otras líneas."""
        s = self.c.limpio.split("\n")
        i, junta, real = linea - 1, "", ""
        while i < len(s) and i < linea + 9:
            junta += s[i] + "\n"
            real += self.c.lineas[i] + "\n"
            if sum(junta.count(x) for x in "([{") <= sum(junta.count(x) for x in ")]}") + (0 if self.py else junta.rstrip().endswith("{")) and (self.py or re.search(r"[;{}]\s*$", junta)):
                break
            i += 1
        return real

    def _cosas(self, linea: int) -> List[str]:
        real = self.frase(linea)
        if self.py:
            try:
                arbol = ast.parse(re.sub(r"^\s*(?:el)?if\b(.*):\s*$|^\s*(?:for|while)\b.*:\s*$|^\s*else\s*:\s*$", "pass", real.strip()) or "pass")
            except SyntaxError:
                return []
            res: List[str] = []
            for n in ast.walk(arbol):
                if isinstance(n, ast.Call) and (isinstance(n.func, ast.Name) and n.func.id == "print" or isinstance(n.func, ast.Attribute) and n.func.attr in ("write", "append")):
                    for a in n.args:
                        a = a.value if isinstance(a, ast.Starred) else a
                        partes = [v.value for v in a.values if isinstance(v, ast.FormattedValue)] if isinstance(a, ast.JoinedStr) else [a]
                        res += [ast.unparse(x) for x in partes]
                elif isinstance(n, (ast.Assign, ast.AugAssign, ast.Return)) and n.value is not None:
                    res.append(ast.unparse(n.value))
            return res
        limpio = re.sub(_TEXTO, lambda x: x[0][0] + " " * (len(x[0]) - 2) + x[0][-1] if x[0][0] in "'\"" else " " * len(x[0]), real, flags=re.S)
        m = re.search(r"\b(?:cout|cerr|out|os|fout|ss)\b\s*<<", limpio)
        if m:
            return self._parte(real, limpio, m.end(), "<<")
        m = re.search(r"\b(?:printf|puts|putchar)\s*\(", limpio) or re.search(r"\.(?:push_back|push|emplace_back|append)\s*\(", limpio)
        if m:
            return self._parte(real, limpio, m.end(), ",")
        m = re.search(r"(?<![=!<>+\-*/%&|^])=(?!=)|\breturn\b", limpio)
        return self._parte(real, limpio, m.end(), "\0") if m else []

    @staticmethod
    def _parte(real: str, limpio: str, desde: int, por: str) -> List[str]:
        """Desde ahí hasta que acaba la instrucción, partido por `por`, menos lo que va entre paréntesis."""
        res, hondo, ini, i = [], 0, desde, desde
        while i < len(limpio):
            if limpio[i] in "([{":
                hondo += 1
            elif limpio[i] in ")]}":
                hondo -= 1
            if hondo < 0 or not hondo and limpio[i] == ";":
                break
            if not hondo and limpio.startswith(por, i):
                res.append(real[ini:i])
                i += len(por)
                ini = i
                continue
            i += 1
        res.append(real[ini:i])
        return [x.strip() for x in res if x.strip() and not re.fullmatch(r"\s*(?:endl|\"[^\"]*\"|'[^']*'|fixed|flush|setprecision\(.*\)|setw\(.*\))\s*", x)]

    # ── de quién es un dato ───────────────────────────────────────────────────
    def busca(self, linea: int, k: int, dato: str, va: int) -> Optional[Tuple[str, ast.AST, Estado]]:
        """Qué trozo de lo que escribe esa línea en el paso k vale `dato`. `va`: cuál es, de los que escribe en ese paso."""
        self.k = k
        for e in (Estado(self.t, k), Estado(self.t, k + 1)):              # tal como estaba antes y, si es de lo que cambia, como queda
            for texto, n in self.trozos(linea):
                v = self.valor(n, e)
                if self.es(v, dato) and not isinstance(n.operand if isinstance(n, ast.UnaryOp) else n, ast.Constant):
                    if isinstance(n, ast.Call) and len(n.args) == 1 and ast.unparse(n.func) in ("max", "min"):
                        i = self.valor(n.args[0], e).index(v)             # de max(dp) interesa cuál de ellos es
                        return texto, ast.Subscript(value=n.args[0], slice=ast.Constant(value=i), ctx=ast.Load()), e
                    return texto, n, e
                if isinstance(v, list) and va < len(v) and self.es(v[va], dato):
                    m = ast.Subscript(value=n, slice=ast.Constant(value=va), ctx=ast.Load())
                    return f"{texto}[{va}]", m, e
        return None

    def donde(self, n: ast.AST, e: Estado) -> Optional[Tuple[str, List[Any]]]:
        """dist[v] → ("dist", [3]): cómo se llama en la traza, y en qué casilla."""
        camino: List[Any] = []
        while True:
            if isinstance(n, (ast.Name, ast.Attribute)):
                k = e.nombre(ast.unparse(n))
                if k is not None:
                    return self.en_la_que_recorre(k, e) or (k, []) if not camino else (k, camino[::-1])
            if isinstance(n, ast.Call) and (len(n.args) == 1 and ast.unparse(n.func) == "len" or isinstance(n.func, ast.Attribute) and n.func.attr in ("size", "length") and not n.args):
                camino.append(TAMANO)
                n = n.args[0] if n.args else n.func.value                 # type: ignore[attr-defined]
                continue
            if self.py and isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args:
                x, v = self.valor(n.args[0], e), self.valor(n.func.value, e)
                if not isinstance(v, dict) or not isinstance(x, (int, str)) or str(x) not in v:
                    return None
                camino.append(x)
                n = n.func.value
                continue
            if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice) and camino and isinstance(camino[-1], int):      # d[1:][2] es d[3]
                de = self.valor(n.slice.lower, e) if n.slice.lower is not None else 0
                if not isinstance(de, int) or de < 0:
                    return None
                camino[-1] += de
                n = n.value
            elif isinstance(n, ast.Subscript):
                i = self.valor(n.slice, e)
                if i is NADA or not isinstance(i, (int, str)):
                    return None
                camino.append(i)
                n = n.value
            elif isinstance(n, ast.Attribute):
                camino.append(n.attr)
                n = n.value
            else:
                return None

    def en_la_que_recorre(self, x: str, e: Estado) -> Optional[Tuple[str, List[Any]]]:
        """for (int x : v) cout << x: el dato no es de x, es de v[2]."""
        for p in reversed(self.pasos[:self.k + 1]):
            if x in p.get("cambia", {}):
                for l, vuelta in p.get("vueltas", ()):
                    for n, d in self.t["variables"].items():
                        if any(x in v["nombres"] and v["lineas"][0] == l and v.get("orden", ["0", 1]) == ["0", 1] and not v.get("fila") for v in d.get("vueltas", ())):
                            suya = e.v.get(n)
                            if isinstance(suya, (list, str)) and vuelta <= len(suya) and suya[vuelta - 1] == e.v.get(x):
                                return n, [vuelta - 1]
                return None
        return None

    def historia(self, nombre: str, camino: List[Any], k: int) -> List[Tuple[int, int, Any]]:
        """Los valores que ha ido teniendo hasta el paso k: (en qué paso, qué línea se lo dio, cuál). Desde que nació la última vez."""
        res: List[Tuple[int, int, Any]] = []
        fuera: List[Tuple[int, int, Any]] = []                            # mientras corre otra función no se ve, y luego vuelve
        for j, p in enumerate(self.pasos[:k + 1]):
            if nombre in p.get("quita", ()) and j < k:
                res, fuera = [], res
            if nombre in p.get("vuelven", ()) and not res:
                res = fuera
            if nombre in p.get("cambia", {}):
                v = p["cambia"][nombre]
                for c in camino:
                    v = len(v) if c is TAMANO and isinstance(v, (list, dict, str)) else v[c] if isinstance(v, (list, str)) and isinstance(c, int) and -len(v) <= c < len(v) else v.get(str(c), NADA) if isinstance(v, dict) else NADA
                if v is NADA:
                    res = []
                elif not res or res[-1][2] != v:
                    res.append((j, p.get("tras") or (p.get("salta") or [p.get("linea", 0)])[0], v))
        return res

    def dice(self, dato: str, k: int, va: int) -> Optional[Dict[str, Any]]:
        linea = self.pasos[k].get("tras")
        if not linea or "salta" in self.pasos[k]:
            return None
        que, primera, self.donde_se_ve = f"Sobra el «{corto(dato)}»: " if not self.espera else f"El «{corto(dato)}» ", linea, k
        for _ in range(5):                                                # res.append(mejor): si es una copia, lo que interesa es de quién
            hay = self.busca(linea, k, dato, va)
            if not hay:
                break
            texto, n, e = hay
            sale = self.devuelve(n)
            if sale is not None:                                          # print(resuelve()): lo que cuenta es lo que hay en su return
                de = {"mensaje": f"{que}lo devuelve {corto(self.pasos[sale]['llamada']['texto'].split(' → ')[0])}, en el paso {sale + 1}", "linea": self.pasos[sale]["linea"], "paso": sale}
                linea, k, va = self.pasos[sale]["linea"], sale, 0
                if not self.busca(linea, k, dato, va):
                    return de
                continue
            sitio = self.donde(n, e)
            if sitio is None:
                return self.de_una_suma(que, n, e, k) or self.de_una_cuenta(f"{que}es {texto}", n, e, linea, k)
            extremo = re.match(r"(?:\*\s*)?(?:std\s*::\s*)?(max|min)(?:_element)?\s*\(", texto) if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) else None
            quien = self.escribe(texto, n, sitio)
            h = self.historia(*sitio, k)
            if not h:
                break
            j, da, _ = h[-1]
            copia = self.busca(da, j, dato, 0) if da and da != linea and TAMANO not in sitio[1] and self.c.guarda(self.base(quien, sitio), da) else None
            if copia and j < k and self.donde(copia[1], copia[2]) not in (None, sitio) and not isinstance(copia[1], ast.BinOp):
                linea, k, va = da, j, 0
                continue
            de_cual = f"el {'mayor' if extremo[1] == 'max' else 'menor'} de {corto(ast.unparse(n.value))}" if extremo and isinstance(n, ast.Subscript) else ""
            suyo = de_cual if de_cual and (self.t["variables"].get(sitio[0]) or {}).get("tipo") == "set" else nombra(quien) + (f", {de_cual}" if de_cual else "")      # en un conjunto no hay s[0]
            return self.de_una_variable(f"{que}es {suyo}", quien, sitio, h, k)
        return self.de_un_texto(que, linea, k, dato) if primera == linea else None

    def falta(self, k: int, va: int) -> Optional[Dict[str, Any]]:
        """Hasta ahí va bien, pero falta uno: si en la línea que ha escrito el de al lado el siguiente es ese, es que el bucle no llega. `va`: 1 si falta el último, -1 si es el primero."""
        linea = self.pasos[k].get("tras")
        for e in (Estado(self.t, k), Estado(self.t, k + 1)):
            for texto, n in self.trozos(linea) if linea and "salta" not in self.pasos[k] else ():
                if not isinstance(n, ast.Subscript) or isinstance(n.slice, ast.Slice):
                    continue
                v, i = self.valor(n.value, e), self.valor(n.slice, e)
                if isinstance(v, list) and type(i) is int and 0 <= i + va < len(v) and self.es(v[i + va], self.espera):
                    falta = f"{corto(ast.unparse(n.value))}[{i + va}]"
                    return {"mensaje": f"Falta el «{corto(self.espera)}», que es {falta}: la línea {linea} " + (f"se para en {i}. ¿No debería seguir?" if va > 0 else f"empieza en {i}. ¿No debería empezar antes?"), "linea": linea, "paso": k}
        return None

    def elige(self, linea: int, dato: str) -> Tuple[str, bool]:
        """De (a > b ? "SI" : "NO"), si ha salido uno de los dos: la condición, y si se ha cumplido."""
        for x in self._cosas(linea):
            if self.py:
                n = _lee(x, True)
                trozos = [(ast.unparse(h.test), ast.unparse(h.body), ast.unparse(h.orelse)) for h in ast.walk(n) if isinstance(h, ast.IfExp)] if n is not None else []
            else:
                while x.startswith("(") and _cierra(re.sub(_TEXTO, lambda m: "_" * len(m[0]), x, flags=re.S), 0) == len(x) - 1:
                    x = x[1:-1].strip()
                m = re.match(r"([^?\"']+)\?((?:\"[^\"]*\"|'[^']*'|[^:?\"'])+):((?:\"[^\"]*\"|'[^']*'|[^?\"'])+)$", x)
                trozos = [(m[1].strip(), m[2].strip(), m[3].strip())] if m else []
            for cond, si, no in trozos:
                cual = [dato in y.strip("'\"").replace("\\n", " ").split() for y in (si, no)]
                if cual[0] != cual[1]:
                    return _sin_dobles(cond), cual[0]
        return "", False

    def con_que(self, cond: str, linea: int, vale: bool, k: int) -> str:
        """Lo que mira esa condición la última vez, hasta el paso k, que ha dado `vale`: «: n > 5, con n = 3»."""
        n, j = self.lee_condicion(cond) if cond and len(cond) <= 40 else None, next((j for j in range(k, -1, -1) if [linea, vale] in self.pasos[j].get("si", [])), None)
        r = self.de_una_cuenta(f": {cond}", n, Estado(self.t, j), linea, k, sola=False) if n is not None and j is not None else None
        return r["mensaje"] if r else ""

    def lee_condicion(self, cond: str) -> Optional[ast.AST]:
        return _lee(cond if self.py else re.sub(r"!(?!=)", " not ", cond.replace("&&", " and ").replace("||", " or ")).strip(), self.py)

    def de_un_texto(self, que: str, linea: int, k: int, dato: str) -> Optional[Dict[str, Any]]:
        """cout << "NO", o cout << (ok ? "SI" : "NO"): lo que cuenta es la condición."""
        i = self.c.de_que_if(linea)
        vez = next((v for l, v in reversed(self.pasos[k].get("si", [])) if l == i), None)
        elige, cumple = self.elige(linea, dato)
        cond = elige or (self.c.condicion(i) if i is not None and vez is not None else "")
        x = re.fullmatch(r"(?:!|not\s)?\s*([\w.]+(?:\[\w+\])?)", cond.strip())
        if x:                                                             # if (ok): por qué vale eso ok
            n, e = _lee(x[1], self.py), Estado(self.t, k)
            v, sitio = self.valor(n, e), self.donde(n, e)                 # type: ignore[arg-type]
            h = self.historia(*sitio, k) if sitio and v is not NADA and isinstance(v, (bool, int)) else []
            if h:
                j, da, _ = h[-1]
                vale = str(v) if self.py else str(v).lower()
                return {"mensaje": f"{que}sale porque {nombra(self.escribe(x[1], n, sitio))} {'es' if isinstance(v, bool) else 'vale'} {vale}, " + ("y ese valor se lo da" if len(h) > 1 else "que no ha cambiado desde") + f" la línea {da}" + (f", en el paso {j + 1}" if len(h) > 1 else ""),      # type: ignore[arg-type, index]
                        "linea": da, "paso": j}
        if elige:                                                         # y si es una cuenta, cuánto vale lo que lleva
            n, porque = self.lee_condicion(elige), f"{que}sale porque {corto(elige)} {'sí' if cumple else 'no'} se cumple"
            j = self.devuelve(n.operand if isinstance(n, ast.UnaryOp) else n) if n is not None else None
            if j is not None:                                             # es_primo(n) ? "SI" : "NO"
                llama = self.pasos[j]["llamada"]
                return {"mensaje": f"{que}sale porque {corto(llama['texto'].split(' → ')[0])} devuelve {llama.get('valor') or 'eso'}, en el paso {j + 1}", "linea": self.pasos[j]["linea"], "paso": j}
            return (self.de_una_cuenta(porque, n, Estado(self.t, k), linea, k) if n is not None else None) or {"mensaje": porque, "linea": linea, "paso": k}
        if vez is not None and i != linea and i is not None:
            dice = f"{que}lo escribe la línea {linea}, porque la condición de la línea {i} {'sí' if vez else 'no'} se cumple"
            return {"mensaje": dice + self.con_que(cond, i, vez, k), "linea": linea, "paso": k}
        escriben = [l for l in self.c.limpio.split("\n") if re.search(r"\bcout\b|\bprintf\b|\bputs\b|\bprint\s*\(|\bwrite\s*\(", l)]
        return {"mensaje": f"{que}lo escribe la línea {linea}", "linea": linea, "paso": k} if len(escriben) > 1 else None

    @staticmethod
    def escribe(texto: str, n: ast.AST, sitio: Tuple[str, List[Any]]) -> str:
        """dist[v] → dist[3]"""
        camino = sitio[1]
        if re.search(r"\.\s*(?:top|front|back|r?begin)\s*\(\s*\)$", texto):
            return texto
        if camino and isinstance(n, ast.Name):                            # la x de for (int x : v)
            return f"{sitio[0].replace('[]', '')}[{camino[0]}]"
        if not camino or not isinstance(n, ast.Subscript):
            return texto
        base: ast.AST = n
        while isinstance(base, ast.Subscript):
            base = base.value
        return corto(ast.unparse(base) + "".join(f"[{c!r}]" if isinstance(c, str) and not c.isidentifier() or isinstance(c, int) else f"[{c}]" for c in camino))

    def de_una_suma(self, que: str, n: ast.AST, e: Estado, k: int) -> Optional[Dict[str, Any]]:
        """print(sum(a)), print(len(set(a))): quién le ha dado a la lista lo que tiene."""
        if not isinstance(n, ast.Call) or len(n.args) != 1 or ast.unparse(n.func) not in ("sum", "len"):
            return None
        x, suma = n.args[0], ast.unparse(n.func) == "sum"
        if not suma:
            if not isinstance(x, ast.Call) or ast.unparse(x.func) != "set" or len(x.args) != 1:
                return None
            x = x.args[0]
        sitio = self.donde(x, e)
        h = self.historia(*sitio, k) if sitio else []
        if not h:
            return None
        j, da, _ = h[-1]
        return {"mensaje": f"{que}es {'la suma de' if suma else 'cuántos distintos hay en'} {corto(ast.unparse(x))}, " + (f"que sale de la línea {da}" if len({q[1] for q in h}) == 1 else f"y lo último que le cambia es de la línea {da}, en el paso {j + 1}"), "linea": da, "paso": j}

    def de_una_cuenta(self, es: str, n: ast.AST, e: Estado, linea: int, k: int, sola: bool = True) -> Optional[Dict[str, Any]]:
        """`es`: cómo empieza la frase, «El «7» es a + b»: con cuánto valen a y b. `sola`: si solo hay una variable, también quién le ha dado ese valor."""
        if self.py and isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args:
            x = self.valor(n.args[0], e)
            return {"mensaje": f"{es}: en {corto(ast.unparse(n.func.value))} no está {x!r}", "linea": linea, "paso": k} if isinstance(x, (int, str)) else None
        van: Dict[str, Tuple[str, ast.AST]] = {}
        mira = [n]
        while mira:                                                       # solo lo de más fuera: de g[i][j], g[i][j]
            h = mira.pop(0)
            if isinstance(h, (ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp, ast.Lambda)):      # la x de ahí no es la x del programa
                continue
            if isinstance(h, (ast.Name, ast.Subscript, ast.Attribute, ast.Call)) and h is not n:
                v = self.valor(h, e)
                if isinstance(v, (int, float, str)) and not isinstance(v, bool) and ast.unparse(h) not in self.t.get("constantes", {}) and not re.fullmatch(r"[A-Z][A-Z\d_]+", ast.unparse(h)):
                    van[ast.unparse(h)] = numero(v) if isinstance(v, int) else str(v), h
                if v is not NADA:
                    continue
            mira += [x for x in ast.iter_child_nodes(h) if isinstance(x, ast.expr)]
        if not van or len(van) > 4:
            return None
        cosas = [f"{nombra(x)} = {v}" for x, (v, _) in van.items()]
        es += ", con " + (", ".join(cosas[:-1]) + " y " if len(cosas) > 1 else "") + cosas[-1]
        sitio = self.donde(next(iter(van.values()))[1], e) if len(van) == 1 and sola else None
        h_ = self.historia(*sitio, k) if sitio else []
        if h_ and sitio:                                                  # solo hay una: también, de dónde sale
            return self.de_una_variable(es, next(iter(van)), sitio, h_, k)
        return {"mensaje": es, "linea": linea, "paso": k}

    @staticmethod
    def base(quien: str, sitio: Tuple[str, List[Any]]) -> str:
        """De d[3], d; y de v.size(), v."""
        return re.sub(r"\.(?:size|length)$|^len$", "", re.split(r"[\[(]", quien)[0].replace("->", ".")) or sitio[0]

    def de_una_variable(self, es: str, quien: str, sitio: Tuple[str, List[Any]], h: List[Tuple[int, int, Any]], k: int) -> Dict[str, Any]:
        """`es`: cómo empieza la frase, «El «40» es rooms»."""
        x = self.base(quien, sitio)
        j, da, v = h[-1]
        otra_vez = self.no_vuelve_a_empezar(x, sitio, h)
        if otra_vez:
            return {"mensaje": f"{es}. {otra_vez}", "linea": da, "paso": j}
        if (x, da) in self.c.cuentan:                                     # la i de un for: ya se sabe de dónde sale
            return {"mensaje": es, "linea": self.pasos[k].get("tras") or da, "paso": k}
        cambian = h[1:]
        if not cambian:
            tope = self.no_puede(x, da, v)
            if tope:
                return {"mensaje": f"{es}, que en la línea {da} empieza en {numero(v) if isinstance(v, int) else v}, {tope}", "linea": da, "paso": j}
            nunca = self.no_se_cumple(x, da)
            return {"mensaje": f"{es}, que " + (f"no ha cambiado desde la línea {da}{nunca}" if nunca or [l for l in self.c.cambian(x) if l != da] else f"sale de la línea {da}"), "linea": da, "paso": j}
        suman = [b[2] - a[2] for a, b in zip(h, cambian) if isinstance(a[2], (int, float)) and isinstance(b[2], (int, float))]
        if len({q[1] for q in cambian}) == 1 and len(cambian) > 1:
            if len(suman) == len(cambian) and set(suman) in ({1}, {-1}) and self.c.de_uno_en_uno(x, da):
                if not sitio[1] and self.en_todas(da):                    # en cuantos[x] += 1, cada vuelta es de una casilla
                    return {"mensaje": f"{es}, y la línea {da} le {'suma' if suman[0] > 0 else 'resta'} 1 en todas las vueltas, sin mirar nada antes: ¿no debería ser solo en algunas?", "linea": da, "paso": cambian[0][0]}
                return {"mensaje": f"{es}, y la línea {da} le {'suma' if suman[0] > 0 else 'resta'} 1, y lo ha hecho {len(cambian)} veces" + (" o más" if self.a_saltos else ""), "linea": da, "paso": j}
            falta = self.se_deja(x, da, [q[0] for q in cambian])
            if falta:
                return {"mensaje": f"{es}, y la línea {da} {falta}", "linea": da, "paso": cambian[0][0]}
            return {"mensaje": f"{es}: la línea {da} lo ha cambiado {len(cambian)} veces" + (" o más" if self.a_saltos else "") + f", y la última ha sido en el paso {j + 1}", "linea": da, "paso": j}
        return {"mensaje": f"{es}, y ese valor se lo da la línea {da}, en el paso {j + 1}", "linea": da, "paso": j}

    # ── sospechas ─────────────────────────────────────────────────────────────
    def en_todas(self, linea: int) -> bool:
        """¿Se cambia en todas las vueltas de los for en los que está, sin un if, un break o un continue que lo decida?"""
        dentro = [b for b in self.c.bucles if b[0] < linea <= b[1] or b[0] == linea == b[1]]
        if not dentro or not all(b[2] for b in dentro) or self.c.de_que_if(linea, dentro[0][0]) is not None:
            return False
        antes = "\n".join(self.c.limpio.split("\n")[dentro[0][0] - 1:linea - 1])
        return not re.search(r"\b(?:continue|break|return)\b", antes) and not re.search(r"\?|\bif\b", self.c.limpio.split("\n")[linea - 1])

    def no_puede(self, x: str, da: int, v: Any) -> str:
        """mn = 0 y luego mn = min(mn, a[i]): si todos son mayores, se queda en 0."""
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not _numerico(self.espera) or float(self.espera) == v:
            return ""
        n, sube = re.escape(x), float(self.espera) > v
        for l in self.c.cambian(x):
            if l == da:
                continue
            m = re.search(rf"(?<![\w.])({n}(?:\[[^=]*?\])*)=(?:std::)?(min|max)\(.*(?<![\w.])\1(?![\w\[])", re.sub(r"\s", "", self.c.limpio.split("\n")[l - 1]))
            i = self.c.de_que_if(l)
            c = re.search(rf"(<|>)=?\s*{n}\s*$|^\s*{n}\s*(<|>)", self.c.condicion(i)) if not m and i is not None else None      # if (a[i] < mn) mn = a[i]
            cual = m[2] if m else ("min" if (c[1] == "<" if c[1] else c[2] == ">") else "max") if c else ""
            if cual == ("min" if sube else "max"):
                return f"y la línea {l} se queda con el {'menor' if sube else 'mayor'}: de ahí no puede {'subir' if sube else 'bajar'}. ¿No debería empezar con {'un número muy grande' if sube else 'uno muy pequeño'}, o con el primero?"
        return ""

    def se_deja(self, x: str, linea: int, pasos: List[int]) -> str:
        """for (int i = 1; i < n; i++) s += a[i]: a[0] no se suma nunca. Solo el primero o el último, que es donde se falla."""
        n = re.escape(x)
        suma = re.search(rf"(?<![\w.]){n}\s*(?:\+=|=\s*{n}\s*\+)\s*([^;]+)", self.c.limpio.split("\n")[linea - 1])
        dentro = [b for b in self.c.bucles if b[0] <= linea <= b[1]]
        if not suma or self.a_saltos or not dentro or self.c.de_que_if(linea, dentro[0][0]) is not None:
            return ""
        arbol = _lee(suma[1].strip(), self.py)
        listas = [q for q in ast.walk(arbol) if isinstance(q, ast.Subscript)] if arbol is not None else []
        if len(listas) != 1 or not isinstance(listas[0].value, ast.Name) or isinstance(listas[0].slice, ast.Slice):
            return ""
        vistos, e, hecho, a = set(), Estado(self.t, 0), 0, listas[0]
        for j in pasos:
            for p in self.pasos[hecho:j]:
                e.pasa(p)
            hecho = j
            vistos.add(self.valor(a.slice, e))
        nombre = e.nombre(a.value.id)                                     # type: ignore[attr-defined]
        v = e.v.get(nombre) if nombre else None
        if not isinstance(v, list) or not 3 <= len(v) < 64 or e.mide.get(nombre or "", 0) not in (0, len(v)):
            return ""
        faltan = [i for i, q in enumerate(v) if i not in vistos and q != 0]
        if len(faltan) != 1 or faltan[0] not in (0, len(v) - 1) or not isinstance(v[faltan[0]], (int, float)) or len(vistos) < 2:
            return ""
        i, cual = faltan[0], corto(ast.unparse(a))
        return f"va sumando {cual}, pero nunca {a.value.id}[{i}], que vale {numero(v[i]) if isinstance(v[i], int) else v[i]}: ¿no debería {'empezar en' if not i else 'llegar hasta'} {i}?"      # type: ignore[attr-defined]

    def no_se_cumple(self, x: str, da: int) -> str:
        """Lo que la cambiaría está detrás de una condición que no se ha cumplido nunca."""
        for l in self.c.cambian(x):
            i = self.c.de_que_if(l) if l != da else None
            veces = [v for p in self.pasos for n, v in p.get("si", ()) if n == i] if i else []
            dentro = [b for n, a, b in self.c.ifs if n == i and a <= l <= b]
            es_else = i is not None and any(n == i and a <= l <= b for n, a, b in self.c.ifs[1:] if (n, a, b) != next(q for q in self.c.ifs if q[0] == i))
            if veces and dentro and not es_else and not any(veces) and not self.a_saltos:
                return f": la cambiaría la línea {l}, pero la condición de la línea {i} no se ha cumplido nunca" if i != l else f": la condición de la línea {i} no se ha cumplido nunca"
        return ""

    def no_vuelve_a_empezar(self, x: str, sitio: Tuple[str, List[Any]], h: List[Tuple[int, int, Any]]) -> str:
        """Un bucle con un caso en cada vuelta, y algo que sigue con lo del caso anterior."""
        datos = self.entrada.split()
        primera = self.entrada.strip().split("\n")[0].split()
        if len(primera) != 1 or not primera[0].isdigit() or not 2 <= int(primera[0]) <= 1000 or len(datos) - 1 < 2 * int(primera[0]):
            return ""
        k, linea = self.donde_se_ve, self.pasos[self.donde_se_ve].get("tras", 0)
        for b in self.c.bucles:
            if not re.search(r"\bwhile\s*\(\s*(?:--\s*\w+|\w+\s*--)\s*(?:>\s*0\s*)?\)|\bfor\s+_\w*\s+in\s+range\(|\bfor\b.*(?:<=?|range\()\s*(?:t|T|q|casos|tc|cases|tests?)\b", self.c.limpio.split("\n")[b[0] - 1]):
                continue
            dentro = {p.get("tras", 0) for p in self.pasos if b[0] <= p.get("tras", 0) <= b[1]}
            empieza = min(dentro, default=0)                              # la primera línea que hace algo en cada vuelta: la del bucle, si cambia t, o la que lee
            nivel = min((p.get("nivel", 0) for p in self.pasos if p.get("tras") == empieza), default=0)
            vueltas = [j for j, p in enumerate(self.pasos[:k]) if p.get("tras") == empieza and p.get("nivel", 0) == nivel and "llamada" not in p]
            if len(vueltas) < 2 or not b[0] <= linea <= b[1] and self.pasos[k].get("nivel", 0) <= nivel:      # se escribe al acabar todos
                continue
            uno, este = (next((q[2] for q in reversed(h) if q[0] <= j), NADA) for j in (vueltas[0], vueltas[-1]))
            luego = [q for q in h if q[0] > vueltas[-1]]
            if uno is NADA or este is NADA or uno == este or luego and not self.c.acumula(x, luego[0][1]):
                return ""
            return f"Pero al empezar este caso ya valía {este if not isinstance(este, int) else numero(este)}, de los anteriores: ¿falta volver a empezar en cada uno?" if isinstance(este, (int, float, str)) else ""
        return ""


# ── Al leer y al escribir ─────────────────────────────────────────────────────
def _con_texto_de_mas(da: List[str], b: List[str], t: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """«Dame n: 6» en lugar de «6»: la respuesta está bien, y sobra lo que se dice con ella."""
    sobra, i = [], 0
    for x in da:
        if i < len(b) and _igual(x, b[i]):
            i += 1
        else:
            sobra.append(x)
    textos = [(k, m[0][1:-1]) for k, l in enumerate(t["codigo"], 1) if re.search(r"\b(?:cout|printf|puts|print|write|input)\b", l) for m in re.finditer(r'"(?:\\.|[^"\\])*"|' + r"'(?:\\.|[^'\\])*'", l)]
    if i < len(b) or not sobra or any(_numerico(x) or not any(x in s for _, s in textos) for x in sobra) or {x.upper() for x in sobra} <= {"YES", "NO", "SI", "SÍ", "POSSIBLE", "IMPOSSIBLE"}:
        return None                                                       # un NO y luego un SI es otra cosa: no ha parado
    linea = next(k for k, s in textos if sobra[0] in s)
    pregunta = t["lenguaje"] != "cpp" and re.search(r"\binput\s*\(\s*[rf]?[\"']", t["codigo"][linea - 1])
    paso = next((k for k, p in enumerate(t["pasos"]) if p.get("tras") == linea), None)
    return {"mensaje": f"La respuesta está bien, pero sobra «{corto(' '.join(sobra))}»: " + (f"input() también escribe lo que lleva dentro, y el juez lo ve. En la línea {linea}, input() a secas" if pregunta else "el juez solo quiere los datos"),
            **({} if paso is None else {"linea": linea, "paso": paso})}

def _a_medio_leer(t: Dict[str, Any], entrada: str) -> Optional[Dict[str, Any]]:
    """cin >> s coge una palabra, y un char, una letra: si lo que queda sin leer es el resto de esa línea, es por eso."""
    sobra, e = (t.get("lectura") or {}).get("sobra", ""), entrada.strip()
    if t["lenguaje"] != "cpp" or not sobra or not e.endswith(sobra):
        return None
    antes = e[:-len(sobra)]
    if not antes or "\n" in antes[len(antes.rstrip()):]:                  # la línea se ha leído entera
        return None
    s = _limpio(t).split("\n")
    k = next((k for k in range(len(t["pasos"]) - 1, -1, -1) if re.search(r"\bcin\s*>>", s[(t["pasos"][k].get("tras") or 1) - 1])), None)
    if k is None:
        return None
    linea = t["pasos"][k]["tras"]
    m = re.search(r">>\s*([A-Za-z_]\w*)\s*;[^>]*$", s[linea - 1])
    if not m or m[1] not in t["variables"]:
        return None
    texto, vale, leido = t["variables"][m[1]].get("tipo") == "str", t["pasos"][k].get("cambia", {}).get(m[1]), antes.split()[-1]
    if not texto and isinstance(vale, str) and len(vale) == 1 and not antes[-1].isspace():
        return {"mensaje": f"{m[1]} es un char, y solo coge una letra: de «{corto(leido + sobra.split()[0])}», la «{leido[-1]}». ¿Un int, o un string?", "linea": linea, "paso": k, "lee": True}
    if texto and antes[-1].isspace():
        return {"mensaje": f"cin >> {m[1]} solo lee hasta el primer espacio, «{corto(leido)}», y en esa línea queda «{corto(sobra.split(chr(10))[0])}»" + (f": getline(cin, {m[1]}) la lee entera" if sobra[0].isalpha() else " sin leer"), "linea": linea, "paso": k, "lee": True}
    return None


def por_que_no_es(t: Dict[str, Any], espera: str, entrada: str = "") -> Optional[Dict[str, Any]]:
    """{"mensaje", "linea", "paso"}, con el paso contando desde 0. None si no hay nada que decir."""
    da = t["salida"]
    if t["error"] or t.get("truncada") or not da.strip() or not espera.strip() or re.match(r"\s*\[", espera) or len(da.split()) == len(espera.split()) and all(map(_igual, da.split(), espera.split())):
        return None
    van = [(p, q) for p, q in zip(da.split(), espera.split()) if not _igual(p, q)]
    if van and len(da.split()) == len(espera.split()) and all(re.fullmatch(r"-?\d+", p) and "." in q and _numerico(q) and int(float(q)) == int(p) for p, q in van):
        c = _Codigo(t)
        s = c.limpio if c.py else re.sub(r"^[ \t]*#[^\n]*", "", c.limpio, flags=re.M)      # <bits/stdc++.h> no es una división
        for m in list(re.finditer(r"([\w.]+(?:\[[^\]]*\]|\(\))*)\s*" + ("//" if c.py else r"(?<![/*])/(?![/*=])") + r"\s*([\w.]+(?:\[[^\]]*\]|\(\))*)", s))[-1:]:      # cout << s / n, y la media de 1 y 2 es 1.5
            linea = s.count("\n", 0, m.start()) + 1
            return {"mensaje": "Se espera con decimales, y " + (f"// los tira: {m[1]} / {m[2]}" if c.py else f"entre dos enteros, / los tira: (double) {m[1]} / {m[2]}"), "linea": linea,
                    "paso": next((k for k, p in enumerate(t["pasos"]) if p.get("tras") == linea), len(t["pasos"]) - 1)}
    como = _como_se_escribe(da, espera, t["lenguaje"] != "cpp")
    if como:
        return {"mensaje": como}
    datos, b = [(m.start(), m[0]) for m in re.finditer(r"\S+", da)], espera.split()
    de_mas = _a_medio_leer(t, entrada) or _con_texto_de_mas([x for _, x in datos], b, t)
    if de_mas:
        return de_mas
    escrito = lambda pos: next((k for k, p in enumerate(t["pasos"]) if p.get("salida", 0) > pos), None)      # noqa: E731
    faltan = len(b) - len(datos)
    if faltan > 0:                                                        # le falta el principio, o el final, y lo demás está bien
        for va, suyos, que in ((1, b[:-faltan], b[-faltan]), (-1, b[faltan:], b[faltan - 1])):
            if all(_igual(d[1], q) for d, q in zip(datos, suyos)):
                k = escrito(datos[-1 if va > 0 else 0][0])
                return (_Origen(t, entrada, que).falta(k, va) if k is not None else None) or \
                    {"mensaje": "Lo que sale está bien, pero " + (f"falta el {'último' if va > 0 else 'primer'} dato" if faltan == 1 else f"faltan los {faltan} {'últimos' if va > 0 else 'primeros'} datos")}
    i = next((i for i in range(len(datos)) if i >= len(b) or not _igual(datos[i][1], b[i])), None)
    if i is None:
        return None
    pos, dato = datos[i]
    k = escrito(pos)
    if k is None:
        return None
    antes = t["pasos"][k - 1].get("salida", 0) if k else 0
    ya = escrito(datos[i - 1][0]) if i == len(b) and not _numerico(dato) and not _numerico(b[-1]) else None
    de, a = (t["pasos"][q].get("tras", 0) if q is not None else 0 for q in (ya, k))
    if de and a and de != a:                                              # escribe el NO y, como no acaba ahí, luego también el SI
        return {"mensaje": f"Sobra el «{corto(dato)}» de la línea {a}: la línea {de} ya había escrito la respuesta. ¿No tenía que acabar ahí" + (", con un return" if t["lenguaje"] == "cpp" or t["pasos"][ya].get("nivel") else ", con exit()") + "?",
                "linea": de, "paso": ya}
    return _Origen(t, entrada, b[i] if i < len(b) else "").dice(dato, k, sum(antes <= p for p, _ in datos[:i]))
