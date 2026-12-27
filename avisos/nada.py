"""avisos/nada.py — el programa acaba bien y no ha escrito nada: por qué.

    No ha escrito nada: escribe la línea 20, pero la condición de la línea 19 no se ha cumplido nunca

La línea que escribe está ahí, y no ha llegado a correr. Se mira lo que la rodea, de fuera adentro: si está en una función a la que no llama nadie,
en un if que no se cumple o en un bucle que no da ninguna vuelta. Y si no es por eso, si el programa ha acabado antes.
"""
from __future__ import annotations

import ast
import re
from typing import Any, Dict, List, Optional, Tuple

from .bucles import _cierra
from .cual import nombra
from .estado import Estado
from .salida import _Codigo, _Origen

_ESCRIBE = re.compile(r"\b(?:cout|printf|puts|putchar|print|write)\b")
_ACABA = re.compile(r"\b(?:return|exit|quit|_Exit)\b")
Porque = Tuple[str, int]                                                  # lo que se dice, y a qué línea lleva


class _Nada:
    def __init__(self, t: Dict[str, Any]) -> None:
        self.t, self.pasos, self.c = t, t["pasos"], _Codigo(t)
        self.py, self.lineas = self.c.py, self.c.limpio.split("\n")
        self.si: Dict[int, List[bool]] = {}
        for p in self.pasos:
            for l, v in p.get("si", ()):
                self.si.setdefault(l, []).append(v)
        self.han = {p.get("tras") or 0 for p in self.pasos} | set(self.si) | {l for p in self.pasos for l, _ in p.get("vueltas", ())}
        self.funciones, self.o = self._funciones(), _Origen(t, "", "")

    def _funciones(self) -> List[Tuple[str, int, int]]:
        """(cómo se llama, dónde empieza y dónde acaba), menos main."""
        if self.py:
            return [(n.name, n.lineno, n.end_lineno or 0) for n in ast.walk(ast.parse("\n".join(self.t["codigo"]))) if isinstance(n, ast.FunctionDef)]
        s, res = self.c.limpio, []
        for m in re.finditer(r"\b(\w+)\s*(?:=\s*\[[^\]]*\]\s*)?\([^;{}()]*(?:\([^;{}()]*\)[^;{}()]*)*\)\s*(?:const\s*|mutable\s*|->\s*[\w<>:&* ]+?\s*)*(\{)", s):
            if m[1] not in ("if", "for", "while", "switch", "catch", "main"):
                res.append((m[1], s.count("\n", 0, m.start()) + 1, s.count("\n", 0, _cierra(s, m.start(2))) + 1))
        return res

    def dentro(self, linea: int) -> Optional[Tuple[str, int, int]]:
        """La función en la que está esa línea, la de más adentro."""
        return max((f for f in self.funciones if f[1] <= linea <= f[2]), key=lambda f: f[1], default=None)

    def llaman(self, f: Tuple[str, int, int]) -> List[int]:
        """Dónde se la llama, sin contar su definición ni si se llama a sí misma."""
        return [i for i, l in enumerate(self.lineas, 1) if not f[1] <= i <= f[2] and re.search(rf"(?<![\w]){f[0]}\s*\(", l)
                and (self.py or not re.match(rf"\s*(?:[\w:<>&*,]+\s+)+[&*]?{f[0]}\s*\([^;]*\)\s*;", l) or re.match(r"\s*return\b", l))]      # void f(int); es solo el anuncio

    def no_corre(self, linea: int) -> bool:
        """¿No ha corrido, o puede que no? De un bucle o un if de una sola línea se sabe que se ha pasado por ahí, y no que haya entrado."""
        return linea not in self.han or linea in self.si or any(a == linea == b for a, b, _ in self.c.bucles)

    def vacia(self, linea: int, hondo: int) -> str:
        """De lo que hay en esa línea, lo que no tiene nada o vale 0, y si se sabe, por qué no se ha llenado."""
        e = Estado(self.t, len(self.pasos))
        for x in dict.fromkeys(re.findall(r"(?<![\w.])[A-Za-z_]\w*(?!\w*\s*\()", self.lineas[linea - 1])):
            k = e.nombre(x)
            v = e.v.get(k) if k is not None else None
            if isinstance(v, (list, dict, str)) and not v:
                mete = [l for l in self.c.cambian(x) if l != linea and self.no_corre(l) and self.c.guarda(x, l)]
                r = self.por_que(mete[-1], hondo + 1) if len(mete) == 1 and hondo < 3 else None
                return f"{nombra(x)} no tiene nada" + (f". La que mete algo es la línea {mete[0]}, y {_su(r[0], mete[0])}" if r else "")
            resta = type(v) is int and re.search(rf"\(\s*{x}\s*--", self.lineas[linea - 1])      # while (t--): se ha quedado en -1
            if type(v) is int and v + bool(resta) <= 0 and (resta or re.search(rf"(?:<=?|,|\()\s*{x}\b\s*(?:;|\)|,)", self.lineas[linea - 1])):
                return f"{nombra(x)} vale {v + bool(resta)}"
        return ""

    def por_que(self, linea: int, hondo: int = 0) -> Optional[Porque]:
        """Por qué no ha llegado a correr esa línea."""
        f = self.dentro(linea)
        if f and not any(p.get("llamada", {}).get("texto", "").startswith(f[0] + "(") for p in self.pasos):
            desde = self.llaman(f)
            if not desde:
                return f"a {f[0]}() no la llama nadie", f[1]
            r = self.por_que(desde[-1], hondo + 1) if hondo < 4 and len(desde) == 1 and self.no_corre(desde[0]) else None
            return (f"a {f[0]}() la llama la línea {desde[0]}, y {_su(r[0], desde[0])}", r[1]) if r else None
        acaban = {p["linea"] for p in self.pasos if f and p.get("llamada", {}).get("tipo") == "sale" and p["llamada"]["texto"].startswith(f[0] + "(")} or {self.pasos[-1]["linea"]}
        antes = max(acaban) if all(0 < l < linea and _ACABA.search(self.lineas[l - 1]) and self.dentro(l) == f for l in acaban) else 0
        cosas = sorted([(i, 1, a, b) for i, a, b in self.c.ifs if a <= linea <= b] + [(a, 0, a, b) for a, b, _ in self.c.bucles if a <= linea <= b])
        for i, es_if, a, b in cosas:
            if f and i < f[1] or antes and antes <= i:
                continue
            if es_if:
                veces, si_no = self.si.get(i, []), (i, a, b) != next(q for q in self.c.ifs if q[0] == i)
                if veces and all(veces) and si_no:
                    return f"va en el else, y la condición de la línea {i} se ha cumplido " + ("siempre" if len(veces) > 1 else ""), i
                if veces and not any(veces) and not si_no:
                    con = self.o.con_que(self.c.condicion(i), i, False, len(self.pasos) - 1) if len(veces) == 1 else ""
                    return f"la condición de la línea {i} no se " + ("cumple" + con if len(veces) == 1 else "ha cumplido nunca"), i
            elif i in self.si and re.search(r"\bwhile\b", self.lineas[i - 1]):
                if not any(self.si[i]):
                    con = self.o.con_que(self.c.condicion(i, "while"), i, False, len(self.pasos) - 1) if len(self.si[i]) == 1 else ""
                    return f"la condición del while de la línea {i} no se cumple ni la primera vez{con}", i
            elif not any(a < l <= b for l in self.han) and not any(l == i for p in self.pasos for l, _ in p.get("vueltas", ())):
                vacia = self.vacia(i, hondo)
                return f"el bucle de la línea {i} no da ninguna vuelta" + (f", porque {vacia}" if vacia else ""), i
        return (f"{f[0] + '()' if f else 'el programa'} acaba antes, en la línea {antes}", antes) if antes else None


