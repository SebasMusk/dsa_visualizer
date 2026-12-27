"""instrumentar.py — mete sondas en un programa C++ sin tocar lo que hace.

libclang lee el código y devuelve su árbol. Con él sabemos dónde empieza y acaba cada
instrucción, y ahí se insertan llamadas a cpp/viz.hpp. Las expresiones del usuario se
quedan como están (salvo los return, que pasan por vz_ret para ver el valor), y las
líneas no se mueven: los errores del compilador siguen señalando la línea correcta.
"""
from __future__ import annotations

import ast
import re
from ctypes import c_double, c_int, c_longlong, c_void_p
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import clang.cindex as ci
from clang.cindex import CursorKind as K
from clang.cindex import TypeKind as TK

from avisos.cpp import OPCIONES

from . import sistema
from .arreglos import _TEXTO
from .cabeceras import AQUI, NO_SON_ERRORES, POCAS_CUENTAS, SE_RINDE, base_de_libclang, taller


def _tolera(clase, otro) -> None:
    """El libclang de un Xcode nuevo puede hablar de cosas que este paquete aún no conoce: cuentan como «otra cosa»."""
    conocido = clase.from_id

    def from_id(i):
        try:
            return conocido(i)
        except ValueError:
            return otro
    clase.from_id = staticmethod(from_id)


_tolera(K, K.UNEXPOSED_EXPR)
_tolera(TK, TK.UNEXPOSED)

FUNCIONES = {K.FUNCTION_DECL, K.CXX_METHOD, K.CONSTRUCTOR, K.DESTRUCTOR, K.FUNCTION_TEMPLATE}
STRUCTS = {K.STRUCT_DECL, K.CLASS_DECL, K.CLASS_TEMPLATE, K.CLASS_TEMPLATE_PARTIAL_SPECIALIZATION}
BUCLES = {K.FOR_STMT, K.CXX_FOR_RANGE_STMT, K.WHILE_STMT, K.DO_STMT}
SALTOS = {K.RETURN_STMT, K.BREAK_STMT, K.CONTINUE_STMT, K.CXX_THROW_EXPR, K.GOTO_STMT}
NUMEROS = {TK.BOOL, TK.CHAR_S, TK.CHAR_U, TK.SCHAR, TK.UCHAR, TK.SHORT, TK.USHORT, TK.INT, TK.UINT, TK.LONG, TK.ULONG,
           TK.LONGLONG, TK.ULONGLONG, TK.FLOAT, TK.DOUBLE, TK.LONGDOUBLE, TK.ENUM}
LETRA = {TK.CHAR_S, TK.CHAR_U}
# De qué puede estar hecha una lista para que se enseñe al devolverla: copiarla tiene que ser inofensivo.
LISTAS = set("std vector pair basic_string char allocator char_traits bool short int long unsigned float double".split())
# Una lambda con nombre es una función del usuario; la que se pasa a sort() no.
LAMBDA_CON_NOMBRE = re.compile(r"\s*[=({]\s*(?:(?:std\s*::\s*)?function\s*<.*>\s*[({]\s*|\w*(?:combinator|fix|rec)\w*\s*(?:<.*>)?\s*[({]\s*)?$", re.S)
MEMORIA = " ".join(f"void operator delete{c}(void* p{t}) noexcept {{ __viz::vz_delete(p); }}" for c in ("", "[]") for t in ("", ", std::size_t")) + \
          " void* operator new(std::size_t n) { return __viz::vz_new(n); } void* operator new[](std::size_t n) { return __viz::vz_new(n, true); } "
# En Windows nadie rellena la memoria que se pide, ni la que se suelta (ver Motor.ejecutar), y así no se sabría qué está sin inicializar.
RELLENA = "void* operator new(std::size_t n) { return __viz::nueva(n); } void operator delete(void* p) noexcept { __viz::vieja(p); } void operator delete(void* p, std::size_t) noexcept { __viz::vieja(p); } "
_PIDE_MEMORIA = re.compile(rb"\bnew\b[^;]*\[|\b(?:malloc|calloc|realloc)\b|\bmake_unique\b|\*\s*\w+\s*=\s*new\b")


# new int[n], malloc(…), o una función que recibe int a[] o int* a
_CON_PUNTEROS = re.compile(rb"\bnew\b[^;]*\[|\b(?:malloc|calloc|realloc)\b|\(\s*(?:[^()]*,)?\s*(?:const\s+)?(?:\w+\s+)?\w+\s*(?:\*+\s*\w+|\s\w+\s*\[)[^()]*\)\s*(?:const\s*)?\{")

# ── Iteradores ───────────────────────────────────────────────────────────────
_CON_ITERADORES = re.compile(rb"\b(?:set|map|multiset|multimap|unordered_\w+)\s*<|_element\b|_bound\b|\bfind\w*\s*\(")
_ARBOL = r"(?:std::(?:__\w+::)?(?:_Rb_tree_(?:const_)?iterator|__tree_(?:const_)?iterator|__map_(?:const_)?iterator)<)"
_ITERADOR = re.compile(rf"(?:const )?(?:(?P<arbol>{_ARBOL})|(?P<hash>std::(?:__\w+::)*(?:_Node_(?:const_)?iterator|__hash_(?:map_)?(?:const_)?iterator)<)|(?P<reves>std::(?:__\w+::)?reverse_iterator<{_ARBOL}))")
_DE_VECTOR = re.compile(r"(?:const )?(?:__gnu_cxx::__normal_iterator|std::(?:__\w+::)?(?:__wrap_iter|_Deque_iterator|__deque_iterator))<")
_BUSCA_EN = re.compile(rb"(?:std::)?(?:max_element|min_element|lower_bound|upper_bound|find|find_if|partition_point)\s*\(\s*(?:(?P<de>[A-Za-z_][\w.]*)\.begin\(\)\s*,\s*(?P<a>[\w.]+)\.end\(\)|(?P<macro>\w+)\((?P<macro_de>[A-Za-z_][\w.]*)\))")


def _pareja(b: bytes, i: int, paso: int) -> int:
    """El paréntesis o el corchete que hace pareja con el de `i`, hacia delante o hacia atrás. -1 si no está."""
    hondo = 0
    while 0 <= i < len(b):
        hondo += (b[i:i + 1] in b"([") * paso - (b[i:i + 1] in b")]") * paso
        if hondo == 0:
            return i
        i += paso
    return -1


def _hasta(b: bytes, i: int) -> Tuple[int, int]:
    """Lo que hay detrás de un *: s.begin(), --it, find(…), (it)… → (dónde acaba, por dónde se le pregunta el tipo)."""
    m = re.compile(rb"(?:--|\+\+)?\s*").match(b, i)
    i = m.end()                                                            # type: ignore[union-attr]
    ultimo = i
    if b[i:i + 1] == b"(":
        fin = _pareja(b, i, 1) + 1
    else:
        m = re.compile(rb"(?:\w+::)*[A-Za-z_]\w*").match(b, i)
        fin = m.end() if m else 0
        ultimo = b.rfind(b":", i, fin) + 1 or i
    while fin > 0:
        m = re.compile(rb"\s*(?:(\.|->)\s*([A-Za-z_]\w*)|([(\[])|\+\+|--)").match(b, fin)
        if not m or m[3] is None and m[1] is None:
            return (m.end() if m else fin), ultimo
        if m[3]:
            ultimo, fin = m.start(3), _pareja(b, m.start(3), 1) + 1
        else:
            ultimo, fin = m.start(2), m.end()
    return 0, 0


def _desde(b: bytes, fin: int) -> Tuple[int, int]:
    """Lo que hay delante de un ->: it, s.begin(), (*it)… → (dónde empieza, por dónde se le pregunta el tipo)."""
    i, ultimo = fin, -1
    while i > 0:
        if b[i - 1:i] in (b")", b"]"):
            j = _pareja(b, i - 1, -1)
            if j < 0:
                return fin, 0
            ultimo, i = j if ultimo < 0 else ultimo, j
            if not re.search(rb"[\w)\]]$", b[:i]):                        # (*it)->x: el paréntesis es el principio
                return i, ultimo
            continue
        m = re.search(rb"[A-Za-z_]\w*$", b[max(0, i - 80):i])
        if not m:
            return fin, 0
        i -= m.end() - m.start()
        ultimo = i if ultimo < 0 else ultimo
        m = re.search(rb"(?:\.|->|::)$", b[max(0, i - 2):i])
        if not m:
            return i, ultimo
        i -= m.end() - m.start()
    return i, ultimo


