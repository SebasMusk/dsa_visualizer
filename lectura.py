"""lectura.py — lo que ha pasado con la entrada: si el programa la ha leído entera, si le ha faltado algo o si esperaba otra cosa.

En C++, cuando cin o scanf no encuentran lo que buscan el programa sigue como si nada, con un 0, y lo que sale mal es otra cosa. En Python,
readline() devuelve un texto vacío. Aquí se dice en qué línea ha empezado, para no buscar el fallo donde no está.

    limpia("3\\u00a04")                          →  "3 4\\n"
    de_cpp({"falta": 5, "fin": False, "quedan": 6}, …)  →  {"falta": 5, "pone": "x"}

Lo que devuelven de_cpp y de_python es la «lectura» de la traza (docs/formato_traza.md).
"""
from __future__ import annotations

import ast
import re
from typing import Any, Dict, Iterator, Optional

MUESTRA = 200                                                # letras que se enseñan de lo que ha quedado sin leer
_ESPACIOS = str.maketrans({**dict.fromkeys("\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000", " "), **dict.fromkeys("\u200b\u200c\u200d\u2060\ufeff")})


def limpia(entrada: str) -> str:
    """Como la daría un juez: lo que se copia de una web o de un PDF trae espacios que no lo son y guiones en lugar de menos, y C++ se para ahí;
    y espacios al final de las líneas, o todas con sangría, que en Python se quedan pegados a lo que da input(). Y la última línea acaba, como todas."""
    e = re.sub(r"(?<=\S)[ \t]+(?=\n|$)", "", entrada.replace("\r\n", "\n"))
    if e[:1] in (" ", "\t"):
        lineas = e.split("\n")
        sobran = min((len(x) - len(x.lstrip(" \t")) for x in lineas if x.strip()), default=0)
        e = "\n".join(x[sobran:] for x in lineas)
    if not e.isascii():
        e = re.sub(r"[\u2212\u2010-\u2014](?=\d)", "-", e.translate(_ESPACIOS))
    return e if e.endswith("\n") or not e.strip() else e + "\n"


_NO_SE_VEN = dict.fromkeys(map(chr, _ESPACIOS))
_EN_SU_LUGAR = {**dict.fromkeys("“”„‟«»″", '"'), **dict.fromkeys("‘’‚‛´′", "'"), **dict.fromkeys("−–—‐‑‒", "-"), "×": "*", "·": "*", "÷": "/", "≤": "<=", "≥": ">=", "≠": "!=", "…": "...", "；": ";", "，": ",", "（": "(", "）": ")", "：": ":", "＝": "="}


def letra_rara(linea: str) -> str:
    """Qué letra de esa línea de un programa no es la que parece, casi siempre porque se ha copiado de un PDF, de un chat o de Word: «“», «–», un espacio que no lo es… «» si no hay ninguna."""
    for x in linea:
        if x in _EN_SU_LUGAR:
            return f"«{x}» no vale en un programa: aquí se escribe «{_EN_SU_LUGAR[x]}». Suele venir de copiar de un PDF o de un chat"
    if any(x in _NO_SE_VEN for x in linea):
        return "hay un espacio que no lo es, quizá copiado de una web o de un PDF: borra los de esta línea y vuelve a escribirlos"
    raras = [x for x in linea if not x.isascii() and not x.isalpha()]
    return f"hay una letra rara, «{raras[0]}», quizá copiada de un PDF o de una web" if raras else ""


def _lo_que_sobra(texto: str) -> Dict[str, Any]:                 # {}: se ha leído entera
    """`lineas`: cuántas tienen algo, contando la que se ha quedado a medias."""
    t = texto.strip()
    return {"sobra": t[:MUESTRA], "lineas": sum(1 for x in t.split("\n") if x.strip())} if t else {}


# while (cin >> x), if (!(cin >> n)) return 0;  return scanf(…) == 2;  Ahí no poder leer no es un fallo: es como se sabe que se ha acabado.
_DE = r"(?:cin|fin|in|is|input|infile)"
_LEE = rf"\b(?:{_DE}\s*(?:>>|\.)|f?scanf|getline)"
_CONDICION = re.compile(r"\b(?:while|if|for)\s*\((?:[^()]|\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))*?" + _LEE + r"|\breturn\b[^;]*" + _LEE + r"|" + _LEE + r"[^;]*(?:\?|&&|\|\|)")
_PREGUNTA = re.compile(rf"!\s*(?:std::)?{_DE}\b|\b{_DE}\s*\.\s*(?:eof|fail|good|bad|clear|ignore|peek|rdstate|exceptions)\b|\bEOF\b|\bistream(?:buf)?_iterator\b|\bfeof\b|\b(?:while|if)\s*\(\s*(?:std::)?{_DE}\s*[)&|]")


