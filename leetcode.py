"""leetcode.py — una clase Solution, sin main: se la llama como lo haría LeetCode.

Allí se entrega solo la clase. Se pega tal cual, se pone la entrada como sale en el enunciado, y esto hace de juez:
busca el método, le da la entrada y escribe lo que devuelve.

    nums = [2,7,11,15], target = 9          como en los ejemplos
    [2,7,11,15]                             o un valor por línea, como en los casos de prueba
    9
    ["LRUCache","put","get"]                y en los problemas de diseñar una clase, a quién se llama
    [[2],[1,5],[1]]                         y con qué

ListNode y TreeNode se dan por definidos, como allí. Aquí está la parte de Python y lo que es igual en los dos
lenguajes; la de C++ lee la entrada en cpp/leetcode.hpp, y así sirve para todos los casos sin volver a compilar.
"""
from __future__ import annotations

import ast
import json
import re
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

Metodo = Tuple[str, List[str]]                            # (nombre, parámetros)


class FaltaEntrada(Exception):
    """El programa está bien, pero con lo que hay en la entrada no se le puede llamar."""


# ── Leer la entrada ───────────────────────────────────────────────────────────
def limpia(texto: str) -> str:
    """De un ejemplo copiado entero («Input: … Output: … Explanation: …»), solo la entrada."""
    m = re.search(r"^\s*(?:Input|Entrada)\s*:?", texto, re.I)
    if m:
        texto = texto[m.end():]
    return re.split(r"^\s*(?:Output|Salida|Explanation|Explicación)\s*:", texto, maxsplit=1, flags=re.I | re.M)[0]


def lee(texto: str) -> List[Tuple[Optional[str], Any]]:
    """'nums = [1,2], k = 3' → [('nums', [1, 2]), ('k', 3)]. Sin nombres, None. ValueError si hay algo que no es un valor."""
    texto, i, res = limpia(texto), 0, []
    descifra = json.JSONDecoder()
    while True:
        i = re.compile(r"[\s,;]*").match(texto, i).end()
        if i == len(texto):
            return res
        m = re.compile(r"([A-Za-z_]\w*)\s*=\s*").match(texto, i)
        nombre, i = (m.group(1), m.end()) if m else (None, i)
        s = re.compile(r"'([^']*)'").match(texto, i)
        if s:
            v, i = s.group(1), s.end()
        else:
            try:
                v, i = descifra.raw_decode(texto, i)
            except json.JSONDecodeError:
                raise ValueError(texto[i:i + 20]) from None
        res.append((nombre, v))


def elige(metodos: Sequence[Metodo], codigo: str, nombres: Sequence[Optional[str]]) -> Metodo:
    """A qué método llama el juez: al que tiene esos parámetros y, si hay varios, al que no llama ningún otro."""
    if None not in nombres and nombres:
        suyos = [m for m in metodos if set(m[1]) == set(nombres)]
    else:
        suyos = [m for m in metodos if len(m[1]) == len(nombres)]
    def usado(m: Metodo) -> bool:
        veces = len(re.findall(rf"\b{re.escape(m[0])}\s*\(", codigo))
        dentro = re.search(rf"\b{re.escape(m[0])}\s*\((?:(?!\n    \S).)*", codigo, re.S)      # sus propias llamadas recursivas no cuentan
        return veces > (len(re.findall(rf"\b{re.escape(m[0])}\s*\(", dentro.group())) if dentro else 1)
    libres = [m for m in metodos if not usado(m)] or list(metodos)
    return next((m for m in suyos if m in libres), suyos[0] if suyos else libres[0])


def pide(m: Metodo, hay: int) -> str:
    """Qué hay que escribir en la entrada."""
    ejemplo = ", ".join(f"{p} = …" for p in m[1])
    return f"«{m[0]}» recibe {' y '.join([', '.join(m[1][:-1]), m[1][-1]] if len(m[1]) > 1 else m[1])}: escríbelo en la entrada, como en LeetCode: {ejemplo}" if m[1] else f"«{m[0]}» no recibe nada, y en la entrada hay {hay} valores"


