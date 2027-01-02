"""avisos — despistes que no dan error, pero hacen otra cosa.

Un «if (x = 5)», un scanf("%d") para un long long, un «;» de más detrás del for o un [[0] * m] * n en Python: el programa se ejecuta y la
respuesta sale mal sin que nada lo diga. En C++ muchos los ve el propio analizador, y aquí se eligen los que de verdad suelen ser un fallo y se
cuentan en castellano (cpp.py); los demás, y los de Python (python.py), se miran leyendo el código. Mejor callar que avisar de más: en las
soluciones del corpus no sale ninguno (tests/test_avisos.py), y cada regla se ha probado con unos 2500 programas de otra gente, todos ellos buenos.

La traza los lleva en `avisos`: [{"linea": 5, "mensaje": "…"}].
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

CUANTOS = 5

# (línea, qué se dice, y si hay que mirar lo que ha pasado al ejecutarlo, una función que dice con la traza si es verdad)
Aviso = Tuple[int, Optional[str], Optional[Callable[[Dict[str, Any]], bool]]]


def elige(avisos: Iterable[Aviso], t: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Uno por línea, en orden, y pocos."""
    res: Dict[int, str] = {}
    for n, dice, si in avisos:
        if dice and n not in res and (si is None or si(t)):
            res[n] = dice
    return [{"linea": n, "mensaje": res[n]} for n in sorted(res)][:CUANTOS]


def al_pasar(t: Dict[str, Any], linea: int, x: str) -> Any:
    """Qué valor le da a `x` esa línea la primera vez que se pasa por ella. None si no lo cambia, o si no se llega a pasar."""
    ps = t["pasos"]
    for p, q in zip(ps, ps[1:]):
        if p.get("tras") == linea:
            return p.get("cambia", {}).get(x)
        if p["linea"] == linea:                                           # es la siguiente: si no cambia nada, no tiene paso
            return q.get("cambia", {}).get(x) if q.get("tras") == linea else None
    return None


def al_llegar(t: Dict[str, Any], linea: int, x: str) -> Any:
    """Lo que vale `x` la primera vez que se llega a esa línea. None si no se llega, o si no se ve."""
    vale = None
    for p in t["pasos"]:
        if p.get("tras") == linea:
            return vale
        vale = p.get("cambia", {}).get(x, vale)
        if p["linea"] == linea:
            return vale
    return None


def algo_escrito(v: Any) -> bool:
    """¿Hay algún texto que no esté vacío?"""
    return any(map(algo_escrito, v)) if isinstance(v, list) else isinstance(v, str) and v != ""
