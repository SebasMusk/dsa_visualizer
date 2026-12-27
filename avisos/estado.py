"""avisos/estado.py — lo que valía todo en un paso de la traza, y cómo se llama en ella lo que el programa conoce por otro nombre."""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def hechas(p: Dict[str, Any]) -> List[int]:
    """Las líneas que se han hecho para llegar a ese paso desde el anterior, que se sepa: los if que no cambian nada, la que lo ha cambiado y, si
    se vuelve de una función, la del return. Todas, con lo que valía todo antes de él."""
    return [*(n for n, _ in p.get("si", ())), *([p["tras"]] if p.get("tras") else []), *([p["linea"]] if p.get("llamada", {}).get("tipo") == "sale" else [])]


class Estado:
    def __init__(self, t: Dict[str, Any], hasta: Optional[int] = None) -> None:
        """Después de los `hasta` primeros pasos. Sin decirlo, al final."""
        self.t = t
        self.v: Dict[str, Any] = {}
        self.mide: Dict[str, int] = {}                                    # cuánto mide de verdad la que no ha viajado entera
        self.nodos: Dict[str, Any] = {}
        self.nivel = 0
        self._son: Dict[int, Dict[str, Optional[str]]] = {}
        self._deja: Dict[int, Dict[str, Any]] = {}                        # lo que tenía el que la ha llamado, que mientras tanto no se ve: al volver, sigue ahí
        for p in t["pasos"][:hasta]:
            self.pasa(p)

    def pasa(self, p: Dict[str, Any]) -> None:
        llama = p.get("llamada", {}).get("tipo")
        if not p.get("fin"):
            self.nivel = p.get("nivel", 0)
            if llama == "entra":
                self._son[self.nivel] = {}
            self._son.setdefault(self.nivel, {}).update(p.get("son", {}))
        if llama == "entra":
            self._deja[self.nivel] = {n: self.v[n] for n in p.get("quita", ()) if n in self.v}
        for n in p.get("quita", ()):
            self.v.pop(n, None)
        for n, v in p.get("cambia", {}).items():
            self.v[n] = v
            self.mide[n] = p.get("mide", {}).get(n, self.t["variables"].get(n, {}).get("n", 0))
        self.nodos.update(p.get("nodos", {}))
        if llama == "sale":
            for n, v in self._deja.pop(self.nivel, {}).items():
                self.v.setdefault(n, v)
            self.nivel -= 1

    @property
    def son(self) -> Dict[str, Optional[str]]:
        return self._son.get(self.nivel, {})

    def nombre(self, x: str) -> Optional[str]:
        """El de la traza: `v` puede ser la «a» que ha recibido la función, o el campo `this.v`."""
        de, _, campo = x.partition(".")
        suyo = self.son.get(de)
        candidatos: List[Optional[str]] = [f"{suyo}.{campo}" if suyo and campo else suyo, x, x + "[]"]
        candidatos += [f"{self.son.get(yo, yo)}.{x}" for yo in ("this", "self")]
        for k in candidatos:
            if k and (k in self.v or k + "[]" in self.v):
                return k if k in self.v else k + "[]"
        return None


def se_salta_otro_igual(t: Dict[str, Any], linea: int, v: str, i: str) -> bool:
    """Al quitar v[i] en esa línea, ¿era igual el siguiente? Si se pasa a la casilla i + 1, ese se queda sin mirar."""
    e = Estado(t, 0)
    for p in t["pasos"]:
        a, k = (e.v.get(e.nombre(x) or "") for x in (v, i)) if linea in hechas(p) else (None, None)
        e.pasa(p)
        if isinstance(a, (list, str)) and isinstance(k, int) and 0 <= k < len(a) - 1 and a[k] == a[k + 1] and len(e.v.get(e.nombre(v) or "", a)) < len(a):
            return True
    return False