def sin_clase(traza: Dict[str, Any]) -> None:
    """Solution.dfs(…) → dfs(…): todo está dentro de esa clase, y repetirlo en cada llamada solo estorba."""
    for p in traza["pasos"]:
        if p.get("llamada"):
            p["llamada"]["texto"] = p["llamada"]["texto"].replace("Solution.", "", 1)


def no_tiene(metodo: str) -> str:
    return f"En la entrada se llama a «{metodo}», y la clase aún no tiene ningún método con ese nombre"


def disena(codigo: str, valores: Sequence[Tuple[Optional[str], Any]]) -> Optional[str]:
    """El nombre de la clase, si la entrada es la de un problema de diseñar una: ["LRUCache", "put", …] y [[2], [1, 1], …]."""
    if len(valores) == 2 and all(isinstance(v, list) and v for _, v in valores) and len(valores[0][1]) == len(valores[1][1]):
        n = valores[0][1][0]
        if isinstance(n, str) and re.search(rf"\b(?:class|struct)\s+{re.escape(n)}\b", codigo):
            return n
    return None


# ── Python ────────────────────────────────────────────────────────────────────
# Lo que LeetCode da por importado, sacado de los módulos que el programa ya puede usar.
PREVIO = """
from typing import *
from collections import *
from heapq import heappush, heappop, heapify, heapreplace, heappushpop, nlargest, nsmallest, merge
from bisect import bisect_left, bisect_right, bisect, insort, insort_left, insort_right
from itertools import *
from functools import *
from math import *
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
"""


def de_python(codigo: str) -> bool:
    """¿Es una clase suelta, que nadie usa? Solution, o la de un problema de diseño."""
    try:
        arbol = ast.parse(codigo)
    except (SyntaxError, ValueError):
        return False
    clases = {n.name for n in arbol.body if isinstance(n, ast.ClassDef)}
    fuera = [n for n in arbol.body if not isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.Import, ast.ImportFrom))]
    usadas = {x.id for n in fuera for x in ast.walk(n) if isinstance(x, ast.Name)}
    return bool(clases) and not clases & usadas and not any(isinstance(n, (ast.Expr, ast.For, ast.While, ast.If)) and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)) for n in fuera)


def _metodos_python(codigo: str, clase: str) -> Dict[str, ast.FunctionDef]:
    c = next(n for n in ast.parse(codigo).body if isinstance(n, ast.ClassDef) and n.name == clase)
    return {f.name: f for f in c.body if isinstance(f, ast.FunctionDef)}


def juez_python(codigo: str, entrada: str) -> Optional[Callable[[Dict[str, Any]], str]]:
    """Lo que hay que hacer cuando el programa ya se ha leído: recibe sus nombres y devuelve lo que se escribe. None si no toca."""
    try:
        valores = lee(entrada)
    except ValueError:
        valores = []
    clase = disena(codigo, valores)
    if clase:
        return lambda g: _disena_python(g, clase, _metodos_python(codigo, clase), valores[0][1], valores[1][1])
    if not re.search(r"^class\s+Solution\b", codigo, re.M):
        return None
    metodos = {n: f for n, f in _metodos_python(codigo, "Solution").items() if not n.startswith("_")}
    if not metodos:
        return None
    firmas = [(n, [a.arg for a in f.args.args if a.arg != "self"]) for n, f in metodos.items()]
    m = elige(firmas, codigo, [n for n, _ in valores])
    if len(m[1]) != len(valores) or None not in [n for n, _ in valores] and {n for n, _ in valores} != set(m[1]):
        raise FaltaEntrada(pide(m, len(valores)))
    dados = {n or p: v for p, (n, v) in zip(m[1], valores)}

    def llama(g: Dict[str, Any]) -> str:
        f = metodos[m[0]]
        args = [_convierte(dados[a.arg], a.annotation, g) for a in f.args.args if a.arg != "self"]
        r = getattr(g["Solution"](), m[0])(*args)
        da = ast.unparse(f.returns) if f.returns is not None else "None"
        if r is None and re.search(r"\b(?:List|Tree)Node\b", da):            # un árbol o una lista sin nada
            return "[]"
        return escribe(args[0] if r is None and args and da == "None" else r)      # los que cambian lo que reciben
    return llama


