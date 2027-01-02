"""avisos/cpp.py — los despistes de C++: los que ve el analizador, dichos en castellano, y los que no ve."""
from __future__ import annotations

import re
import sys
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple, Union

import clang.cindex as ci
from clang.cindex import CursorKind as K
from clang.cindex import TypeKind as TK

from . import Aviso, al_llegar, al_pasar, algo_escrito
from .estado import se_salta_otro_igual

# Lo que el analizador no mira si no se le pide.
OPCIONES = ["-Wuninitialized", "-Wsometimes-uninitialized", "-Wself-assign", "-Wfor-loop-analysis", "-Wtautological-overlap-compare", "-Wtautological-unsigned-zero-compare",
            "-Winfinite-recursion", "-Wmisleading-indentation", "-Wunreachable-code-loop-increment", "-Wunreachable-code", "-Wimplicit-fallthrough", "-Wshadow"]

_TEXTO = r'"(?:\\.|[^"\\\n])*"|' + r"'(?:\\.|[^'\\\n])*'" + r"|//[^\n]*|/\*.*?\*/"
_LONG = 32 if sys.platform == "win32" else 64
_ENTEROS = {TK.INT: 32, TK.UINT: 32, TK.LONG: _LONG, TK.ULONG: _LONG, TK.LONGLONG: 64, TK.ULONGLONG: 64, TK.SHORT: 16, TK.USHORT: 16}
_LETRAS = {TK.CHAR_S, TK.CHAR_U, TK.SCHAR, TK.UCHAR}
_DECIMALES = {TK.FLOAT, TK.DOUBLE, TK.LONGDOUBLE}
_FUNCIONES = {K.FUNCTION_DECL, K.CXX_METHOD, K.CONSTRUCTOR, K.FUNCTION_TEMPLATE}

# ── Lo que ve el analizador ───────────────────────────────────────────────────
_LETRA = {"int": "%d", "long long": "%lld", "long": "%ld", "unsigned int": "%u", "unsigned long long": "%llu", "unsigned long": "%lu", "short": "%hd", "double": "%lf", "float": "%f",
          "long double": "%Lf", "char": "%c"}