def al_compilar(c) -> Any:
    """Lo que vale una constante que ya se sabe sin ejecutar nada: `const int N = 2e5 + 5`. Si no es de esas, None."""
    lib = ci.conf.lib
    lib.clang_Cursor_Evaluate.argtypes, lib.clang_Cursor_Evaluate.restype = [ci.Cursor], c_void_p
    for f, tipo in ((lib.clang_EvalResult_getKind, c_int), (lib.clang_EvalResult_getAsLongLong, c_longlong), (lib.clang_EvalResult_getAsDouble, c_double), (lib.clang_EvalResult_dispose, None)):
        f.argtypes, f.restype = [c_void_p], tipo
    r = lib.clang_Cursor_Evaluate(c)
    if not r:
        return None
    try:
        que = lib.clang_EvalResult_getKind(r)
        return lib.clang_EvalResult_getAsLongLong(r) if que == 1 else lib.clang_EvalResult_getAsDouble(r) if que == 2 else None
    finally:
        lib.clang_EvalResult_dispose(r)


_CON_DOS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Mod: lambda a, b: a % b, ast.Div: lambda a, b: a // b if isinstance(a, int) and isinstance(b, int) else a / b,
            ast.LShift: lambda a, b: a << b if 0 <= b < 64 else None, ast.RShift: lambda a, b: a >> b if 0 <= b < 64 else None, ast.BitOr: lambda a, b: a | b, ast.BitAnd: lambda a, b: a & b, ast.BitXor: lambda a, b: a ^ b}