def de_cpp(lee: Dict[str, Any], codigo: str, entrada: str, roto: bool = False) -> Optional[Dict[str, Any]]:
    """`lee`: lo que apunta viz.cpp. En qué línea ha dejado de leer (0 si no se sabe) y si es porque no quedaba nada, y los bytes sin leer.
    `roto`: no ha llegado al final, y es normal que quede algo."""
    limpio = re.sub(r"//[^\n]*|/\*.*?\*/", lambda m: "\n" * m[0].count("\n"), codigo, flags=re.S)
    n, quedan, bruto = lee.get("falta"), lee.get("quedan"), entrada.encode()
    if n is None and "fin_en" in lee and re.search(r"\bf?getc(?:har)?(?:_unlocked)?\s*\(", limpio):      # letra a letra, y se ha pasado del final
        return None if _PREGUNTA.search(limpio) else {"falta": lee["fin_en"]}
    if n is None or _PREGUNTA.search(limpio) or _CONDICION.search(limpio.split("\n")[n - 1] if n else limpio):      # si el programa pregunta si ha leído, es que cuenta con ello
        return None if roto or quedan is None else _lo_que_sobra(bruto[len(bruto) - quedan:].decode(errors="ignore"))
    res: Dict[str, Any] = {"falta": n}
    if not lee["fin"] and quedan is not None:               # se queda parado ahí: el dato en el que está es el que no esperaba
        donde = len(bruto) - quedan
        antes, detras = re.split(rb"\s", bruto[:donde][-MUESTRA:])[-1], bruto[donde:donde + MUESTRA]
        resto = detras.split(None, 1)[0] if detras[:1].strip() else b""
        igual = re.match(rb"[A-Za-z_]\w*[ \t]*=[ \t]*[^\n]{0,40}", detras)      # n = 3
        dato = (antes + (igual[0].rstrip() if igual else resto)).decode(errors="ignore")
        if dato:                                            # si se lo ha comido entero y ni así, es un número que no cabe
            res["pone" if resto else "grande"] = dato
    return res


def _cuenta_con_que_acabe(codigo: str) -> bool:
    """while True: s = sys.stdin.readline(); if not s: break   Al programa le sirve que readline() no devuelva nada."""
    arbol = ast.parse(codigo)
    nodos = list(ast.walk(arbol))
    suyas = {"input"} | {t.id for n in nodos if isinstance(n, ast.Assign) and isinstance(n.value, ast.Attribute) and n.value.attr == "readline" for t in n.targets if isinstance(t, ast.Name)}

    def lee(n: ast.AST) -> bool:
        return any(isinstance(c, ast.Call) and (isinstance(c.func, ast.Attribute) and c.func.attr == "readline" or isinstance(c.func, ast.Name) and c.func.id in suyas) for c in ast.walk(n))

    def preguntados(t: ast.AST) -> Iterator[ast.AST]:        # lo que un if mira si está vacío
        if isinstance(t, ast.UnaryOp):
            yield from preguntados(t.operand)
        elif isinstance(t, ast.BoolOp):
            for v in t.values:
                yield from preguntados(v)
        elif isinstance(t, ast.Compare):
            lados = [t.left, *t.comparators]
            if any(isinstance(x, ast.Constant) and x.value in ("", b"", None) or isinstance(x, ast.List) and not x.elts for x in lados) or any(isinstance(x, ast.Call) and getattr(x.func, "id", "") == "len" for x in lados):
                for x in lados:
                    yield from preguntados(x)
        elif isinstance(t, ast.Call):
            yield t
            for x in [*t.args, t.func]:
                yield from preguntados(x)
        elif isinstance(t, ast.Attribute):
            yield from preguntados(t.value)
        else:
            yield t

    suyas |= {f.name for f in nodos if isinstance(f, ast.FunctionDef) and any(isinstance(r, ast.Return) and r.value is not None and lee(r.value) for r in ast.walk(f))}
    leidas = {t.id for n in nodos if isinstance(n, (ast.Assign, ast.NamedExpr)) and lee(n.value) for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) if isinstance(t, ast.Name)}
    for n in nodos:
        if isinstance(n, (ast.If, ast.While, ast.IfExp)) and any(isinstance(x, ast.Name) and x.id in leidas or isinstance(x, (ast.Call, ast.NamedExpr)) and lee(x) for x in preguntados(n.test)):
            return True
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "iter" and len(n.args) == 2:       # iter(sys.stdin.readline, "")
            return True
    return False


def de_python(codigo: str, falta: int, error: Optional[Dict[str, Any]], sin_leer: str, ultima: Any = None) -> Optional[Dict[str, Any]]:
    """`falta`: la línea en la que readline() no tenía ya nada, o 0. `error`: con el que ha acabado, si no ha acabado bien. `ultima`: de lo
    último que ha leído, qué línea de la entrada era, qué ponía y en qué línea del programa."""
    tipo = error["type"] if error else ""
    if tipo == "EOFError" or (tipo == "StopIteration" or tipo == "RuntimeError" and "StopIteration" in error["msg"]) and re.search(r"\bstdin\b", codigo):      # it = iter(sys.stdin.read().split())
        return {"falta": error["line"] or 0}
    if falta and not _cuenta_con_que_acabe(codigo):
        return {"falta": falta}
    if tipo in ("ValueError", "IndexError") and ultima and ultima[2] == error["line"]:      # n = int(input()), y ahí no hay un número
        pone = ultima[1].decode(errors="replace") if isinstance(ultima[1], bytes) else ultima[1]
        return {"mal": ultima[0], "pone": " ".join(pone.split())[:60]}
    return None if error else _lo_que_sobra(sin_leer)