def _disena_python(g: Dict[str, Any], clase: str, metodos: Dict[str, ast.FunctionDef], quien: List[str], con: List[Any]) -> str:
    dice, objeto = [], None
    for n, args in zip(quien, con):
        f = metodos.get("__init__" if n == clase else n)
        if f is None and n != clase:
            raise FaltaEntrada(no_tiene(n))
        pide_ = [a.annotation for a in f.args.args[1:]] if f else []
        args = [_convierte(v, t, g) for v, t in zip(args, [*pide_, *[None] * len(args)])]
        if n == clase:
            objeto = g[clase](*args)
            dice.append("null")
        else:
            dice.append(escribe(getattr(objeto, n)(*args)))
    return "[" + ",".join(dice) + "]"


def _convierte(v: Any, tipo: Optional[ast.AST], g: Dict[str, Any]) -> Any:
    """[1,2,3] → la lista enlazada, si es lo que dice el tipo del parámetro."""
    t = ast.unparse(tipo) if tipo is not None else ""
    que = "ListNode" if "ListNode" in t else "TreeNode" if "TreeNode" in t else ""
    if not que or not isinstance(v, list):
        return v
    if "List[" in t.replace("ListNode", ""):
        return [_convierte(x, ast.Name(que), g) for x in v]
    return _enlaza(v, g["ListNode"]) if que == "ListNode" else _planta(v, g["TreeNode"])


def _enlaza(v: List[Any], Nodo: Any) -> Any:
    cabeza = None
    for x in reversed(v):
        n = Nodo(x)
        n.next = cabeza
        cabeza = n
    return cabeza


def _planta(v: List[Any], Nodo: Any) -> Any:
    """[3,9,20,null,null,15,7]: por niveles, sin los hijos de los que no están."""
    if not v or v[0] is None:
        return None
    raiz, resto = Nodo(v[0]), iter(v[1:])
    fila = [raiz]
    for n in fila:
        for lado in ("left", "right"):
            x = next(resto, None)
            if x is not None:
                h = Nodo(x)
                setattr(n, lado, h)
                fila.append(h)
    return raiz