_OCUPA = {"int": 4, "unsigned int": 4, "long": _LONG // 8, "unsigned long": _LONG // 8, "long long": 8, "unsigned long long": 8, "short": 2, "unsigned short": 2, "char": 1, "unsigned char": 1, "signed char": 1}


def _formato(m: "re.Match[str]", linea: str) -> Optional[str]:
    """format specifies type 'int *' but the argument has type 'long long *'"""
    limpia = lambda t: re.sub(r"\bconst\b|\s+(?=\*)", "", t).strip()      # noqa: E731
    pide, da = limpia(m[2] or m[1]), limpia(m[4] or m[3])
    lee = pide.endswith("*") and "scanf" in linea
    if lee and not da.endswith("*"):
        return "a scanf hay que decirle dónde guardarlo: falta un & delante de la variable"
    a, b = pide.rstrip("*").strip(), da.rstrip("*").strip()
    if _OCUPA.get(a) == _OCUPA.get(b, 0) or a == b:                       # int y unsigned, long y long long: sale lo mismo
        return None
    letra = _LETRA.get(b)
    if lee:
        return f"scanf lee un {a} y la variable es {b}" + (f": con {letra}" if letra else "")
    if "string" in b:
        return "printf no sabe escribir un string: con .c_str(), o con cout"
    return f"printf escribe un {a} y le llega un {b}" + (f": con {letra.replace('%lf', '%f')}" if letra else "")


def _asigna(m: "re.Match[str]", linea: str) -> Optional[str]:
    """if (x = 5). Con una función al otro lado, while (f = bfs()), suele ser adrede."""
    if re.search(r"\bwhile\s*\(\s*[\w.\[\]]+\s*=\s*(?:-?\d+|true|false|'.')\s*\)", linea):
        return "en este while, un solo = guarda en lugar de comparar: ¿era ==?"
    c = re.search(r"\bif\s*\(([^=!<>]*?)(?<![=!<>+\-*/%&|^])=(?!=)([^=]*)", linea)
    return "en este if, un solo = guarda en lugar de comparar: ¿era ==?" if c and not re.match(r"\s*[\w.:]+\s*\(", c[2]) else None


def _nada(m: "re.Match[str]", linea: str) -> Optional[str]:
    if re.search(r"\bcin\s*>>[^;]*,", linea):
        return "cin >> a, b solo lee a: es cin >> a >> b"
    if re.search(r"\bcout\s*<<[^;]*,", linea):
        return "cout << a, b solo escribe a: es cout << a << b"
    if re.search(r"\breturn\b[^;({]*,", linea):
        return "return a, b solo devuelve b: para las dos cosas, {a, b} y un pair"
    if re.search(r"^\s*[\w\]\[.]+\s*[-+*/%]\s*[\w\]\[.()]+\s*;", linea):
        return "esta cuenta no se guarda en ningún sitio"
    f = re.search(r"(?:^|[;{}])\s*([A-Za-z_]\w*)\s*;", linea)
    return f"aquí no se hace nada con {f[1]}. Si es una función, le faltan los paréntesis" if f else None


def _no_llega(m: "re.Match[str]", _: str) -> str:
    return f"un {m[2]} no llega a {m[1]}: esto es siempre {'verdad' if m[3] == 'true' else 'falso'}"


def _no_cambia(m: "re.Match[str]", linea: str) -> str:
    """variables 'i' and 'n' used in loop condition not modified in loop body"""
    ellas = re.findall(r"'(\w+)'", m[1])
    if re.search(r";\s*\)\s*(?:\{|$)", linea):
        return f"a este for le falta el {ellas[0]}++: {ellas[0]} no cambia nunca"
    return f"la condición de este for mira {' y '.join(ellas)}, y no {'cambian' if len(ellas) > 1 else 'cambia'}: ¿el ++ es de otra variable?"


def _potencia(m: "re.Match[str]", _: str) -> str:
    return f"en C++, ^ no es la potencia, sino el xor: {m[1]} vale {m[2]}"


_Dice = Union[str, Callable[["re.Match[str]", str], Optional[str]]]
_VE: List[Tuple[str, str, _Dice]] = [
    ("parentheses", r"using the result of an assignment", _asigna),
    ("parentheses", r"operator '\?:' has lower precedence than '<<'", "solo escribe lo que hay antes del «?»: ponlo entre paréntesis, cout << (a ? b : c)"),
    ("parentheses", r"^([&|^]) has lower precedence than (\S+); \2 will", "«{1}» se hace antes que «{0}»: ponle paréntesis, como en (x {0} 1) {1} 0"),
    ("parentheses", r"chained comparison", "a < x < b no mira las dos cosas: es a < x && x < b"),
    ("logical-not-parentheses", r"", "el «!» solo niega lo de su derecha, y luego compara: ¿!(a == b), o a != b?"),
    ("constant-logical-operand", r"logical '(..)'", "un número suelto detrás de {0} no se compara con nada: es x == 1 {0} x == 2"),
    ("return-type", r"does not return a value in (all|any)|does not return a value", "hay casos en los que esta función acaba sin un return"),
    ("format", r"specifies type '([^']+)'(?: \(aka '([^']+)'\))? but the argument has type '([^']+)'(?: \(aka '([^']+)'\))?", _formato),
    ("format-insufficient-args", r"", "hay más % que variables"),
    ("format-extra-args", r"", "hay más variables que %"),
    ("empty-body", r"(for|while) loop", "el «;» de detrás del {0} lo deja vacío: lo de debajo no se repite"),
    ("empty-body", r"if statement", "el «;» de detrás del if lo acaba ahí: lo de debajo se hace siempre"),
    ("empty-body", r"else clause", "el «;» de detrás del else lo deja vacío: lo de debajo se hace siempre"),
    ("misleading-indentation", r"previous '(\w+)'", "por la sangría parece del {0} de arriba, pero no lo es: faltan las llaves"),
    ("for-loop-analysis", r"variables? (.+?) used in loop condition not modified", _no_cambia),
    ("unreachable-code-loop-increment", r"", "este bucle no da más de una vuelta: siempre se sale en la primera"),
    ("implicit-fallthrough", r"", "al case de arriba le falta un break: después sigue con este"),
    ("shift-count-overflow", r"", "ese desplazamiento no cabe en un int: 1LL << …"),
    ("literal-conversion", r"out of range value from '[^']+' to '([^']+)'", "ese número no cabe en un {0}"),
    ("literal-conversion", r"from '[^']+' to '([^']+)'(?: \(aka '[^']+'\))? changes value from (\S+) to (\S+)", "en un {0} no caben decimales: {1} se queda en {2}"),
    ("constant-conversion", r"to '([^']+)'(?: \(aka '[^']+'\))? changes value from (\S+) to (\S+)", "{1} no cabe en un {0}: se queda en {2}"),
    ("integer-overflow", r"", "la cuenta se pasa de lo que cabe en un int: empieza por 1LL * …"),
    ("xor-used-as-pow", r"result of '([^']+)' is (-?\d+)", _potencia),
    ("unused-comparison", r"", "aquí solo se compara, y no se guarda nada: ¿era un solo =?"),
    ("unused-value", r"expression result unused|operand of comma operator has no effect", _nada),
    ("deprecated-comma-subscript", r"", "[i, j] solo mira la j: en C++ es [i][j]"),
    ("tautological-constant-out-of-range-compare", r"type 'bool'", "a < x < b no mira las dos cosas: es a < x && x < b"),
    ("tautological-constant-out-of-range-compare", r"constant (-?\d+) with expression of type '([^']+)'(?: \(aka '[^']+'\))? is always (true|false)", _no_llega),
    ("tautological-overlap-compare", r"evaluate to true", "esto se cumple siempre: ¿&& en lugar de ||?"),
    ("tautological-overlap-compare", r"evaluate to false", "esto no se cumple nunca: ¿|| en lugar de &&?"),
    ("tautological-compare", r"self-comparison", "se compara algo consigo mismo"),
    ("tautological-unsigned-zero-compare", r">= 0 is always true|0 <=", "algo sin signo, como size() o find(), nunca es negativo: esto es siempre verdad"),
    ("tautological-unsigned-zero-compare", r"< 0 is always false|0 >", "algo sin signo, como size() o find(), nunca es negativo: esto es siempre falso"),
    ("self-assign", r"", "se guarda en ella misma, y no cambia nada: ¿falta un this->?"),
    ("self-assign-field", r"", "se guarda en ella misma, y no cambia nada"),
    ("array-bounds", r"index (-?\d+) is past the end of the array \(that has type '[^\[']*\[(\d+)\]", lambda m, _: f"la casilla {m[1]} no existe: tiene {m[2]}, de la 0 a la {int(m[2]) - 1}"),
    ("string-plus-int", r"", "a un texto entre comillas no se le suma un número: string(\"…\") + to_string(…)"),
    ("uninitialized", r"variable '([^']+)' is uninitialized when used here", "{0} se usa antes de darle un valor"),
    ("uninitialized", r"variable '([^']+)' is uninitialized when used within its own initialization", "{0} se usa para calcular su propio valor"),
    ("sometimes-uninitialized", r"variable '([^']+)' is used uninitialized whenever '(if|while|for|switch|&&|\|\||\?:)' (?:condition|loop|case)", "si por aquí no se pasa, {0} se usa sin haberle dado un valor"),
    ("sometimes-uninitialized", r"variable '([^']+)' is used uninitialized whenever", "si por aquí no se pasa, {0} se usa sin haberle dado un valor"),
    ("infinite-recursion", r"", "esta función se llama a sí misma siempre: falta el caso en el que para"),
    ("return-stack-address", r"", "devuelve la dirección de algo que desaparece al acabar la función"),
    ("sizeof-array-argument", r"", "aquí dentro es un puntero: sizeof no dice cuántos hay"),
    ("string-compare", r"", "así se comparan las direcciones, y no los textos: con string, o con strcmp"),
    ("deprecated-array-compare", r"", "así se comparan las direcciones, y no lo que hay dentro"),
    ("pointer-bool-conversion", r"address of function '([^']+)'", "a {0} le faltan los paréntesis: así no se la llama"),
    ("multichar", r"", "entre comillas simples va una sola letra: para un texto, dobles"),
    ("division-by-zero", r"", "división entre cero"),
    ("unsequenced", r"modifications? (?:and access )?to '([^']+)'", "{0} cambia y se usa en la misma cuenta, y no está dicho qué va antes"),
]


def _no_se_llega(p: "_Programa", d: Any) -> Optional[str]:
    """code will never be executed. Si es por lo que hay en un if, el analizador señala un número o un true de la condición: con `if (false)`, o `if (x && 0)`, se quita
    un trozo adrede."""
    letra = lambda i: len(p.codigo.encode()[:i].decode(errors="replace"))      # noqa: E731
    nota = next((q for q in d.children if q.location.file), None)
    if nota is not None:
        k = letra(nota.location.offset)
        ifs = [(m.end() - 1, p.cierra(m.end() - 1)) for m in re.finditer(r"\b(?:if|while)\s*(?:constexpr\s*)?\(", p.limpio[:k])]
        condicion = next((p.limpio[a + 1:b] for a, b in reversed(ifs) if k < b), "0")
        return None if re.search(r"(?:^|&&|\|\||[(!])\s*(?:true|false|0|1)\s*(?:$|&&|\|\||\))", condicion) else "aquí no se entra nunca: lo que lo decide da siempre lo mismo"
    antes = p.limpio[:letra(d.location.offset)]
    if re.search(r"\bwhile\s*\(\s*(?:false|0)\s*\)\s*\{?[^;{}]*$", antes):
        return None
    sale = re.search(r"\b(?:return|break|continue|throw|goto|exit|_Exit|abort|terminate)\b[^;]*;[\s}]*[^;{}]*$", antes)
    return "aquí no se llega nunca" + (": antes ya se ha salido" if sale else "")


def _del_analizador(p: "_Programa", a_medias: bool) -> Iterator[Aviso]:
    """De lo que se queja el analizador, lo que suele ser un fallo. Lo que está dentro de una macro se cuenta donde se usa."""
    lineas = p.codigo.split("\n")
    for d in p.quejas:
        n, que = d.location.line, d.option[2:]
        if que == "return-type" and a_medias:                             # aún no lo ha escrito
            continue
        linea = lineas[n - 1] if 0 < n <= len(lineas) else ""
        if que == "unreachable-code":
            dice_ = _no_se_llega(p, d)
            if dice_:
                yield n, dice_, None
            continue
        for opcion, patron, dice in _VE:
            m = re.search(patron, d.spelling) if opcion == que else None
            if m:
                yield n, re.sub(r"'|\bconst ", "", dice.format(*(g or "" for g in m.groups()))) if isinstance(dice, str) else dice(m, linea), None
                break


# ── Lo que no ve ──────────────────────────────────────────────────────────────
class _Programa:
    def __init__(self, tu: Any, ruta: str, codigo: str) -> None:
        self.tu, self.ruta, self.codigo = tu, ruta, codigo
        self.archivo = ci.File.from_name(tu, ruta)
        # Lo mismo, letra a letra, sin los comentarios ni lo que hay entre comillas.
        self.limpio = re.sub(_TEXTO, lambda m: m[0][0] + " " * (len(m[0]) - 2) + m[0][-1] if m[0][0] in "'\"" else re.sub(r"[^\n]", " ", m[0]), codigo, flags=re.S)
        self.quejas = [d for d in tu.diagnostics if d.severity == 2 and d.option and d.location.file and d.location.file.name == ruta]

    def linea(self, i: int) -> int:
        return self.codigo.count("\n", 0, i) + 1

    def en(self, i: int) -> Any:
        """Lo que hay en la letra `i`, según el analizador."""
        return ci.Cursor.from_location(self.tu, ci.SourceLocation.from_offset(self.tu, self.archivo, len(self.codigo[:i].encode())))

    def tipo(self, i: int) -> Any:
        return self.en(i).type.get_canonical()

    def trozo(self, c: Any) -> Tuple[int, int]:
        """De qué letra a qué letra va."""
        crudo = self.codigo.encode()
        return len(crudo[:c.extent.start.offset].decode(errors="replace")), len(crudo[:c.extent.end.offset].decode(errors="replace"))

    def es_suya(self, c: Any) -> bool:
        """¿Está escrito en el programa, o es de la librería?"""
        d = c.referenced
        return d is None or not d.location.file or d.location.file.name == self.ruta

    def cierra(self, i: int) -> int:
        """Dónde se cierra el paréntesis, el corchete o la llave que se abre en `i`. -1 si no se cierra."""
        abre = self.limpio[i]
        cierra, hondo = {"(": ")", "[": "]", "{": "}"}[abre], 0
        for j in range(i, len(self.limpio)):
            hondo += (self.limpio[j] == abre) - (self.limpio[j] == cierra)
            if hondo == 0:
                return j
        return -1

    def empieza(self, i: int) -> bool:
        """¿Empieza en `i` una instrucción? Detrás de ; { } else, o de los paréntesis de un if o un for: los de (int) v.size() no lo son."""
        antes = self.limpio[:i].rstrip()
        if antes[-1:] != ")":
            return antes[-1:] in ("", ";", "{", "}") or re.search(r"\b(?:else|do)$", antes) is not None
        hondo = 0
        for j in range(len(antes) - 1, -1, -1):
            hondo += (antes[j] == ")") - (antes[j] == "(")
            if hondo == 0:
                return re.search(r"\b(?:if|for|while)\s*$", antes[:j]) is not None
        return False

    def funciones(self) -> Iterator[Tuple[Any, int, int]]:
        """(la función, dónde se abre su llave, dónde se cierra)."""
        for c in self.tu.cursor.get_children():
            if c.location.file and c.location.file.name == self.ruta:
                for f in [c] if c.kind in _FUNCIONES else c.get_children() if c.kind in (K.STRUCT_DECL, K.CLASS_DECL) else []:
                    cuerpo = next((x for x in f.get_children() if x.kind == K.COMPOUND_STMT), None) if f.kind in _FUNCIONES else None
                    if cuerpo is not None:
                        yield (f, *self.trozo(cuerpo))


def _recorta(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= 26 else "…"


def _division(p: _Programa) -> Iterator[Aviso]:
    """double x = a / b, ceil(a / b) y 1/2 * b * h, con enteros: los decimales se pierden al dividir."""
    for m in re.finditer(r"(?<![/*])/(?![/*=])", p.limpio):
        c = p.en(m.start())
        if c.kind != K.BINARY_OPERATOR or c.type.get_canonical().kind not in _ENTEROS:
            continue
        a, b = p.trozo(c)
        cuenta, n = _recorta(p.codigo[a:b]), p.linea(m.start())
        dos = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", p.limpio[a:b])
        if dos and 0 < int(dos[1]) < int(dos[2]):
            yield n, f"{cuenta}, entre enteros, es 0: {dos[1]}.0 / {dos[2]}", None
            continue
        while (de := re.search(r"(\w*)\s*\(\s*$", p.limpio[:a])) and (cierra := re.match(r"\s*\)", p.limpio[b:])):
            if de[1]:
                break
            a, b = de.start(), b + cierra.end()
        if de and cierra and de[1] in ("ceil", "ceill", "ceilf", "round", "lround", "llround"):
            yield n, f"{cuenta} ya tira los decimales antes del {de[1]}: 1.0 * …, o (a + b - 1) / b", None
        elif re.match(r"\s*\*\s*\d+\.", p.limpio[b:]):
            yield n, f"{cuenta} ya tira los decimales, y luego multiplica: pon el 1.0 * delante", None
        elif re.match(r"\s*[;,]", p.limpio[b:]) and (g := re.search(r"[\w\])]\s*[-+*/]?=\s*$", p.limpio[:a])) and p.tipo(p.limpio.index("=", g.start())).kind in _DECIMALES:
            yield n, f"{cuenta} es entre enteros, y tira los decimales antes de guardarlo: 1.0 * …", None


def _letras(p: _Programa) -> Iterator[Aviso]:
    """cout << 'a' + i y cout << toupper(c) escriben un número. Y s += 5 pone la letra número 5."""
    for m in re.finditer(r"<<\s*(?:(?:std)?\s*::\s*)?(to(?:upper|lower))\s*\(", p.limpio):
        if re.match(r"\)\s*(<<|;)", p.limpio[p.cierra(m.end() - 1):]) and not p.es_suya(p.en(m.start(1))):
            yield p.linea(m.start(1)), f"{m[1]} devuelve un número, y es lo que se escribe: char({m[1]}(…))", None
    for m in re.finditer(r"<<\s*\(?([^<>;()?:]*?[^<>;()?:+\s]\s*)([+-])([^<>;()?:+=][^<>;()?:]*?)\)?\s*(?=<<|;)", p.limpio):
        c = p.en(m.start(2))
        h = [next(iter(x.get_children()), x) if x.kind == K.UNEXPOSED_EXPR else x for x in c.get_children()] if c.kind == K.BINARY_OPERATOR and c.type.get_canonical().kind == TK.INT else []
        if any(x.type.get_canonical().kind in _LETRAS for x in h) and (m[2] == "+" or m[3].strip() == "32"):
            yield p.linea(m.start(2)), f"una letra más un número es un número, y es lo que se escribe: char({_recorta(p.codigo[m.start(1):m.end(3)])})", None
    for m in re.finditer(r"\+=\s*([^;=]+);", p.limpio):
        f = p.en(m.start())
        t = f.type.get_canonical()
        if f.spelling != "operator+=" or t.kind != TK.FUNCTIONPROTO or not re.search(r"\bbasic_string<char\b|\bstring\b", t.get_result().spelling) or [x.get_canonical().kind in _LETRAS for x in t.argument_types()] != [True]:
            continue
        tipos = [p.tipo(x.start() + m.start(1)) for x in re.finditer(r"[A-Za-z_]\w*", m[1])]
        if (tipos or re.fullmatch(r"\s*\d+\s*", m[1])) and not any(re.search("char|string", t.spelling) or t.kind in (TK.INVALID, TK.UNEXPOSED) for t in tipos) and "'" not in m[1] and all(int(x) < 32 for x in re.findall(r"\b\d+\b", m[1])) \
                and not (re.fullmatch(r"\w+", m[1].strip()) and re.search(rf"\b{m[1].strip()}\s*=\s*(?:'|getchar|[\w.]+\s*\[)", p.limpio)):
            yield p.linea(m.start()), f"a un string se le suma la letra número {_recorta(p.codigo[m.start(1):m.end(1)])}, y no sus cifras: to_string(…)", None


def _iguales(p: _Programa) -> Iterator[Aviso]:
    """a = b; b = a; no las cambia: las dos se quedan con b. Y for (d = 2; d * d < n; d++), con n % d, no prueba la raíz."""
    for m in re.finditer(r"([A-Za-z_][\w.]*(?:\[[^\[\];=]*\])*)\s*=\s*([A-Za-z_][\w.]*(?:\[[^\[\];=]*\])*)\s*;\s*([^;=]*?)\s*=\s*([^;=]*?)\s*;", p.limpio):
        a, b, c, d = (re.sub(r"\s", "", x) for x in m.groups())
        if a != b and (a, b) == (d, c) and p.empieza(m.start()):
            yield p.linea(m.start(3)), f"{a} ya vale lo que {b}, y las dos se quedan igual: swap({a}, {b})", None
    for m in re.finditer(r"\bfor\s*(\()[^;()]*\b(\w+)\s*=\s*[23]\s*;\s*(?:\2\s*\*\s*(?:1[lL]*\s*\*\s*)?\2\s*<\s*(\w+)|\2\s*<\s*(?:std\s*::\s*)?sqrtl?\s*\(\s*(\w+)\s*\))\s*;", p.limpio):
        i, n = m[2], m[3] or m[4]
        fin = p.cierra(m.start(1))
        cuerpo = p.limpio[fin + 1:_fin_de_frase(p, fin + 1)]
        if fin > 0 and re.search(rf"\b{n}\s*%\s*{i}\b", cuerpo) and not re.search(rf"(\w+)\s*\*\s*\1\s*==\s*{n}\b|\b{n}\s*==\s*(\w+)\s*\*\s*\2\b|\b{n}\s*/\s*(\w+)\s*[!=]=\s*\3\b|\b(\w+)\s*[!=]=\s*{n}\s*/\s*\4\b", p.limpio):
            yield p.linea(m.start()), f"si {n} es un cuadrado, no llega a probar su raíz: con 25, no prueba el 5. {i} * {i} <= {n}", None


def _ternarios(p: _Programa) -> Iterator[Aviso]:
    """cout << n % 2 ? "impar" : "par"; escribe un 1 o un 0."""
    for m in re.finditer(r"\b(?:cout|cerr)\s*<<([^;?{}]*)\?[^;]*:[^;]*;", p.limpio):
        if m[1].count("(") <= m[1].count(")") and p.empieza(re.search(r"(?:std\s*::\s*)?$", p.limpio[:m.start()]).start()) and "(" not in re.sub(r"\([^()]*\)", "", re.sub(r"\([^()]*\)", "", m[1])):      # type: ignore[union-attr]
            yield p.linea(m.start() + m[0].index("?")), "solo escribe lo que hay antes del «?»: ponlo entre paréntesis, cout << (a ? b : c)", None
    for m in re.finditer(r"\b(?:cout|cerr)\s*<<([^;?{}]*?)(&&|\|\|)[^;?{}]*;", p.limpio):      # cout << a && b;
        if p.empieza(re.search(r"(?:std\s*::\s*)?$", p.limpio[:m.start()]).start()) and "(" not in re.sub(r"\([^()]*\)", "", re.sub(r"\([^()]*\)", "", m[1])):      # type: ignore[union-attr]
            yield p.linea(m.start(2)), f"solo escribe lo que hay antes del {m[2]}: ponlo entre paréntesis, cout << (a {m[2]} b)", None


def _cifras(p: _Programa) -> Iterator[Aviso]:
    """if (s[i] == 1), con s un string: la letra '1' es el número 49."""
    for m in re.finditer(r"([\w\])])\s*(==|!=)\s*([1-9])(?![\w.'])|(?<![\w.'])([1-9])\s*(==|!=)\s*(?=\w)", p.limpio):
        c = p.en(m.start(2) if m[2] else m.start(5))
        if c.kind != K.BINARY_OPERATOR:
            continue
        for h in c.get_children():
            while h.kind in (K.UNEXPOSED_EXPR, K.PAREN_EXPR) and len(list(h.get_children())) == 1:
                h = next(iter(h.get_children()))
            if h.type.get_canonical().kind not in _LETRAS or h.kind == K.CHARACTER_LITERAL:
                continue
            x, k = p.codigo[slice(*p.trozo(h))], m[3] or m[4]
            hijos = [q.type.get_canonical().spelling for q in h.get_children()]
            de_un_texto = h.kind == K.CALL_EXPR and h.spelling in ("operator[]", "at", "front", "back") and any(re.search(r"\bbasic_string<char\b|\bstring\b", q) for q in [*hijos, *(r.type.get_canonical().spelling for q in h.get_children() for r in q.get_children())])
            de_un_for = h.kind == K.DECL_REF_EXPR and re.search(rf"\bfor\s*\(\s*(?:const\s+)?(?:char|auto)\s*&?\s*{re.escape(x)}\s*:\s*(\w+)\s*\)", p.limpio)
            suyo = de_un_for and re.search(rf"\bstring\b[^;()]*\b{de_un_for[1]}\b", p.limpio)
            if de_un_texto or suyo or h.kind == K.DECL_REF_EXPR and re.search(rf"\bcin\s*(?:>>\s*[^;]*?)?>>\s*{re.escape(x)}\b", p.limpio):
                yield p.linea(m.start()), f"{_recorta(x)} es una letra, y la cifra {k} es '{k}', con comillas: sin ellas, no son iguales nunca", None


def _elevado(p: _Programa) -> Iterator[Aviso]:
    """n^2 no es n al cuadrado. Si el programa anda con bits (& 1, 1 << k, ~x), puede que sea adrede."""
    if re.search(r"&\s*\d|\d\s*&(?!&)|&=|(?<!\|)\|(?!\|)|~|\b1(?:LL|ll|[uU])?\s*<<|\^=|__builtin_|\bbitset\b|\^\s*(?:[A-Za-z_(]|1\b)", p.limpio):
        return
    for m in re.finditer(r"(?<![\w.])([A-Za-z_]\w*(?:\[[^\[\]]*\])?)\s*\^\s*([23])\b", p.limpio):
        if p.tipo(m.start(1)).kind in _ENTEROS or "[" in m[1]:
            yield p.linea(m.start()), f"en C++, ^ no es la potencia, sino el xor: {' * '.join([m[1]] * int(m[2]))}", None


def _entrada(p: _Programa) -> Iterator[Aviso]:
    """getline justo después de cin >> n lee lo que queda de esa línea: nada. Y scanf("%c"), el salto de línea."""
    lee = r"\bcin\s*>>[^;]*;|\bgetline\s*\([^;]*;|\bcin\s*\.\s*(?:ignore|get|peek|read|getline|sync)\b[^;]*;|\b(?:scanf|getchar|gets|fgets)\s*\([^;]*;"
    funciones = None
    for m in re.finditer(r"\bgetline\s*\(\s*(?:std\s*::\s*)?cin\s*,\s*([\w.]+(?:\[[^\]]*\])*)", p.limpio):
        funciones = list(p.funciones()) if funciones is None else funciones
        a, b = next(((a, b) for _, a, b in funciones if a < m.start() < b), (0, len(p.limpio)))
        antes = [x for x in re.finditer(lee, p.limpio[a:m.start()])][-1:]
        if not antes or not antes[0][0].startswith("cin") or not re.match(r"cin\s*>>", antes[0][0]) or re.search(r"\bws\b", antes[0][0]):
            continue
        n, quien = p.linea(m.start()), re.escape(m[1])
        sigue = re.search(rf"\b{quien}(?!\w)", p.limpio[m.end():b])
        if sigue and not re.search(r"getline\s*\(\s*(?:std\s*::\s*)?cin\s*,\s*$", p.limpio[m.end():m.end() + sigue.start()]):      # si no, es para tirar ese resto
            yield n, "este getline lee lo que queda de la línea de antes, que ya no es nada: pon delante cin >> ws, o cin.ignore()", lambda t, n=n, x=re.sub(r"\[.*", "", m[1]): not algo_escrito(al_pasar(t, n, x))
    for m in re.finditer(r"\bscanf\s*\(\s*\"%c\"\s*,\s*&?\s*(\w+)", p.codigo):
        if "getchar" not in p.limpio and re.search(r"\bscanf\s*\(\s*\"[^\"]*%(?:l*[du]|l*f|s)\"|\bcin\s*>>", p.codigo[:m.start()]):
            n = p.linea(m.start())
            yield n, "%c lee también el salto de línea que ha quedado: con un espacio delante, scanf(\" %c\", …), se lo salta", lambda t, n=n, x=m[1]: "\\n" in repr(al_pasar(t, n, x))


def _hasta_el_final(p: _Programa) -> Iterator[Aviso]:
    """while (!cin.eof()) { cin >> x; s += x; }: eof no es verdad hasta que se intenta leer y ya no queda nada, y la última vuelta no lee."""
    for m in re.finditer(r"\bwhile\s*\(\s*(?:!\s*(?:std\s*::\s*)?(cin\s*\.\s*eof)\s*\(\s*\)|!\s*(feof)\s*\(\s*stdin\s*\)|(?:std\s*::\s*)?(cin\s*\.\s*good)\s*\(\s*\))\s*\)\s*", p.limpio):
        i = m.end()
        fin = p.cierra(i) if p.limpio[i:i + 1] == "{" else _fin_de_frase(p, i)
        dentro = p.limpio[i:fin]
        lee = re.match(r"\{?\s*(?:[\w:<>, ]+;\s*)?((?:std\s*::\s*)?(?:cin\s*>>|getline\s*\(\s*(?:std\s*::\s*)?cin\b|scanf\s*\()[^;]*);", dentro)      # int x; cin >> x;
        if fin < 0 or not lee or re.search(r"\b(?:eof|feof|fail|good|peek|ws|EOF|break|return|exit)\b|[!(]\s*(?:std\s*::\s*)?cin\b", dentro[lee.end():]) or re.search(r"\bws\b", lee[1]):
            continue
        como = " ".join(p.codigo[i + lee.start(1):i + lee.end(1)].split())
        como = "cin >> x" if len(como) > 40 else como + (" != EOF" if como.startswith("scanf") else "")
        quien = "".join((m[1] or m[2] or m[3]).split())
        yield p.linea(m.start()), f"{quien}() no lo sabe hasta que se intenta leer y ya no queda nada: hay una vuelta de más, sin dato. Es while ({como})", None


_COMPARAN = r"\b(?:stable_sort|sort|nth_element|partial_sort|max_element|min_element|priority_queue|set|multiset|map)\b"


def _comparadores(p: _Programa) -> Iterator[Aviso]:
    """sort con <= se puede salir del vector si hay iguales."""
    iguales = re.compile(r"\breturn\s+[^;&|?<>]*(<=|>=)[^;&|?<>]*;\s*$")
    dice = "con {0}, sort puede fallar si hay dos iguales: un comparador lleva {1}"
    for m in re.finditer(r"\bbool\s+(operator\s*<|\w+)\s*(\()", p.limpio):
        fin = p.cierra(m.start(2))
        abre = re.compile(r"\)\s*(?:const\s*)?(?:noexcept\s*)?\{").match(p.limpio, fin) if fin > 0 else None
        cuerpo = p.limpio[abre.end():p.cierra(abre.end() - 1)] if abre else ""
        if (g := iguales.search(cuerpo)) and p.limpio[m.start(2):fin].count(",") <= 1 and (m[1].startswith("operator") or re.search(rf"{_COMPARAN}[^;]*[,(<]\s*{m[1]}\b", p.limpio)):
            yield p.linea(abre.end() + g.start(1)), dice.format(g[1], g[1][0]), None
    for m in re.finditer(rf"{_COMPARAN}[^;{{}}]*?\[[^\]]*\]\s*\([^()]*,[^()]*\)\s*(?:->\s*bool\s*)?(\{{)", p.limpio):
        cuerpo = p.limpio[m.end():p.cierra(m.start(1))]
        if g := iguales.search(cuerpo):
            yield p.linea(m.end() + g.start(1)), dice.format(g[1], g[1][0]), None


def _se_pierde(p: _Programa) -> Iterator[Aviso]:
    """max(a, b); no guarda el resultado en ningún sitio. Ni unique(…); acorta el vector, ni v.empty(); lo vacía."""
    for m in re.finditer(r"(?:\bstd\s*::\s*)?\b(max|min|abs|unique|remove|lower_bound|upper_bound|__gcd|gcd|lcm|pow|sqrt|to_string|stoi|stoll|accumulate|count)\s*(\()", p.limpio):
        if re.match(r"\)\s*;", p.limpio[p.cierra(m.start(2)):]) and p.empieza(m.start()) and not p.es_suya(p.en(m.start(1))):
            yield p.linea(m.start(1)), f"{m[1]} no quita nada por sí sola: v.erase({m[1]}(…), v.end())" if m[1] in ("unique", "remove") else f"lo que da {m[1]}(…) no se guarda en ningún sitio: x = {m[1]}(…)", None
    for m in re.finditer(r"(?<![\w.\]>])[A-Za-z_]\w*(?:\[(?:[^\[\];]|\[[^\[\];]*\])*\]|(?:\.|->)\w+)*?(?:\.|->)(empty|size|length|substr|top|front|back)\s*(\()", p.limpio):
        if re.match(r"\)\s*;", p.limpio[p.cierra(m.start(2)):]) and p.empieza(m.start()) and not p.es_suya(p.en(m.start(1))):
            yield p.linea(m.start(1)), {"empty": "empty() solo dice si está vacío: para vaciarlo, clear()", "top": "top() solo lo mira: para quitarlo, pop()", "front": "front() solo lo mira: para quitarlo, pop()",
                                        "back": "back() solo lo mira: para quitarlo, pop_back()"}.get(m[1], f"lo que da {m[1]}(…) no se guarda en ningún sitio"), None


def _rellenos(p: _Programa) -> Iterator[Aviso]:
    """memset(d, 1, …) y int d[100] = {-1}: no ponen eso en todas las casillas."""
    for m in re.finditer(r"\bmemset\s*\(\s*&?\s*(\w+)[^,]*,\s*(-?\s*\w+)\s*,", p.limpio):
        t = p.tipo(m.start(1))
        while t.kind in (TK.CONSTANTARRAY, TK.VARIABLEARRAY, TK.INCOMPLETEARRAY, TK.POINTER):
            t = (t.get_pointee() if t.kind == TK.POINTER else t.get_array_element_type()).get_canonical()
        v = _vale(p, m[2].replace(" ", ""))
        if t.kind in _ENTEROS and v is not None and not m[2].startswith("0x"):
            bits = _ENTEROS[t.kind]
            queda = int.from_bytes(bytes([v & 255]) * (bits // 8), "little", signed=t.kind not in (TK.UINT, TK.ULONG, TK.ULONGLONG, TK.USHORT))
            if queda != v and (0 < v < 32 or v > 255 and v != (v & 255) * 0x1010101):      # 0x3f3f3f3f, sí
                yield p.linea(m.start()), f"memset rellena byte a byte: en cada casilla queda {queda}, y no {_recorta(m[2])}. Con fill(…)", None
    for m in re.finditer(r"\b(\w+)\s*((?:\[[^\]]+\]\s*)+)=\s*\{\s*(-\s*\d+|true|[A-Za-z_]\w*|\d{5,})\s*\}\s*[;,]", p.limpio):
        t = p.tipo(m.start(1))
        if t.kind in (TK.CONSTANTARRAY, TK.VARIABLEARRAY) and t.element_count != 1 and (re.match(r"-|true|\d", m[3]) or re.search(r"(?i)inf|max|min", m[3])):
            yield p.linea(m.start()), f"solo la primera casilla vale {_recorta(m[3])}: las demás, 0. Con fill(…)", None


def _vale(p: _Programa, x: str) -> Optional[int]:
    """Un número, o una constante con nombre."""
    for _ in range(3):
        if re.fullmatch(r"-?\d+", x):
            return int(x)
        if re.fullmatch(r"\d+e\d+", x):
            return int(float(x))
        if re.fullmatch(r"0x[0-9a-fA-F]+", x):
            return int(x, 16)
        m = re.search(rf"\bconst(?:expr)?\b[^;=]*\b{re.escape(x)}\s*=\s*([-\w]+)\s*[;,]|#\s*define\s+{re.escape(x)}\s+\(?([-\w]+)", p.limpio)
        if not m:
            return None
        x = re.sub(r"(?i)[ul]+$", "", m[1] or m[2]) if not (m[1] or m[2]).startswith("0x") else (m[1] or m[2])
    return None


def _ceros_delante(p: _Programa) -> Iterator[Aviso]:
    """vector<int> v(n); y luego v.push_back(x): los n ceros siguen ahí, delante."""
    for m in re.finditer(r"\bvector\s*<[^;()]*>\s*(\w+)\s*\(\s*([A-Za-z_]\w*)\s*\)\s*;", p.limpio):
        v = m[1]
        if re.search(rf"\b{v}\s*\.\s*(?:push|emplace)_back\s*\(", p.limpio[m.end():]) and not re.search(rf"\b{v}\s*(?:\[[^;]*?\]\s*(?:\.\w+\s*)*(?:[-+*/%|&^]|<<|>>)?=(?!=)|=(?!=)|\.\s*(?:clear|resize|assign|begin|data|pop_back|swap|insert|erase|front|back)\b)|>>\s*{v}\b|[&(,]\s*{v}\b(?!\s*\.)|:\s*{v}\b|(?:\+\+|--)\s*{v}\b|\b{v}\s*\[[^;]*?\]\s*(?:\+\+|--)", p.limpio):
            otra = re.search(rf"\b{v}\s*\.\s*(?:push|emplace)_back\s*\(", p.limpio[m.end():])
            yield p.linea(m.end() + otra.start()), f"{v} ya empieza con {m[2]} ceros, y push_back añade detrás de ellos: vector<…> {v}; sin el ({m[2]})", None


_LISTA = r"((?:[A-Za-z_]\w*\s*(?:\[(?:[^\[\];]|\[[^\[\];]*\])*\]\s*)*(?:\.|->)\s*)+)"      # a., g[i]., yo->hijos.


def _dos_listas(p: _Programa) -> Iterator[Aviso]:
    """sort(a.begin(), b.end()): del principio de una al final de otra."""
    for m in re.finditer(rf"[({{]\s*{_LISTA}c?(r?)begin\s*\(\s*\)\s*(?:[-+][^,;()]*)?,\s*{_LISTA}c?r?end\s*\(\s*\)|\(\s*(?:std\s*::\s*)?r?begin\s*\(\s*([\w.]+)\s*\)\s*,\s*(?:std\s*::\s*)?r?end\s*\(\s*([\w.]+)\s*\)", p.limpio):
        a, b = (re.sub(r"\s", "", x) for x in ((m[1], m[3]) if m[1] else (m[4], m[5])))
        if a != b:
            una, otra = (re.sub(r"(?:\.|->)$", "", x) for x in (a, b))
            yield p.linea(m.start()), f"Va del principio de {una} al final de {otra}, que es otra lista: ¿{a}{m[2] or ''}end()?" if m[1] else f"Va del principio de {una} al final de {otra}, que es otra lista: ¿end({una})?", None


_CAMBIA = r"\s*(?:\[[^;]*?\]\s*)*(?:(?:\.|->)\w+\s*)*(?:(?:[-+*/%|&^]|<<|>>)?=(?!=)|\+\+|--)|\s*(?:\[[^;]*?\]\s*)*(?:\.|->)\s*(?:push|emplace|insert|resize|assign|clear|pop|erase|swap|begin|data|set|reset|flip|append|reserve)"


def _tapadas(p: _Programa) -> Iterator[Aviso]:
    """int n; arriba, otra vez int n; en main, y las funciones que usan la de arriba la ven siempre a 0."""
    for d in p.quejas:
        m = re.search(r"declaration shadows a variable in the global namespace", d.spelling)
        c = p.en(len(p.codigo.encode()[:d.location.offset].decode(errors="replace"))) if m else None
        if c is None or not c.spelling or c.kind != K.VAR_DECL:
            continue
        n, usan, cambia = c.spelling, None, False
        for x in re.finditer(rf"(?<![\w.>])(?<!::){re.escape(n)}\b", p.limpio):
            e = p.en(x.start())
            de = e.referenced if e.kind == K.DECL_REF_EXPR else None
            if de is None or de.semantic_parent is None or de.semantic_parent.kind != K.TRANSLATION_UNIT:
                continue
            antes, detras = p.limpio[:x.start()], p.limpio[x.end():]
            cambia = cambia or re.match(_CAMBIA, detras) is not None or re.search(r"(?:>>|\+\+|--|&)\s*$", antes) is not None or re.search(r"[(,]\s*$", antes) is not None and re.match(r"\s*(?:\[[^\]]*\]\s*)*[,)]", detras) is not None
            usan = usan or next((f.spelling for f, a, b in p.funciones() if a < x.start() < b), None)
        arriba = next((v for v in p.tu.cursor.get_children() if v.kind == K.VAR_DECL and v.spelling == n and v.location.file and v.location.file.name == p.ruta), None)
        if usan and not cambia and arriba is not None and not arriba.type.get_canonical().is_const_qualified() and not any(h.kind.is_expression() and h.kind not in (K.CALL_EXPR,) for h in arriba.get_children()):
            yield d.location.line, f"aquí se declara otra {n}, y la de arriba, que es la que usa {usan}(), se queda sin rellenar: quita el tipo", None


def _bucles(p: _Programa) -> Iterator[Aviso]:
    """for (i…) for (i…) con la misma i, y m = l + r / 2 en una búsqueda binaria."""
    dentro: List[Tuple[int, str]] = []                                    # (dónde acaba, su variable)
    for m in re.finditer(r"\bfor\s*(\()\s*(\w+)\s*=", p.limpio):
        cierra = p.cierra(m.start(1))
        if cierra < 0:
            continue
        dentro = [x for x in dentro if x[0] > m.start()]
        if any(v == m[2] for _, v in dentro):
            yield p.linea(m.start()), f"este for usa la misma {m[2]} que el de fuera, y se la cambia", None
        k = re.compile(r"\)\s*").match(p.limpio, cierra).end()
        fin = p.cierra(k) if p.limpio[k:k + 1] == "{" else _fin_de_frase(p, k)
        dentro.append((fin, m[2]))
    for m in re.finditer(r"\b(?:while|for)\s*(\()", p.limpio):
        cierra = p.cierra(m.start(1))
        if cierra < 0:
            continue
        yield from _cuenta_al_reves(p, m.end(), cierra)
        k = re.compile(r"\)\s*").match(p.limpio, cierra).end()
        fin = p.cierra(k) if p.limpio[k:k + 1] == "{" else k
        mira = set(re.findall(r"[A-Za-z_]\w*", p.limpio[m.end():cierra]))
        for x in re.finditer(r"\b\w+\s*=\s*([A-Za-z_]\w*)\s*\+\s*([A-Za-z_]\w*)\s*/\s*2\s*;", p.limpio[k:fin]):
            if x[1] != x[2] and {x[1], x[2]} <= mira:
                yield p.linea(k + x.start()), f"primero hace {x[2]} / 2 y luego suma: ({x[1]} + {x[2]}) / 2", None


def _cuenta_al_reves(p: _Programa, i: int, cierra: int) -> Iterator[Aviso]:
    """for (int i = 0; i < n; i--), y for (int i = 0; i < n;) sin que i cambie dentro."""
    partes = p.limpio[i:cierra].split(";")
    if len(partes) != 3:
        return
    v = re.fullmatch(r"\s*(\w+)\s*(<=?|>=?)\s*[^&|]+", partes[1])
    if v and (g := re.fullmatch(rf"\s*(?:{v[1]}\s*(\+\+|--)|(\+\+|--)\s*{v[1]})\s*", partes[2])) and (v[2][0] == "<") != ((g[1] or g[2]) == "++"):
        if p.tipo(i + len(partes[0]) + 1 + v.start(1)).kind not in (TK.UINT, TK.ULONG, TK.ULONGLONG, TK.USHORT):      # sin signo, al bajar de 0 da la vuelta: hay quien lo usa
            yield p.linea(i), f"{v[1]} va hacia {'abajo' if v[2][0] == '<' else 'arriba'}, y la condición es {re.sub(chr(92) + 's+', ' ', partes[1]).strip()}: ¿{v[1]}{'++' if v[2][0] == '<' else '--'}?", None
    d = re.search(r"(?:^|\s)(\w+)\s*=[^=;]*$", partes[0])
    if d and not partes[2].strip() and re.search(rf"\b{d[1]}\b", partes[1]):
        k = re.compile(r"\)\s*").match(p.limpio, cierra).end()           # type: ignore[union-attr]
        cuerpo = p.limpio[k:(p.cierra(k) if p.limpio[k:k + 1] == "{" else _fin_de_frase(p, k)) + 1]
        x = d[1]
        if not re.search(rf"\b{x}\s*(?:\+\+|--|(?:[-+*/%|&^]|<<|>>)?=(?!=))|(?:\+\+|--|>>|&)\s*{x}\b|[(,]\s*{x}\s*[,)]|\b(?:break|return|goto|throw|exit)\b", partes[1] + cuerpo):
            yield p.linea(i), f"a este for le falta el {x}++: {x} no cambia nunca", None


def _fin_de_frase(p: _Programa, i: int) -> int:
    """Dónde acaba una instrucción sin llaves: en su «;», o donde acabe el for o el if que sea."""
    m = re.compile(r"(?:for|while|if)\s*(\()").match(p.limpio, i)
    if m:
        k = re.compile(r"\)\s*").match(p.limpio, max(p.cierra(m.start(1)), 0))
        return p.cierra(k.end()) if k and p.limpio[k.end():k.end() + 1] == "{" else _fin_de_frase(p, k.end()) if k else i
    fin = p.limpio.find(";", i)
    return fin if fin > 0 else len(p.limpio)


_ALARGA = r"push_back|emplace_back|insert|emplace|erase|clear|resize|assign|pop_back|push_front|pop_front|emplace_front"


def _se_mueve(p: _Programa) -> Iterator[Aviso]:
    """for (int x : v) v.push_back(x), y for (auto it = s.begin(); …; it++) s.erase(it): se queda recorriendo algo que ya no está ahí."""
    for m in re.finditer(r"\bfor\s*(\()", p.limpio):
        cierra = p.cierra(m.start(1))
        if cierra < 0:
            continue
        cabecera, k = p.limpio[m.end():cierra], re.compile(r"\)\s*").match(p.limpio, cierra).end()
        fin = p.cierra(k) if p.limpio[k:k + 1] == "{" else _fin_de_frase(p, k)
        cuerpo = p.limpio[k:fin + 1]
        r = re.fullmatch(r"[^;:]*?(?:\w|\])\s*:(?!:)\s*([A-Za-z_][\w.]*)\s*", cabecera)
        it = re.fullmatch(r"[^;]*?\b(\w+)\s*=\s*([A-Za-z_][\w.]*)\s*\.\s*begin\s*\(\s*\)\s*;[^;]*;\s*(?:\1\s*\+\+|\+\+\s*\1)\s*", cabecera)
        v = r[1] if r else it[2] if it else ""
        if not v:
            continue
        seguidas = re.search(r"\b(?:vector|basic_string|deque)<", p.tipo(p.limpio.index(v, r.start(1) + m.end() if r else m.end() + it.start(2)) + (v.rfind(".") + 1)).spelling)      # type: ignore[union-attr]
        for x in re.finditer(rf"(?<![\w.]){re.escape(v)}\s*\.\s*({_ALARGA if seguidas else 'erase|clear'})\s*\(" + (rf"\s*{it[1]}\s*\)" if it else ""), cuerpo):
            if re.match(r"[^{}]*?\b(?:break|return|goto)\b", cuerpo[x.end():]) or it and (x[1] != "erase" or re.search(rf"\b{it[1]}\s*=\s*$", cuerpo[:x.start()])):
                continue
            yield p.linea(k + x.start()), (f"cambia {v} mientras se recorre con for (… : {v}), y deja de saber por dónde va: apunta aparte lo que haya que añadir o quitar" if r
                                           else f"{it[1]} ya no vale después de borrarlo, y el ++ del for lo usa: {it[1]} = {v}.erase({it[1]}), y el ++ solo cuando no se borra"), None      # type: ignore[index]
            break


def _se_salta_uno(p: _Programa) -> Iterator[Aviso]:
    """for (int i = 0; i < v.size(); i++) if (…) v.erase(v.begin() + i): el siguiente pasa a la casilla i, y el i++ se lo salta."""
    for m in re.finditer(r"\bfor\s*(\()[^;:]*?\b(\w+)\s*=[^;]*;[^;]*;\s*(?:\2\s*\+\+|\+\+\s*\2)\s*\)\s*", p.limpio):
        fin = p.cierra(m.end()) if p.limpio[m.end():m.end() + 1] == "{" else _fin_de_frase(p, m.end())
        cuerpo = p.limpio[m.end():fin + 1]
        x = re.search(rf"([A-Za-z_][\w.]*)\s*\.\s*erase\s*\(\s*\1\s*\.\s*begin\s*\(\s*\)\s*\+\s*{m[2]}\s*\)\s*;", cuerpo)
        if x and not re.search(rf"\b(?:break|return|goto)\b|\b{m[2]}\s*(?:--|-=|=(?!=))|--\s*{m[2]}\b", cuerpo):
            n = p.linea(m.end() + x.start())
            yield n, f"al borrar la casilla {m[2]}, la siguiente ocupa su sitio, y el {m[2]}++ se la salta: con {m[2]}-- detrás no", lambda t, n=n, v=x[1], i=m[2]: se_salta_otro_igual(t, n, v, i)


def _sin_signo(p: _Programa) -> Iterator[Aviso]:
    """i < v.size() - 1, con v vacío: 0 - 1, sin signo, es enorme."""
    x = r"([A-Za-z_][\w.]*)\s*\.\s*(?:size|length)\s*\(\s*\)\s*-\s*(\d+)"
    for m in re.finditer(rf"(?:<=?|>=?)\s*{x}\s*(?=[;)&|])|(?<=[(;&|])\s*{x}\s*(?:<=?|>=?)", p.limpio):
        v, k = (m[1], int(m[2])) if m[1] else (m[3], int(m[4]))
        n = p.linea(m.start(1) if m[1] else m.start(3))
        yield n, f"size() no tiene signo: con {v} vacío, {v}.size() - {k} es un número enorme, y no {-k}. Con (int){v}.size() - {k}", lambda t, n=n, v=v, k=k: isinstance(hay := al_llegar(t, n, v), (list, str)) and len(hay) < k


def _sin_sitio(p: _Programa) -> Iterator[Aviso]:
    """string s; s[i] = c, o vector<int> v; cin >> v[i], sin haberles dado tamaño."""
    for d in re.finditer(r"(?:(?<=[;{}(])|^)\s*(?:static\s+)?(?:std\s*::\s*)?(vector\s*<[^;=(){}]*>|string)\s+([\w\s,]+);", p.limpio, re.M):
        for v in re.findall(r"\w+", d[2]):
            escribe = re.search(rf"(?<![\w.>]){v}\s*\[[^;]*?\]\s*(?:=(?!=)|[-+*/|&^]=|\+\+|--|\.\s*(?:push_back|emplace_back|insert)\b)|>>\s*{v}\s*\[|&\s*{v}\s*\[", p.limpio[d.end():])
            crece = re.search(rf"\b{v}\s*(?:\.\s*(?:{_ALARGA}|swap|append|begin|data)\b|\+?=(?!=)|[({{])|>>\s*{v}\b(?!\s*\[)|[(,&:<{{]\s*(?:\w+\s*(?:\.|->)\s*)*{v}\s*[,)>}}]|\b(?!return\b|else\b)\w+\s+{v}\s*\[|\bswap\s*\([^;]*\b{v}\b", p.limpio[:d.start()] + " " * (d.end() - d.start()) + p.limpio[d.end():])
            if escribe and not crece and len(re.findall(rf"\b(?:vector\s*<[^;=(){{}}]*>|string)\s+[^;()]*\b{v}\b", p.limpio)) == 1:
                yield p.linea(d.start(2) + d[2].index(v)), f"{v} se crea vacío, y {v}[i] no lo alarga: " + (f"{v} += …, o string {v}(n, ' ')" if d[1] == "string" else f"con {v}(n), si ya se sabe cuántos son, o con push_back"), None


def _varios(p: _Programa) -> Iterator[Aviso]:
    for m in re.finditer(r"^[ \t]*#[ \t]*(?:include[ \t]*<|pragma vz0 )(conio|windows)\.h\b", p.codigo, re.M):      # lo segundo, si aquí no está: ver cpp/arreglos.py
        if p.limpio[m.end() - 1] == p.codigo[m.end() - 1]:
            yield p.linea(m.end()), f"<{m[1]}.h> solo está en Windows, y CSES no la tiene: si no la usas, quítala", None
    for m in re.finditer(r"\"[^\"\\\n]*/n\"", p.codigo):
        if p.limpio[m.start()] == '"':
            yield p.linea(m.start()), "«/n» son una barra y una n: el salto de línea es \\n", None
    for m in re.finditer(r"[\w\])]\s*=\+\s*[\w(]", p.limpio):
        yield p.linea(m.start()), "=+ no suma, solo guarda: ¿era +=?", None
    if re.search(r"\bsync_with_stdio\s*\(\s*(?:false|0)\s*\)", p.limpio):
        for a, b, que in ((r"\bcin\s*>>|\bgetline\s*\(\s*cin\b", r"\b(?:scanf|getchar)\s*\(", "leer unas cosas con cin y otras con scanf"),
                          (r"\bcout\s*<<", r"\b(?:printf|puts|putchar)\s*\(", "escribir unas cosas con cout y otras con printf")):
            x, y = re.search(a, p.limpio), re.search(b, p.limpio)
            if x and y:
                yield p.linea(max(x.start(), y.start())), f"con sync_with_stdio(false) no se puede {que}: en el juez saldrían desordenadas", None
    for m in re.finditer(r"([^;{}()|&]*)==[^&|;<>=()]+\|\|\s*(-?\d+|'[^']*')\s*(?=\)|\|\|)", p.limpio):
        yield p.linea(m.start(2)), f"«|| {p.codigo[m.start(2):m.end(2)]}» es siempre verdad: hay que repetir la comparación, {_recorta(m[1])} == {p.codigo[m.start(2):m.end(2)]}", None
    for m in re.finditer(r"\baccumulate\s*(\()", p.limpio):
        if not re.search(r",\s*0\s*$", p.limpio[m.end():max(p.cierra(m.start(1)), m.end())]):
            continue
        t = re.search(r"\(.*?(?:<|\()\s*(long long|double|long double|float|unsigned long long)\b", p.tipo(m.start()).spelling)
        if t:
            yield p.linea(m.start()), f"accumulate va sumando en un int, porque el 0 lo es: con 0{'LL' if 'long long' in t[1] else '.0'}", None
    for m in re.finditer(r"\b(?:if|while)\s*\(\s*!?\s*[\w.\[\]]+\s*\.\s*(find)\s*\([^()]*\)\s*\)", p.limpio):
        if not p.es_suya(p.en(m.start(1))):
            yield p.linea(m.start()), "find da la posición, que puede ser 0, o string::npos si no está: compáralo con string::npos", None


def _copias(p: _Programa) -> Iterator[Aviso]:
    """void ordena(vector<int> v): lo que hace, lo hace con una copia, y se pierde."""
    if not re.search(r"\bvoid\s+\w+\s*\([^)]*\b(?:vector|string|map|set|array|pair)\b", p.limpio):
        return
    for f, a, b in p.funciones():
        cuerpo, ps = p.limpio[a:b], [x for x in f.get_children() if x.kind == K.PARM_DECL]
        if f.kind != K.FUNCTION_DECL or f.result_type.get_canonical().kind != TK.VOID or f.spelling == "main" or any(x.type.kind in (TK.LVALUEREFERENCE, TK.POINTER, TK.INCOMPLETEARRAY) for x in ps):
            continue
        if re.search(r"\b(?:cout|cerr|printf|puts|putchar|static|exit|this|assert|throw)\b", cuerpo):
            continue
        cambia = [x for x in re.finditer(r"(?<![\w.>])[A-Za-z_]\w*", cuerpo) if re.match(_CAMBIA, cuerpo[x.end():]) or re.search(r"(?:>>|\+\+|--)\s*$", cuerpo[:x.start()]) or re.search(r"\b(?:sort|reverse|swap|unique|rotate|fill|iota)\s*\([^;]*$", cuerpo[:x.start()])]
        copia = None
        for x in cambia:
            d = p.en(a + x.start())
            d = d.referenced if d.kind == K.DECL_REF_EXPR else d
            if d is None or d.kind not in (K.VAR_DECL, K.PARM_DECL) or d.type.kind == TK.LVALUEREFERENCE or d.semantic_parent is None or d.semantic_parent.kind == K.TRANSLATION_UNIT:
                break                                                     # cambia algo de fuera: sí que hace algo
            if d.kind == K.PARM_DECL and re.search(r"\b(?:vector|basic_string|map|set|array|deque|list)<", d.type.get_canonical().spelling):
                copia = copia or d.spelling
        else:
            llama = (p.en(a + x.start()).referenced for x in re.finditer(r"[A-Za-z_]\w*(?=\s*\()", cuerpo))
            if copia and not any(d is not None and d.kind in _FUNCIONES and d.location.file and d.location.file.name == p.ruta for d in llama):
                yield f.extent.start.line, f"{f.spelling} trabaja con una copia de {copia}, y fuera no cambia nada: ponle un &, …& {copia}", None


_MIRA: Sequence[Callable[[_Programa], Iterator[Aviso]]] = (_division, _letras, _iguales, _ternarios, _cifras, _elevado, _entrada, _hasta_el_final, _comparadores, _se_pierde, _rellenos, _ceros_delante, _dos_listas, _tapadas, _bucles, _se_mueve, _se_salta_uno, _sin_signo, _sin_sitio, _varios, _copias)


def de_cpp(tu: Any, ruta: str, codigo: str, a_medias: bool = False, sin_fallar: Callable[..., Any] = lambda f, *a, **k: f(*a)) -> List[Aviso]:
    """`tu`: el programa ya analizado, y en `ruta`, cómo se llama su archivo. `a_medias`: aún se está escribiendo."""
    p = _Programa(tu, ruta, codigo)
    res = list(_del_analizador(p, a_medias))
    for mira in _MIRA:
        res += sin_fallar(lambda m=mira: list(m(p)), si_falla=[])
    return res