def _su(dice: str, linea: int) -> str:
    """De la línea de la que se está hablando, «la condición de la línea 7» es su condición."""
    return re.sub(rf"\b(?:la condición|el (bucle)) de la línea {linea}\b", lambda m: "su bucle" if m[1] else "su condición", dice)


def por_que_no_escribe(t: Dict[str, Any], espera: str, a_medias: bool = True) -> Optional[Dict[str, Any]]:
    """{"mensaje", "linea", "paso"}, como los de avisos/salida.py. None si ha escrito algo o si no se sabe por qué. Si aún no hay nada que escriba,
    puede que se esté escribiendo el programa (`a_medias`), y no se dice."""
    if t["error"] or t.get("truncada") or t["salida"].strip() or not espera.strip() or t.get("juez"):
        return None
    n = _Nada(t)
    escriben = [i for i, l in enumerate(n.lineas, 1) if _ESCRIBE.search(l)]
    if not escriben and not a_medias:
        return {"mensaje": f"El programa no escribe nada: no hay ningún {'print' if n.py else 'cout'}"}
    for linea in escriben[::-1]:
        if n.no_corre(linea):
            dice, lleva = n.por_que(linea) or ("", 0)
        else:                                                             # ha escrito, pero nada que se vea: print(*res)
            vacia = n.vacia(linea, 0)
            dice, lleva = f"en la línea {linea}, {vacia}" if vacia else "", linea
        if dice:
            paso = next((k for k, p in enumerate(t["pasos"]) if p.get("tras") == lleva or any(l == lleva for l, _ in p.get("si", ()))), len(t["pasos"]) - 1)
            if any(a["linea"] == lleva for a in t.get("avisos") or ()):      # de esa línea ya se dice algo: es por eso
                dice = ""
            return {"mensaje": "No ha escrito nada" + (": " if dice else "") + (f"escribe la línea {linea}, pero " if dice and lleva != linea else "") + dice.strip(), "linea": lleva, "paso": paso}
    return None