def escribe(v: Any) -> str:
    """Como lo escribe LeetCode: [0,1], true, "bab", 2.50000."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return f"{v:.5f}"
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, (list, tuple, set, frozenset)):
        return "[" + ",".join(map(escribe, v)) + "]"
    if hasattr(v, "left") and hasattr(v, "right"):
        fila, dice = [v], []
        for n in fila:                                    # crece mientras se recorre
            dice.append("null" if n is None else escribe(getattr(n, "val", None)))
            if n is not None:
                fila += [n.left, n.right]
        while dice and dice[-1] == "null":
            dice.pop()
        return "[" + ",".join(dice) + "]"
    if hasattr(v, "next"):
        dice, vistos = [], set()
        while v is not None and id(v) not in vistos:
            vistos.add(id(v))
            dice.append(escribe(getattr(v, "val", None)))
            v = v.next
        return "[" + ",".join(dice) + "]"
    return str(v)


# ── C++ ───────────────────────────────────────────────────────────────────────
_NODOS = {"ListNode": ("ListNode *next", ["val", "next"], "ListNode() : val(0), next(nullptr) {} ListNode(int x) : val(x), next(nullptr) {} ListNode(int x, ListNode *next) : val(x), next(next) {}"),
          "TreeNode": ("TreeNode *left, *right", ["val", "left", "right"], "TreeNode() : val(0), left(nullptr), right(nullptr) {} TreeNode(int x) : val(x), left(nullptr), right(nullptr) {} "
                                                                           "TreeNode(int x, TreeNode *left, TreeNode *right) : val(x), left(left), right(right) {}")}


def de_cpp(codigo: str, entrada: str) -> Optional[str]:
    """La clase a la que hay que llamar, o None si el programa tiene main o no es de estos."""
    if re.search(r"\bmain\s*\(", codigo):
        return None
    try:
        clase = disena(codigo, lee(entrada))
    except ValueError:
        clase = None
    return clase or ("Solution" if re.search(r"\b(?:class|struct)\s+Solution\b", codigo) else None)


def previo_cpp(codigo: str, sondas: bool = False) -> str:
    """Lo que LeetCode pone por delante. `sondas`: con lo que necesita cpp/viz.hpp para enseñar los nodos."""
    limpio = re.sub(r"/\*.*?\*/", "", re.sub(r"//.*", "", codigo), flags=re.S)
    res = "using namespace std;\n"
    for n, (enlaces, campos, hacen) in _NODOS.items():
        if re.search(rf"\b{n}\b", limpio) and not re.search(rf"\bstruct\s+{n}\s*\{{", limpio):
            ve = "".join(f'__w.vz_field("{c}",{c},"{n}");' for c in campos)
            res += f"struct {n} {{ int val; {enlaces}; {hacen}" + (f' void __viz_fields(__viz::W& __w) const {{{ve}}} static const char* __viz_nombre() {{return "{n}";}} static constexpr bool __viz_nodo() {{return true;}}' if sondas else "") + " };\n"
    return res


def juez_cpp(codigo: str, clase: str, firmas: Dict[str, Tuple[List[Tuple[str, str]], str]], entrada: str) -> Tuple[str, str]:
    """`firmas`: método → ([(parámetro, tipo), …], tipo que devuelve); el constructor se llama como la clase.
    Devuelve (el main que lo llama, qué decir si en otro caso falta algo en la entrada)."""
    try:
        valores = lee(entrada)
    except ValueError:
        valores = []
    toma = lambda ps, donde: "".join(f"auto __p{i} = __lc::lee<std::decay_t<{t}>>(__e, {donde(i, p)});" for i, (p, t) in enumerate(ps))      # noqa: E731
    pasa = lambda ps: ", ".join(f"__p{i}" for i in range(len(ps)))      # noqa: E731
    abre = '\nint main() { __viz::vz_frame __viz_base("main"); __lc::Entrada __e; '
    if clase != "Solution" or disena(codigo, valores):
        casos = ""
        for n, (ps, da) in firmas.items():
            llama = f"{toma(ps, lambda i, p: f'__a.at({i})')}"
            llama += f"__o = new {clase}({pasa(ps)}); std::cout << \"null\";" if n == clase else f"__o->{n}({pasa(ps)}); std::cout << \"null\";" if da == "void" else f"__lc::escribe(std::cout, __o->{n}({pasa(ps)}));"
            casos += f'if (__n == "{n}") {{ {llama} continue; }} '
        if clase not in firmas:
            casos += f'if (__n == "{clase}") {{ __o = new {clase}(); std::cout << "null"; continue; }} '
        return abre + (f'{clase}* __o = nullptr; auto __q = __e.trozos(__e.donde(0, "")), __c = __e.trozos(__e.donde(1, "")); std::cout << "["; '
                       f'for (size_t __i = 0; __i < __q.size(); ++__i) {{ if (__i) std::cout << ","; auto __n = __lc::lee<std::string>(__e, __q[__i]); auto __a = __e.trozos(__c.at(__i)); {casos}std::cerr << "LEETCODE metodo " << __n; exit(78); }} '
                       'std::cout << "]" << std::endl; }\n'), f"en la entrada van los métodos y sus argumentos: [\"{clase}\", …] y [[…], …]"
    metodos = [(n, [p for p, _ in ps]) for n, (ps, _) in firmas.items() if n != clase]
    if not metodos:
        return "\nint main() {}\n", ""
    m = elige(metodos, codigo, [n for n, _ in valores])
    falta = pide(m, len(valores))
    if len(m[1]) != len(valores) or None not in [n for n, _ in valores] and {n for n, _ in valores} != set(m[1]):
        raise FaltaEntrada(falta)
    ps, da = firmas[m[0]]
    tomados = toma(ps, lambda i, p: f'__e.donde({i}, "{p}")')
    llama = f"Solution().{m[0]}({pasa(ps)})"
    dice = f"{llama}; __lc::escribe(std::cout, __p0);" if da == "void" and ps else f"{llama};" if da == "void" else f"auto __r = {llama}; __lc::escribe(std::cout, __r);"
    return f"{abre}{tomados} {dice} std::cout << std::endl; }}\n", falta