def cuenta_fija(texto: str, fijas: Dict[str, Any]) -> Any:
    """Lo que vale «(1 << LOG) + 5» o «(int)2e5», sabiendo cuánto vale LOG. None si hay algo más."""
    t = re.sub(r"(?<=[\dA-Fa-f])'(?=[\dA-Fa-f])|\(\s*(?:unsigned|int|long|ll|double|\s)+\)", "", re.sub(r"//.*|/\*.*?\*/", "", texto))      # 1'000'000, (int)
    t = re.sub(r"(?<![\w.])(0[xX][\dA-Fa-f]+(?=[uUlL])|\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)(?:[uUlL]+|[fF])(?!\w)", r"\1", t)

    def vale(n) -> Any:
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Name):
            return fijas[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return -vale(n.operand) if isinstance(n.op, ast.USub) else vale(n.operand)
        if isinstance(n, ast.BinOp) and type(n.op) in _CON_DOS:
            return _CON_DOS[type(n.op)](vale(n.left), vale(n.right))
        raise ValueError(t)
    try:
        v = vale(ast.parse(t.strip(), mode="eval").body)
    except (SyntaxError, ValueError, KeyError, TypeError, ZeroDivisionError, OverflowError, RecursionError):
        return None
    return int(v) if isinstance(v, float) and v.is_integer() and abs(v) < 2 ** 63 else v


_DEFINE_VALOR = re.compile(r"^[ \t]*#[ \t]*define[ \t]+(\w+)[ \t]+(.+)$", re.M)


def es_funcion(canonico: str) -> bool:
    """Una lambda o un std::function: se ve cuando se la llama. Un set con su comparador no lo es."""
    return re.match(r"(?:const )?(?:\(lambda|std::(?:__\w+::)?function<)", canonico) is not None


class ErrorDeCompilacion(Exception):
    """`libreria`: ha saltado dentro de la librería estándar, y la línea es la del programa que la usa mal. `notas`: lo que añade el compilador,
    [(línea del programa, o 0 si es de la librería, texto), …]."""

    def __init__(self, linea: int, mensaje: str, columna: int = 0, libreria: bool = False, notas: Sequence[Tuple[int, str]] = ()):
        super().__init__(f"línea {linea}: {mensaje}")
        self.linea, self.mensaje, self.columna, self.libreria, self.notas = linea, mensaje, columna, libreria, notas




# Las instrucciones de Intel que trae cada compilador (immintrin.h) solo las entiende él. Así, bits/extc++.h no las busca.
_SIN_SSE = ["-U__SSE__", "-U__SSE2__", "-U__SSE3__"]


def cabeceras_propias() -> List[str]:
    """Dónde están stddef.h y compañía: las trae el compilador, no el paquete libclang."""
    cxx = sistema.compilador()
    if sistema.WINDOWS:                                  # ahí libclang no encuentra ni las de la librería: se le dicen todas las carpetas
        return [f"--target={sistema.dice(cxx, '-dumpmachine').split('-')[0]}-w64-windows-gnu", "-nostdinc", *(x for d in sistema.donde_busca(cxx) for x in ("-isystem", d)), *_SIN_SSE]
    suya = sistema.dice(cxx, "-print-resource-dir") or sistema.dice("clang", "-print-resource-dir")
    if suya:                                             # /usr/lib/llvm-14/lib/clang/14.0.0
        return ["-resource-dir", suya, *([] if ci.Config.library_file or Path(suya).name.split(".")[0] == str(sistema.version_de_libclang()) else _SIN_SSE)]
    suya = sistema.dice("g++", "-print-file-name=include")
    return ["-isystem", suya, *_SIN_SSE] if suya else []


def letras_de(codigo: str) -> str:
    """De cada char[], si no es un texto que empieza en la posición 0: "s=1", uno que se lee con scanf("%s", s + 1), y "letra=2",
    una letra por cada cosa, si nunca aparece entero."""
    if "char" not in codigo:
        return ""
    limpio, res = re.sub(_TEXTO, " ", codigo, flags=re.S), []
    corchetes = r"(?:\s*\[(?:[^\[\]]|\[(?:[^\[\]]|\[[^\[\]]*\])*\])*\])"
    for d in re.finditer(rf"\bchar\b(?!\s*\()([^;(){{}}=]*{corchetes}[^;(){{}}]*)", limpio):
        for m in re.finditer(rf"(\w+)({corchetes}+)", d.group(1)):
            veces = lambda t: len(re.findall(corchetes, t))      # noqa: E731
            n, dims, usos = m.group(1), veces(m.group(2)), []
            for u in re.finditer(rf"(?<!\w)(&\s*)?(?:\w+(?:\.|->))*{n}\b({corchetes}*)(\s*\+\s*1\b)?", limpio):
                if u.start(2) != d.start(1) + m.start(2):         # la declaración no cuenta
                    usos.append((veces(u.group(2)), bool(u.group(3)) or bool(u.group(1)) and re.search(r"\[\s*1\s*\]$", u.group(2)) is not None and veces(u.group(2)) == dims, bool(u.group(1))))
            if any(mas and (k == dims - 1 or toma) for k, mas, toma in usos):
                res.append(f"{n}=1")
            elif usos and all(k == dims for k, _, _ in usos):
                res.append(f"{n}=2")
    return " ".join(dict.fromkeys(res))


class Instrumentador:
    """Un analizador que se reutiliza: ~30 ms por programa. La librería estándar la lee ya digerida (ver cabeceras.py)."""

    def __init__(self, std: str = "c++20", extra: Sequence[str] = (), donde: Optional[Path] = None, previo: Sequence[str] = ()):
        # Se incluye siempre la librería entera: muchos jueces perdonan que falte un #include, y viz.hpp también la trae.
        args = [sistema.estandar(std), "-DONLINE_JUDGE", "-I", str(AQUI), *cabeceras_propias(), *extra, "-Wno-narrowing", *NO_SON_ERRORES, "-ferror-limit=0", *OPCIONES]
        self.index = ci.Index.create()
        self.tu = None
        self.mios: Optional[List[Any]] = None            # ver propios
        self.a_fondo: List[str] = []                     # las líneas de lo que se calcula al compilar, si es mucho (ver POCAS_CUENTAS)
        self.ruta = str((donde or taller()) / "main.cpp")
        base = base_de_libclang(self.index, args, sistema.compilador())
        self.args = ["-x", "c++", *base, *args, *previo]
        # Si no la ha podido guardar, se le pide que guarde el preámbulo: más lento, y solo le sirve mientras no cambien las primeras líneas.
        self.opciones = 0 if "-include-pch" in base else 0x04 | 0x100 | 0x40 | 0x800

    # ── análisis ─────────────────────────────────────────────────────────────
    def analizar(self, src: str, de_nuevo: bool = False):
        archivos = [(self.ruta, src)]
        self.mios = None
        if self.a_fondo and self.a_fondo != re.findall(r".*\bconst(?:expr|eval|init)\b.*", src):
            self.a_fondo, self.tu = [], None
        if self.tu is None:
            Path(self.ruta).write_text(src, encoding="utf-8")            # libclang solo reutiliza las cabeceras si el archivo existe en disco
            self.tu = self.index.parse(self.ruta, self.args if self.a_fondo else [*self.args, POCAS_CUENTAS], unsaved_files=archivos, options=self.opciones)
        else:
            self.tu.reparse(unsaved_files=archivos, options=self.opciones)
        errores = [d for d in self.tu.diagnostics if d.severity >= ci.Diagnostic.Error]
        if not errores:
            return self.tu
        if not self.a_fondo and any(SE_RINDE in n.spelling for d in errores for n in d.children):
            self.a_fondo, self.tu = re.findall(r".*\bconst(?:expr|eval|init)\b.*", src) or [""], None
            return self.analizar(src)
        e = self._error(errores)
        # Después de un par de programas mal, libclang puede quejarse también del siguiente, que está bien: «templates can only be declared in namespace or class scope», sin decir
        # dónde. Así que después de un error empieza de cero, que con la librería ya digerida tarda lo mismo. Si no lo está tarda más, y solo se hace si no dice dónde.
        if "-include-pch" in self.args or any(d.severity == ci.Diagnostic.Fatal for d in errores):
            self.tu = None
        elif not e.linea and not de_nuevo:
            self.tu = None
            return self.analizar(src, True)
        raise e

    def fallos(self, src: str) -> List[int]:
        """Todos los sitios de `src` en los que se queja: en qué bytes."""
        tu = self.index.parse(self.ruta, [*self.args, POCAS_CUENTAS], unsaved_files=[(self.ruta, src)], options=self.opciones)
        return [n.location.offset for d in tu.diagnostics if d.severity >= ci.Diagnostic.Error for n in (d, *d.children) if n.location.file and n.location.file.name == self.ruta]

    def _error(self, errores: Sequence[Any]) -> ErrorDeCompilacion:
        suyo = lambda x: x.location.file and x.location.file.name == self.ruta      # noqa: E731
        for d in errores:
            for n in (d, *(x for x in d.children if "requested here" in x.spelling)):
                if suyo(n):
                    return ErrorDeCompilacion(n.location.line, (d if suyo(d) else errores[0]).spelling, n.location.column, not suyo(d), [(x.location.line if suyo(x) else 0, x.spelling) for x in d.children])
        return ErrorDeCompilacion(0, errores[0].spelling, 0, True)

    def propios(self):
        """Lo que está escrito en el archivo del usuario, no en las cabeceras."""
        if self.mios is None:
            self.mios = [c for c in self.tu.cursor.get_children() if (f := c.location.file) and f.name == self.ruta]
        return self.mios

    # ── instrumentación ──────────────────────────────────────────────────────
    def instrumentar(self, src: str, retornos: bool = True, previo: str = "", sin: Sequence[int] = ()) -> str:
        """`previo`: lo que va por delante del programa. Los planes B, si lo instrumentado no compila: `retornos=False`, no tocar los return; y
        `sin`, líneas en las que ha fallado: no tocar nada de la función en la que estén."""
        self.analizar(src)
        self.retornos = retornos
        self.raw = src.encode()
        self.ins: List[Tuple[int, int, str]] = []        # (posición, orden, texto)
        self.n = self.nbucles = 0
        self.otra: List[str] = []                         # de los bucles en los que se está, la sonda de acabar una vuelta
        self.nuevo_propio = False
        self.sin = set(sin)
        self.a_ciegas: List[str] = []                    # funciones en las que no se ha podido poner nada
        self.nodos = _PIDE_MEMORIA.search(self.raw) is not None or "*" in previo
        self.enlazados = self.recursivos()
        self.hay_this = False
        self.fijas: Dict[str, Any] = {}                  # lo que vale cada constante: no se dibujan, pero salen en los índices, como en t[i + N]
        for c in self.propios():
            self.arriba(c)
        for nombre, cuenta in _DEFINE_VALOR.findall(re.sub(_TEXTO, lambda m: m[0] if m[0][:1] in "'\"" else " ", src, flags=re.S)):
            self.apunta(nombre, cuenta_fija(cuenta, self.fijas))
        if b"bitset" in self.raw:
            self.bitsets()
        if _CON_ITERADORES.search(self.raw):
            self.iteradores()
        if _CON_PUNTEROS.search(self.raw):
            self.punteros()
        trozos, ultimo = [], 0
        for pos, _, txt in sorted(self.ins, key=lambda t: (t[0], t[1])):
            trozos += [self.raw[ultimo:pos], b" ", txt.encode()]       # el espacio, por si justo antes hay un nombre
            ultimo = pos
        trozos.append(self.raw[ultimo:])
        memoria = "" if self.nuevo_propio else MEMORIA if self.nodos and len(self.sin) <= src.count("\n") else RELLENA if sistema.WINDOWS else ""
        letras = letras_de(src)
        return f'#include "viz.hpp"\n{memoria}\n{previo}' + (f'static const bool vzL = __viz::letras_de("{letras}");\n' if letras else "") + '#line 1 "main.cpp"\n' + b"".join(trozos).decode()

    def firmas(self, clase: str) -> Dict[str, Tuple[List[Tuple[str, str]], str]]:
        """Los métodos públicos de una clase: nombre → ([(parámetro, tipo), …], tipo que devuelve)."""
        res: Dict[str, Tuple[List[Tuple[str, str]], str]] = {}
        for c in self.propios():
            if c.kind in STRUCTS and c.spelling == clase and c.is_definition():
                for m in c.get_children():
                    if m.kind in (K.CXX_METHOD, K.CONSTRUCTOR) and m.access_specifier == ci.AccessSpecifier.PUBLIC and not m.spelling.startswith("operator"):
                        ps = [(p.spelling or f"p{i}", p.type.get_canonical().spelling) for i, p in enumerate(q for q in m.get_children() if q.kind == K.PARM_DECL)]
                        res.setdefault(m.spelling, (ps, m.result_type.get_canonical().spelling))
        return res

    def pon(self, pos: int, texto: str) -> None:
        self.n += 1
        self.ins.append((pos, self.n, texto))

    def texto(self, c) -> str:
        return self.raw[c.extent.start.offset:c.extent.end.offset].decode(errors="replace")

    def es_llave(self, bloque) -> bool:
        """False si las { } salen de una macro: ahí no se puede insertar nada."""
        i = bloque.extent.start.offset
        return self.raw[i:i + 1] == b"{" and self.raw[bloque.extent.end.offset - 1:bloque.extent.end.offset] == b"}"

    def en_macro(self, c) -> bool:
        """¿El principio de `c` viene de expandir una macro? Entonces su final tampoco es de fiar."""
        t = next(iter(c.get_tokens()), None)
        return t is None or t.extent.start.offset != c.extent.start.offset

    def define(self, nombre: bytes, como: bytes) -> bool:
        """¿Hay un #define de ese nombre que siga así?"""
        return re.search(rb"^[ \t]*#[ \t]*define[ \t]+" + re.escape(nombre) + como, self.raw, re.M) is not None

    def fin_de_macro(self, i: int) -> int:
        """Dónde acaba la macro que se usa en la posición `i`, con sus argumentos si los lleva."""
        m = re.compile(rb"\w+").match(self.raw, i)
        fin = m.end() if m else i
        if m and self.define(m[0], rb"\("):
            prof = 0
            for j in range(fin, len(self.raw)):
                prof += {40: 1, 41: -1}.get(self.raw[j], 0)
                if self.raw[j] == 41 and prof == 0:
                    return j + 1
        return fin

    def var(self, nombre: str, tipo=None) -> str:
        self.n += 1
        k = self.n
        if tipo is not None and tipo.get_canonical().kind == TK.VARIABLEARRAY:       # int a[n], int a[n][m]
            a = nombre
            if tipo.get_canonical().get_array_element_type().kind == TK.VARIABLEARRAY:
                return (f"__viz::Tiras<__viz::limpio<decltype({a}[0][0])>> vzT_{k}(&{a}[0][0], sizeof({a})/sizeof({a}[0]), "
                        f"sizeof({a}[0])/sizeof({a}[0][0]));__viz::vz_var vzV_{k}(\"{a}\",vzT_{k});")
            return f"__viz::Tira<__viz::limpio<decltype({a}[0])>> vzT_{k}{{{a}, sizeof({a})/sizeof({a}[0])}};__viz::vz_var vzV_{k}(\"{a}\",vzT_{k});"
        return f'__viz::vz_var vzV_{k}("{nombre}",{nombre});'

    def fin(self, nodo) -> int:
        """Posición justo detrás de una instrucción, con su ';' incluido."""
        hijos = list(nodo.get_children())
        if nodo.kind == K.COMPOUND_STMT and self.es_llave(nodo):
            return nodo.extent.end.offset
        if nodo.kind in (K.IF_STMT, K.FOR_STMT, K.WHILE_STMT, K.CXX_FOR_RANGE_STMT) and hijos:
            return self.fin(hijos[-1])
        if nodo.kind in (K.CASE_STMT, K.DEFAULT_STMT, K.LABEL_STMT) and hijos:
            return self.fin(hijos[-1])
        pos = nodo.extent.end.offset
        m = re.compile(rb"(?:\s|//[^\n]*\n|/\*.*?\*/)*;", re.S).match(self.raw, pos)
        if m and not self.raw[:pos].rstrip().endswith(b";"):
            return m.end()
        return pos

    def arriba(self, c) -> None:                         # declaraciones fuera de las funciones
        if c.kind in FUNCIONES:
            self.funcion(c)
        elif c.kind in STRUCTS and c.is_definition():
            self.struct(c)
        elif c.kind in (K.NAMESPACE, K.LINKAGE_SPEC, K.UNEXPOSED_DECL):
            for k in c.get_children():
                self.arriba(k)
        elif c.kind == K.ENUM_DECL:
            self.enumera(c)
        elif c.kind == K.VAR_DECL and c.spelling and not self.es_fija(c) and not self.ha_fallado(c):
            fin, dueno = c.extent.end.offset, c.semantic_parent
            if dueno.kind == K.CLASS_TEMPLATE or dueno.kind in STRUCTS and dueno.get_num_template_arguments() > 0:      # template <class T> int Lista<T>::n: hay una por cada T
                return
            m = re.compile(rb"[^;]*;", re.S).match(self.raw, fin)
            macro = re.search(rb"(\w+)\s*(?:\([^()]*\))?$", self.raw[c.extent.start.offset:fin])
            if macro and self.define(macro[1], rb"\b.*;[ \t]*$"):      # y su ';' va dentro
                self.pon(fin, self.global_(c.spelling, dueno))
            elif m:
                self.pon(m.end(), self.global_(c.spelling, dueno))

    def ha_fallado(self, c) -> bool:
        """¿Está ahí alguna de las líneas en las que lo instrumentado no compila?"""
        return any(c.extent.start.line <= n <= c.extent.end.line for n in self.sin)

    def global_(self, nombre: str, dueno) -> str:
        """`dueno`: la clase, si es una de sus variables static."""
        self.n += 1
        cual = nombre
        if dueno.kind in STRUCTS:
            cual = f"__viz_de_{nombre}()"
            while dueno is not None and dueno.kind != K.TRANSLATION_UNIT:
                cual, dueno = f"{dueno.spelling}::{cual}" if dueno.spelling else cual, dueno.semantic_parent
        return f'static __viz::vz_global vzG_{self.n}("{nombre}",{cual});'

    def apunta(self, nombre: str, valor: Any) -> None:
        if valor is not None:
            self.fijas[nombre] = valor if self.fijas.get(nombre, valor) == valor else None      # dos funciones con su propia K: no se sabe de cuál se habla

    def enumera(self, c) -> None:
        for k in c.get_children():
            if k.kind == K.ENUM_CONSTANT_DECL:
                self.apunta(k.spelling, k.enum_value)

    def es_fija(self, c) -> bool:
        """const int N = 2e5 + 5, const double PI = acos(-1): una constante no se dibuja. `const int m = (a + b) / 2`, que cada vez vale una cosa, sí."""
        t = c.type.get_canonical()
        if not (t.is_const_qualified() and t.kind in NUMEROS):
            return False
        valor = al_compilar(c)
        if valor is None and self.depende(c):
            return False
        self.apunta(c.spelling, chr(valor) if t.kind in LETRA and valor and 0 < valor < 128 else valor)
        return True

    def depende(self, c) -> bool:
        """¿Hace falta ejecutar el programa para saber cuánto vale? Si solo hay números, otras constantes y funciones de la librería, no."""
        for n in c.walk_preorder():
            r = n.referenced if n.kind in (K.DECL_REF_EXPR, K.MEMBER_REF_EXPR) else None
            if r is not None and r.location.file and r.location.file.name == self.ruta and r.kind in (K.VAR_DECL, K.PARM_DECL, K.FIELD_DECL, *FUNCIONES) and \
                    not (r.kind == K.VAR_DECL and r.type.is_const_qualified() and r.type.get_canonical().kind in NUMEROS and not self.depende(r)):
                return True
        return False

    def recursivos(self) -> set:
        """Los struct que, siguiendo punteros, llevan a otro como ellos: nodos de una lista o de un árbol. Un Grafo, que tiene listas de nodos, no lo es."""
        lleva: Dict[str, set] = {}
        def mira(c):
            for k in c.get_children():
                if k.kind in STRUCTS and k.is_definition():
                    a = lleva.setdefault(k.spelling, set())
                    for f in k.get_children():
                        if f.kind in (K.FIELD_DECL, K.CXX_BASE_SPECIFIER):
                            a.update(re.findall(r"(?:\w+::)*(\w+)", f.type.spelling + " " + f.type.get_canonical().spelling))      # de Arbol::Nodo, Nodo
                    mira(k)
                elif k.kind in (K.NAMESPACE, K.LINKAGE_SPEC, K.UNEXPOSED_DECL, K.DECL_STMT, K.COMPOUND_STMT) or k.kind in FUNCIONES:
                    mira(k)
        for c in self.propios():
            if c.kind in STRUCTS and c.is_definition() or c.kind in FUNCIONES or c.kind in (K.NAMESPACE, K.LINKAGE_SPEC, K.UNEXPOSED_DECL):
                mira(type("_", (), {"get_children": lambda _, c=c: [c]})() if c.kind in STRUCTS else c)
        llega = {n: a & lleva.keys() for n, a in lleva.items()}
        for _ in lleva:
            nuevo = {n: a | {y for x in a for y in llega[x]} for n, a in llega.items()}
            if nuevo == llega:
                break
            llega = nuevo
        ciclo = {n for n, a in llega.items() if n in a}
        return {n for n in lleva if n and "(" not in n and (n in ciclo)}

    def struct(self, c) -> None:
        nombre = "" if "(" in c.spelling else c.spelling
        campos, bases, ajenas, suyas = [], [], [], []
        for k in c.get_children():
            if k.kind == K.FIELD_DECL and k.spelling and not k.is_bitfield():
                campos.append(k.spelling)
                if "*" in k.type.get_canonical().spelling or "_ptr<" in k.type.spelling:
                    self.nodos = True
            elif k.kind == K.CXX_BASE_SPECIFIER:
                d = k.type.get_declaration()
                (bases if d.location.file and d.location.file.name == self.ruta else ajenas).append(k.type.spelling)
            elif k.kind in FUNCIONES:
                self.funcion(k)
            elif k.kind == K.FRIEND_DECL:                 # friend M operator*(const M& a, const M& b) {…}
                for h in k.get_children():
                    if h.kind in FUNCIONES:
                        self.funcion(h)
            elif k.kind in STRUCTS and k.is_definition():
                self.struct(k)
            elif k.kind == K.ENUM_DECL:
                self.enumera(k)
            elif k.kind == K.VAR_DECL and not self.es_fija(k) and nombre and c.kind != K.CLASS_TEMPLATE:      # static int cuantos;
                suyas.append(k)
        if self.raw[c.extent.end.offset - 1:c.extent.end.offset] != b"}" or c.extent.end.line in self.sin:
            return                                       # el struct entero sale de una macro
        cuerpo = "".join(f"this->{b}::__viz_fields(__w);" for b in bases) + "".join(f"__w.vz_base(static_cast<const {b}&>(*this));" for b in ajenas)
        cuerpo += "".join(f'__w.vz_field("{f}",{f},"{nombre}");' for f in campos)
        detras = re.compile(rb"[^;]*;", re.S).match(self.raw, c.extent.end.offset)
        for k in suyas:                                  # la clase la enseña desde dentro, por si es private
            self.pon(c.extent.end.offset - 1, f" public: static auto& __viz_de_{k.spelling}() {{return {k.spelling};}} ")
            if k.is_definition() and detras:             # inline static int cuantos = 0;
                self.pon(detras.end(), self.global_(k.spelling, c))
        self.pon(c.extent.end.offset - 1, f' public: void __viz_fields(__viz::W& __w) const {{(void)__w;{cuerpo}}} static const char* __viz_nombre() {{return "{nombre}";}} '
                                             f'static constexpr bool __viz_nodo() {{return {str(nombre in self.enlazados).lower()};}} ')

    # ── funciones ────────────────────────────────────────────────────────────
    def devuelve(self, c) -> Optional[str]:
        """Tipo con el que se puede envolver el return, o None si es mejor no tocarlo."""
        return None if c.kind in (K.CONSTRUCTOR, K.DESTRUCTOR) else self.se_envuelve(c.result_type)

    def es_poca_cosa(self, t) -> bool:
        """Un struct del programa que solo lleva unos pocos números: copiarlo es inofensivo y cabe escrito, {3, 1}."""
        d = t.get_declaration()
        if d.kind not in STRUCTS or not d.location.file or d.location.file.name != self.ruta or "(" in t.spelling or d.semantic_parent.kind in FUNCIONES:
            return False
        campos = list(t.get_fields())
        return 0 < len(campos) <= 5 and all(c.type.get_canonical().kind in NUMEROS and not c.is_bitfield() for c in campos) and \
            not any(h.kind == K.CXX_BASE_SPECIFIER or h.kind == K.CONSTRUCTOR and (h.is_copy_constructor() or h.is_move_constructor()) for h in d.get_children())

    def se_envuelve(self, t) -> Optional[str]:
        canon = t.get_canonical()
        if canon.kind in NUMEROS or canon.spelling in ("std::string", "std::basic_string<char>"):
            return canon.spelling if canon.kind != TK.ENUM else t.spelling
        if canon.kind == TK.POINTER and "(" not in canon.spelling:
            return t.spelling
        if re.fullmatch(r"std::pair<[\w ]+, [\w ]+>", canon.spelling):
            return canon.spelling
        if canon.spelling.startswith("std::vector<") and not set(re.findall(r"\w+", canon.spelling)) - LISTAS:
            return canon.spelling
        if canon.kind == TK.RECORD and self.es_poca_cosa(canon):
            return canon.spelling
        if canon.kind == TK.UNEXPOSED and re.fullmatch(r"\w+", t.spelling) and t.spelling != "auto":      # T, en una plantilla
            return t.spelling
        return None

    def funcion(self, c, lambda_: str = "") -> None:
        cuerpo = next((k for k in c.get_children() if k.kind == K.COMPOUND_STMT), None)
        nombre = lambda_ or c.spelling.split("<")[0]
        if nombre.startswith(("operator new", "operator delete")):
            self.nuevo_propio = True
        if cuerpo is None or c.kind == K.DESTRUCTOR or nombre.startswith("operator") and not self.es_algoritmo(nombre, cuerpo):
            return
        if not self.es_llave(cuerpo) or self.ha_fallado(c):
            self.a_ciegas.append(nombre)
            return
        if not lambda_ and re.search(rb"\b(constexpr|consteval)\b", self.raw[c.extent.start.offset:cuerpo.extent.start.offset]):
            return
        dueno = c.semantic_parent
        if not lambda_ and dueno is not None and dueno.kind in STRUCTS and c.kind != K.CONSTRUCTOR and "(" not in dueno.spelling:
            nombre = f"{dueno.spelling}.{nombre}"
        params = [p for p in c.get_children() if p.kind == K.PARM_DECL and p.spelling and "..." not in self.texto(p)
                  and not es_funcion(p.type.get_canonical().spelling.removesuffix(" &"))
                  and not (lambda_ and re.match(r"\s*(const\s+)?auto\b", self.texto(p)) and re.search(r"\b(self|dfs|f|rec|go)\b", p.spelling))]
        self.n += 1
        marco = f"vzF_{self.n}"
        antes, este = (getattr(self, "ret", None), self.hay_this), self.con_this(c, cuerpo, lambda_)
        mismas, copias = self.captura(c, cuerpo) if lambda_ else ([], [])
        cab = f'__viz::vz_frame {marco}("{nombre}");' + (f"{marco}.vz_este(this);" if este else "") + (f"{marco}.vz_usa({','.join(mismas)});" if mismas else "")
        cab += "".join(self.var(p.spelling, p.type) for p in params) + f"{marco}.vz_entra({c.extent.start.line});" + "".join(self.var(n, None) for n in copias)
        fuera, self.marco = getattr(self, "marco", ""), marco
        self.ret, self.hay_this = (self.devuelve(c) if not lambda_ else self.devuelve_lambda(c)), este
        self.bloque(cuerpo, cab, sale=f"{marco}.vz_sale();")
        self.ret, self.hay_this = antes
        self.marco = fuera

    @staticmethod
    def es_algoritmo(nombre: str, cuerpo) -> bool:
        """El * de dos matrices se quiere ver por dentro. El de dos puntos no, ni el < con el que se ordena, ni el >> con el que se lee una lista."""
        return re.fullmatch(r"operator[-+*/%^&|]=?", nombre) is not None and any(x.kind in BUCLES for x in cuerpo.walk_preorder())

    def captura(self, c, cuerpo) -> Tuple[List[str], List[str]]:
        """Lo que una lambda usa de la función en la que está. Lo que coge por referencia es lo mismo de fuera, `[&] { total += x; }`, y se tiene que ver cómo cambia;
        lo que coge por valor es una copia suya, y lo que estrena, `[k = 0]`, también es suyo."""
        ini, abre, fin = c.extent.start.offset, cuerpo.extent.start.offset, c.extent.end.offset
        m = re.match(r"\s*\[([^\]]*)\]", self.raw[ini:abre].decode(errors="replace"))
        dice, mismas, suyas = [x.strip() for x in m[1].split(",")] if m else [], {}, {}      # type: List[str], Dict[str, None], Dict[str, None]
        for x in cuerpo.walk_preorder():
            d = x.referenced if x.kind == K.DECL_REF_EXPR and x.spelling and x.spelling not in mismas and x.spelling not in suyas else None
            if d is None or d.kind not in (K.VAR_DECL, K.PARM_DECL, K.UNEXPOSED_DECL) or d.semantic_parent is None or d.semantic_parent.kind in (K.TRANSLATION_UNIT, K.NAMESPACE, *STRUCTS) or \
                    d.location.file is None or d.location.file.name != self.ruta:
                continue
            tipo = d.type.get_canonical()
            if es_funcion(tipo.spelling.removesuffix(" &")) or d.kind == K.VAR_DECL and self.es_fija(d):
                continue
            if ini <= d.location.offset < fin:
                if d.kind == K.VAR_DECL and d.location.offset < abre:
                    suyas[d.spelling] = None
            elif d.storage_class == ci.StorageClass.STATIC or "&" + d.spelling in dice or "&" in dice and d.spelling not in dice:      # una static no hace falta capturarla: es siempre la misma
                mismas[d.spelling] = None
            elif ("=" in dice or d.spelling in dice) and (tipo.get_pointee() if tipo.kind == TK.LVALUEREFERENCE else tipo).kind in NUMEROS | {TK.POINTER}:
                suyas[d.spelling] = None
        return list(mismas), list(suyas)

    def con_this(self, c, cuerpo, lambda_: str) -> bool:
        """¿Se puede decir `this` ahí dentro?"""
        cabeza = self.raw[c.extent.start.offset:cuerpo.extent.start.offset].decode(errors="replace")
        if lambda_:
            return self.hay_this and re.match(r"\s*\[\s*(?:[&=]|[^\]]*\bthis\b)", cabeza) is not None
        dueno = c.semantic_parent
        return dueno is not None and dueno.kind in STRUCTS and not re.search(r"\bstatic\b", cabeza.split("(")[0])

    def devuelve_lambda(self, c) -> Optional[str]:
        """El -> tipo de la lambda. Si no lo pone, "auto": el que tenga lo que devuelve."""
        m = re.search(r"->\s*([^{]+?)\s*$", self.texto(c).split("{", 1)[0])
        if not m:
            return "auto"
        return m.group(1) if m.group(1) in ("int", "long long", "ll", "bool", "double", "char", "string", "long", "ld") else None

    def bloque(self, b, cab: str = "", solo_pasos: bool = False, sale: str = "") -> None:
        """Un { ... }: una sonda delante de cada instrucción."""
        if not self.es_llave(b):
            return
        if cab:
            self.pon(b.extent.start.offset + 1, cab)
        hijos, pos, i = [h for h in b.get_children() if h.kind != K.NULL_STMT], b.extent.start.offset + 1, 0
        while i < len(hijos):
            st, juntas = hijos[i], [hijos[i]]
            if st.extent.start.offset >= pos:
                pos = max(pos, self.fin(st))
                while i + 1 < len(hijos) and hijos[i + 1].extent.start.offset < pos:       # las que salen de la misma macro
                    i += 1
                    juntas.append(hijos[i])
                    pos = max(pos, self.fin(hijos[i]))
                if len(juntas) > 1:
                    self.de_una_macro(juntas, solo_pasos)
                else:
                    self.instruccion(st, solo_pasos)
            i += 1
        # Y otra al cerrar, para que se vea lo que ha hecho la última línea.
        if hijos and hijos[-1].kind not in SALTOS:
            self.pon(b.extent.end.offset - 1, f"__viz::vz_fin({hijos[-1].extent.end.line});{sale}")

    def de_una_macro(self, juntas, solo_pasos: bool) -> None:
        """#define LEE(x) int x; cin >> x;   o   #define CASOS int t; cin >> t; while (t--)   En medio no se puede poner nada: LEE(n) es un paso,
        y las variables de CASOS se ven dentro del bucle."""
        primera, ultima = juntas[0], juntas[-1]
        self.pon(primera.extent.start.offset, f"__viz::vz_step({primera.extent.start.line});")
        if solo_pasos or any(x.extent.start.offset != primera.extent.start.offset for x in juntas):       # if (x) DOS(a, b);  y la segunda va fuera
            return
        vars_ = [v for x in juntas if x.kind == K.DECL_STMT for v in self.declaradas(list(x.get_children()))]
        if ultima.extent.end.offset <= self.fin_de_macro(primera.extent.start.offset):
            self.pon(max(map(self.fin, juntas)), "".join(self.var(n, t) for n, t in vars_))
        elif ultima.kind in BUCLES:
            self.bucle(ultima, list(ultima.get_children()), vars_)

    def se_abre(self, b) -> bool:
        """¿Se puede poner algo al principio de este cuerpo?"""
        if b.kind in (K.COMPOUND_STMT, K.NULL_STMT):
            return b.kind == K.COMPOUND_STMT and self.es_llave(b)
        if not self.en_macro(b):
            return True
        if self.define(re.compile(rb"\w*").match(self.raw, b.extent.start.offset)[0], rb"[ \t]+else\b"):      # #define elif else if
            return False
        return b.kind in BUCLES or b.kind == K.IF_STMT or self.raw[:self.fin(b)].endswith(b";")

    def cuerpo(self, st, cab: str = "", sale: str = "") -> None:
        """Cuerpo de un bucle o de un if: si es una sola instrucción, se le ponen llaves. `cab` va al principio y `sale`, al final."""
        if st.kind == K.COMPOUND_STMT:
            self.bloque(st, cab, sale=sale)
        elif self.se_abre(st):
            self.pon(st.extent.start.offset, "{" + cab)
            self.instruccion(st)
            self.pon(self.fin(st), "}" if st.kind in SALTOS else f"__viz::vz_fin({st.extent.end.line});{sale}}}")
        elif st.kind != K.NULL_STMT:
            self.partes(st)
        elif cab and not self.en_macro(st) and self.raw[st.extent.start.offset:st.extent.start.offset + 1] == b";":      # while (…); también da vueltas, y puede no acabar
            self.pon(st.extent.start.offset, "{" + cab)
            self.pon(st.extent.start.offset + 1, "}")

    def instruccion(self, st, solo_pasos: bool = False) -> None:
        k = st.kind
        if k == K.COMPOUND_STMT:
            return self.bloque(st)
        hijos = list(st.get_children())
        if k in (K.CASE_STMT, K.DEFAULT_STMT, K.LABEL_STMT):
            if hijos and hijos[-1].kind.is_statement() or hijos and k == K.DEFAULT_STMT or len(hijos) > 1:
                self.instruccion(hijos[-1], solo_pasos)
            return
        ramas = self.ramas(st, hijos) if k == K.IF_STMT else []
        if k != K.NULL_STMT and not (k == K.DECL_STMT and all(map(self.sin_valor, hijos))):
            sonda = "vz_if" if ramas and self.se_abre(ramas[0]) else "vz_break" if k == K.BREAK_STMT else "vz_vuelve" if k == K.RETURN_STMT else "vz_step"
            self.pon(st.extent.start.offset, f"__viz::{sonda}({st.extent.start.line});" + (self.otra[-1] if k == K.CONTINUE_STMT and self.otra else ""))
        self.partes(st, solo_pasos)

    def partes(self, st, solo_pasos: bool = False) -> None:
        """Lo que una instrucción tiene dentro. Delante no pone nada."""
        k, hijos = st.kind, list(st.get_children())
        if k == K.DECL_STMT:
            self.declaracion(st, hijos, solo_pasos)
        elif k == K.RETURN_STMT:
            self.retorno(st, hijos)
        elif k.is_expression() and not self.en_macro(st):
            self.lee(st)
        elif k in BUCLES and hijos:
            self.bucle(st, hijos)
        elif k == K.IF_STMT:
            for i, b in enumerate(self.ramas(st, hijos)):
                cab = "__viz::vz_si();" if i == 0 and self.se_abre(b) else ""
                if b.kind == K.IF_STMT and not self.en_macro(b):       # else if
                    self.pon(b.extent.start.offset, "{" + cab)
                    self.instruccion(b)
                    self.pon(self.fin(b), "}")
                else:
                    self.cuerpo(b, cab)
        elif k == K.SWITCH_STMT:
            if hijos and hijos[-1].kind == K.COMPOUND_STMT:
                self.bloque(hijos[-1], solo_pasos=True)  # un case no puede saltar por encima de una declaración
        elif k in (K.CXX_TRY_STMT, K.CXX_CATCH_STMT):
            for h in hijos:
                if h.kind == K.COMPOUND_STMT:
                    self.bloque(h)
                elif h.kind == K.CXX_CATCH_STMT:
                    for b in h.get_children():
                        if b.kind == K.COMPOUND_STMT:
                            self.bloque(b)

    def lee(self, st) -> None:
        """scanf("%d", &n);  cin >> n;  getline(cin, s);  Si ahí ya no se puede leer, que se sepa: ver lectura.py."""
        t, linea = self.texto(st), st.extent.start.line
        if st.spelling in ("scanf", "fscanf") and "%n" not in t:
            self.pon(st.extent.start.offset, f"__viz::vz_lee({linea},{len(list(st.get_arguments())) - (1 if st.spelling == 'scanf' else 2)},")
            self.pon(st.extent.end.offset, ")")
        else:
            de = re.match(r"((?:std\s*::\s*)?\w+)\s*>>|(?:std\s*::\s*)?getline\s*\(\s*((?:std\s*::\s*)?\w+)\s*,", t)
            if de:
                self.pon(self.fin(st), f"__viz::vz_leido({linea},{de[1] or de[2]});")

    def sin_valor(self, d) -> bool:
        """int n;  No hace nada que se pueda ver: no es un paso."""
        return d.kind == K.VAR_DECL and d.type.get_canonical().kind in NUMEROS and d.storage_class != ci.StorageClass.STATIC and \
            all(h.kind in (K.TYPE_REF, K.NAMESPACE_REF, K.TEMPLATE_REF) for h in d.get_children())

    def declaracion(self, st, hijos, solo_pasos: bool) -> None:
        vars_ = self.declaradas(hijos)
        if vars_ and not solo_pasos:
            self.pon(self.fin(st), "".join(self.var(n, t) for n, t in vars_))

    def declaradas(self, hijos) -> List[Tuple[str, object]]:
        """Las variables de una declaración que se van a enseñar. De paso, mira dentro de sus lambdas."""
        vars_: List[Tuple[str, object]] = []
        for d in hijos:
            canon = d.type.get_canonical().spelling if d.kind == K.VAR_DECL else ""
            if d.kind == K.VAR_DECL and d.spelling and not d.spelling.startswith("["):
                if es_funcion(canon) or canon == "auto":
                    self.lambdas(d)
                else:
                    if not self.es_fija(d):
                        vars_.append((d.spelling, d.type))
                    self.lambdas(d)
            elif d.kind in STRUCTS and d.is_definition():
                self.struct(d)
            elif d.kind == K.ENUM_DECL:
                self.enumera(d)
            elif d.kind == K.UNEXPOSED_DECL or d.kind == K.VAR_DECL:    # auto [a, b] = ...
                vars_ += [(n, None) for n in self.enlaces(d)]
        return vars_

    def retorno(self, st, hijos) -> None:
        if not hijos and not self.en_macro(st):
            self.pon(st.extent.start.offset, f"{self.marco}.vz_sale();")
        if not (self.retornos and self.ret and hijos) or self.en_macro(st):
            return
        e = hijos[0]
        fin = self.fin(st)
        ini = st.extent.start.offset + len("return")
        if self.raw[st.extent.start.offset:ini] != b"return" or self.raw[fin - 1:fin] != b";" or e.extent.start.offset < ini:
            return
        tipo = self.se_envuelve(e.type) if self.ret == "auto" else self.ret
        if not tipo:
            return
        # Entre paréntesis por si lleva comas: return x = 1, y = 0, a;   Pero return {a, b}; no los admite.
        abre, cierra = ("", "") if re.match(rb"(?:\s|//[^\n]*\n|/\*.*?\*/)*\{", self.raw[ini:fin], re.S) else ("(", ")")
        self.pon(ini, f" __viz::vz_ret<{tipo if '*' in tipo else tipo.removeprefix('const ')}>({abre}")      # const char* no es char*
        self.pon(fin - 1, f"{cierra},{st.extent.start.line})")

    def bucle(self, st, hijos, antes: Sequence[Tuple[str, object]] = ()) -> None:
        """`antes`: variables que se declaran justo antes, en la misma macro."""
        linea, ini = st.extent.start.line, st.extent.start.offset
        propias = [*antes, *self.del_for(st, hijos)]
        cuerpos = [hijos[0] if st.kind == K.DO_STMT else hijos[-1]]
        while len(cuerpos) == 1 and cuerpos[0].extent.start.offset <= ini and cuerpos[0].kind in (*BUCLES - {K.DO_STMT}, K.IF_STMT):
            dentro = list(cuerpos[0].get_children())     # #define CASILLAS(i, j) for (…) for (…)
            propias += self.del_for(cuerpos[0], dentro)
            cuerpos = dentro[1:] if cuerpos[0].kind == K.IF_STMT else dentro[-1:]
        if any(b.extent.start.offset <= ini or b.kind == K.COMPOUND_STMT and not self.es_llave(b) for b in cuerpos):
            return
        # Al empezar cada vuelta y al salir del bucle, lo último que ha corrido es su condición.
        empieza, acaba = ("vz_vuelta", "vz_acaba") if st.kind == K.CXX_FOR_RANGE_STMT else ("vz_sigue", "vz_deja") if self.decide(st, hijos) else ("vz_linea", "vz_fuera")
        self.nbucles += 1
        mira = f"{st.extent.end.line if st.kind == K.DO_STMT else linea},{self.nbucles}"
        cab = f"__viz::{empieza}({mira},{linea},{st.extent.end.line});" + "".join(self.var(n, t) for n, t in propias)
        if propias:
            cab += f"__viz::vz_fin({linea});"
        self.otra.append(f"__viz::vz_otra({mira.split(',')[0]});")
        for b in cuerpos:
            self.cuerpo(b, cab, self.otra[-1])
        self.otra.pop()
        self.pon(self.fin(st), f"__viz::{acaba}({mira});")

    def del_for(self, st, hijos) -> List[Tuple[str, object]]:
        """Las variables que se declaran en su cabecera."""
        res: List[Tuple[str, object]] = []
        if st.kind in (K.FOR_STMT, K.CXX_FOR_RANGE_STMT) and len(hijos) > 1:
            primero = hijos[0]
            for d in (list(primero.get_children()) if primero.kind == K.DECL_STMT else [primero]):
                if d.kind == K.VAR_DECL and d.spelling and not d.spelling.startswith("["):
                    if not (st.kind == K.CXX_FOR_RANGE_STMT and self.es_fila(d, hijos[1:-1])):
                        res.append((d.spelling, d.type))
                elif d.kind in (K.VAR_DECL, K.UNEXPOSED_DECL):
                    res += [(n, None) for n in self.enlaces(d)]
        return res

    def decide(self, st, hijos) -> bool:
        """¿Dice algo que un while siga o no? «while (lo < hi)», sí; «while (t--)», «while (cin >> x)» o «while (true)», no. Y en
        «while (…) if (…)», en una línea, lo que interesa es el if."""
        b = hijos[-1]
        return st.kind == K.WHILE_STMT and not self.en_macro(st) and b.kind != K.NULL_STMT and self.se_abre(b) and not (b.kind == K.IF_STMT and b.extent.start.line == hijos[0].extent.end.line) and \
            not re.fullmatch(r"\s*(?:true|1|\w+\s*--(?:\s*>\s*0)?|--\s*\w+)\s*|.*\b(?:cin|scanf|getline|read)\b.*", self.texto(hijos[0]), re.S)

    @staticmethod
    def es_fila(d, donde) -> bool:
        """for (auto& fila : m): es un trozo de m, que ya se ve."""
        t = d.type.get_canonical()
        return t.kind == TK.LVALUEREFERENCE and (t.get_pointee().kind == TK.CONSTANTARRAY or re.match(r"(const )?std::(vector|array|deque)<", t.get_pointee().spelling)) and \
            any(x.kind in (K.DECL_REF_EXPR, K.MEMBER_REF_EXPR) for x in donde)

    def ramas(self, st, hijos):
        """El «entonces» y el «si no» de un if: lo que hay detrás del paréntesis de la condición."""
        prof, cierre, archivo = 0, None, st.extent.start.file
        donde = [ci.SourceLocation.from_offset(self.tu, archivo, x.offset) for x in (st.extent.start, st.extent.end)]
        trozos = list(self.tu.get_tokens(extent=ci.SourceRange.from_locations(*donde)))[1:]      # como están escritos: si es una macro, sin expandir
        for t in trozos if not self.en_macro(st) or trozos and trozos[0].spelling == "(" else ():
            if t.spelling == "(":
                prof += 1
            elif t.spelling == ")":
                prof -= 1
                if prof == 0:
                    cierre = t.extent.end.offset
                    break
        return [c for c in hijos if cierre is not None and c.extent.start.offset >= cierre]

    def bitsets(self) -> None:
        """b[i], en un bitset: si i se sale no avisa nadie, ni el compilador ni la librería."""
        for c in self.propios():
            for n in c.walk_preorder():
                if n.kind == K.CALL_EXPR and n.spelling == "operator[]":
                    de, *_, i = n.get_children()
                    m = re.match(r"(?:const )?std::(?:__\w+::)?(?:__viz_)?bitset<(\d+)", de.type.get_canonical().spelling)
                    if m and n.extent.start.line not in self.sin and not self.en_macro(n) and not self.en_macro(i) and self.raw[n.extent.end.offset - 1:n.extent.end.offset] == b"]":
                        self.pon(i.extent.start.offset, f"__viz::vz_bit({m[1]},")
                        self.pon(n.extent.end.offset - 1, ")")

    def iteradores(self) -> None:
        """*s.begin() de un set vacío, o *it cuando un find no ha encontrado nada: no falla, y da cualquier cosa. Lo que va detrás de un *, o delante de
        un ->, si es un iterador, pasa antes por vz_vivo."""
        limpio = self.limpio()
        archivo = ci.File.from_name(self.tu, self.ruta)
        en = lambda i: ci.Cursor.from_location(self.tu, ci.SourceLocation.from_offset(self.tu, archivo, i))      # noqa: E731
        todo = {m[1]: m[2] for m in re.finditer(rb"#[ \t]*define[ \t]+(\w+)\((\w+)\)[ \t]+\(?\2\)?\.(begin)\(\)[ \t]*,[ \t]*\(?\2\)?\.end\(\)", self.raw)}      # #define all(v) v.begin(), v.end()
        for m in re.finditer(rb"->|\*|\.\s*erase\s*\(", limpio):
            if m[0] != b"->":
                antes = limpio[:m.start()].rstrip()[-12:]
                if m[0] == b"*" and re.search(rb"[\w)\]*]$", antes) and not re.search(rb"\b(?:return|case|else|do)$", antes):
                    continue                                              # una multiplicación, o un tipo
                ini = re.compile(rb"\s*").match(limpio, m.end()).end()
                fin, ultimo = _hasta(limpio, ini)
                if m[0] != b"*" and not re.compile(rb"\s*\)").match(limpio, fin):      # s.erase(it++), con lo que sea dentro
                    continue
            else:
                fin = len(limpio[:m.start()].rstrip())
                ini, ultimo = _desde(limpio, fin)
            if fin <= ini or limpio.count(b"\n", 0, ini) + 1 in self.sin:
                continue
            t = en(ultimo).type.get_canonical().spelling
            que = _ITERADOR.match(t)
            if que:
                abre = f"__viz::vz_vivo<{1 if que['arbol'] else 2 if que['hash'] else 3}>("
                cierra = ")"
            elif _DE_VECTOR.match(t) and m[0] in (b"*", b"->"):
                de = _BUSCA_EN.match(limpio[ini:fin])
                if not de and re.fullmatch(rb"\w+", limpio[ini:fin]):     # auto it = lower_bound(v.begin(), v.end(), x); … *it
                    otras = list(re.finditer(rb"\b" + limpio[ini:fin] + rb"\s*=(?!=)\s*", limpio[max(0, ini - 4000):ini]))
                    de = _BUSCA_EN.match(limpio, max(0, ini - 4000) + otras[-1].end()) if otras else None
                quien = de and (de["de"] if de["de"] and de["de"] == de["a"] else de["macro_de"] if de["macro"] in todo else None)
                if not quien:
                    continue
                abre, cierra = "__viz::vz_antes(", f",{quien.decode()}.end())"
            else:
                continue
            self.rodea(ini, fin, abre, cierra)
        for m in re.finditer(rb"--\s*([A-Za-z_]\w*)\b(?!\s*[\[(.]|\s*->)|(?<![\w.>])([A-Za-z_]\w*)\s*--|\bprev\s*\(\s*([A-Za-z_]\w*)\s*[,)]|\bprev\s*\(\s*([A-Za-z_][\w.]*\.end\s*\(\))\s*\)", limpio):
            k = next(k for k in (1, 2, 3, 4) if m[k])
            t = _ITERADOR.match(en(m.start(k) if k < 4 else limpio.rfind(b"(", 0, m.end(4))).type.get_canonical().spelling)
            if t and t["arbol"] and limpio.count(b"\n", 0, m.start()) + 1 not in self.sin:
                self.rodea(m.start(k), m.end(k), "__viz::vz_hay_antes(", ")")

    def punteros(self) -> None:
        """p[i], con p = new int[n] o un parámetro int a[]: si i se sale, no se entera nadie."""
        limpio = self.limpio()
        archivo = ci.File.from_name(self.tu, self.ruta)
        for m in re.finditer(rb"(?<![\w.>\])])((?:[A-Za-z_]\w*(?:\[[\w+\- .]*\])*(?:\.|->))*[A-Za-z_]\w*(?:\[[\w+\- .]*\])*)\s*(\[)", limpio):
            fin = _pareja(limpio, m.start(2), 1)
            c = ci.Cursor.from_location(self.tu, ci.SourceLocation.from_offset(self.tu, archivo, m.start(2)))
            if fin < 0 or c.kind != K.ARRAY_SUBSCRIPT_EXPR or limpio.count(b"\n", 0, m.start()) + 1 in self.sin or not limpio[m.end():fin].strip():
                continue
            de = next(iter(c.get_children()))
            while de.kind in (K.UNEXPOSED_EXPR, K.PAREN_EXPR) and (h := list(de.get_children())):
                de = h[0]
            if de.type.get_canonical().kind in (TK.POINTER, TK.INCOMPLETEARRAY) or de.kind == K.DECL_REF_EXPR and de.referenced is not None and de.referenced.kind == K.PARM_DECL and de.type.get_canonical().kind == TK.CONSTANTARRAY:      # int a[5], en un parámetro, también es un puntero
                self.rodea(m.end(), fin, f"__viz::vz_dentro({m[1].decode()},", ")")

    def limpio(self) -> bytes:
        """El programa sin comentarios, textos ni #define, byte a byte."""
        blanco = lambda m: re.sub(rb"[^\n]", b" ", m[0])      # noqa: E731
        return re.sub(rb"(?m)^[ \t]*#(?:[^\n]*\\\n)*[^\n]*", blanco, re.sub(_TEXTO.encode(), blanco, self.raw, flags=re.S))

    def rodea(self, ini: int, fin: int, abre: str, cierra: str) -> None:
        """Alrededor de una expresión, por dentro de lo que se ponga alrededor de toda la instrucción. De dos que empiezan igual, la larga por fuera."""
        self.ins.append((ini, 10 ** 9 - (fin - ini), abre))
        self.ins.append((fin, -10 ** 9 + (fin - ini), cierra))

    def enlaces(self, d) -> List[str]:
        m = re.search(r"\[([\w\s,]+)\]", self.texto(d))
        return [x.strip() for x in m.group(1).split(",") if x.strip()] if m else []

    def lambdas(self, d) -> None:
        """auto dfs = [&](int u) {...};  y  function<void(int)> dfs = [&](int u) {...};"""
        def busca(n):
            for c in n.get_children():
                if c.kind == K.LAMBDA_EXPR:
                    return c
                r = busca(c)
                if r is not None:
                    return r
            return None
        c = busca(d)
        if c is None:
            return
        previo = self.raw[d.location.offset + len(d.spelling.encode()):c.extent.start.offset].decode(errors="replace")
        if LAMBDA_CON_NOMBRE.fullmatch(previo):
            self.funcion(c, lambda_=d.spelling)
