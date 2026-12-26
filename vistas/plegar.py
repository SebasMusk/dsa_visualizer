"""plegar.py — objetos que no son nodos de nada.

Con `vector<Edge*> g[N]`, o con una lista de objetos que saben cuál es su arista de vuelta, `e.rev`, cada arista llega a la traza como un nodo
suelto, y en `g` solo hay punteros. Pero ahí no hay ninguna estructura enlazada: es la lista de adyacencia de siempre, escrita de otra forma.
Aquí se deja como si fuera `vector<Edge> g[N]`: donde había un puntero, lo que lleva dentro. Si no, el grafo no se ve.

Lo dice la traza entera, y no cómo se llaman las clases: un objeto es solo datos si no lleva a ningún otro. Hay dos excepciones, y las dos
son aristas: la que señala a su vuelta, que la señala a ella, y la que une a dos nodos que la guardan en una lista.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, Iterator, List, Optional, Set

Paso = Dict[str, Any]


def _ref(x: Any) -> Optional[str]:
    """El número del nodo al que apunta, o None si no es un puntero a un nodo. {'@': ['v', 2]} es un iterador."""
    return str(x["@"]) if isinstance(x, dict) and "@" in x and not isinstance(x["@"], list) else None


def _refs(x: Any) -> Iterator[str]:
    if _ref(x):
        yield str(x["@"])
    elif isinstance(x, list) or isinstance(x, dict) and "@" not in x:
        for y in x if isinstance(x, list) else x.values():
            yield from _refs(y)


class _Datos:
    """De qué clases son los objetos que son solo datos, y qué lleva dentro cada uno."""

    def __init__(self, pasos: List[Paso]) -> None:
        self.clase = {i: n["t"] for p in pasos for i, n in p.get("nodos", {}).items() if n}
        self.lleva: Dict[str, Any] = {}                                   # cada objeto, sus campos en este paso
        self.en_filas: Set[str] = set()                                   # los de alguna lista de listas, como g[u][k]
        for p in pasos:
            for v in p.get("cambia", {}).values():
                filas = v if isinstance(v, list) else list(v.values()) if isinstance(v, dict) and "@" not in v else []
                if filas and all(isinstance(f, list) for f in filas):
                    self.en_filas |= {str(x["@"]) for f in filas for x in f if _ref(x)}
        campos: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))      # de cada clase, qué se ha visto en cada campo
        self.gemelo: Dict[str, Set[str]] = defaultdict(set)               # a quién ha señalado cada uno, de su misma clase
        duenos: Dict[str, Set[str]] = defaultdict(set)                    # los nodos que lo guardan en una lista
        unen: Dict[str, Set[str]] = defaultdict(set)                      # y los de otras clases a los que ha señalado él
        for p in pasos:
            for i, n in p.get("nodos", {}).items():
                for k, x in n["c"].items() if n else ():
                    rs = list(_refs(x))
                    campos[n["t"]][k] |= {"nada" if x is None else "uno" if _ref(x) else "varios" if rs else "dato"}
                    for r in rs:
                        (self.gemelo if self.clase.get(r) == n["t"] else unen)[i].add(r)
                        if not _ref(x):
                            duenos[r].add(i)
        self.vuelta: Dict[str, str] = {}
        self.son = {t for t, cs in campos.items() if self._son_datos(t, cs, duenos, unen, pasos)}

    def _son_datos(self, t: str, campos: Dict[str, Set[str]], duenos: Dict[str, Set[str]], unen: Dict[str, Set[str]], pasos: List[Paso]) -> bool:
        if {"nada"} in campos.values() or not any("dato" in q for q in campos.values()) or any("varios" in q for q in campos.values()):
            return False                                                  # un puntero que nunca llega a señalar a nadie puede ser una lista de un solo nodo
        mios = [i for i, c in self.clase.items() if c == t]
        if any(unen[i] for i in mios) and not (all({self.clase[d] for d in duenos[i]} >= {self.clase.get(r, "?") for r in unen[i]} for i in mios if duenos[i])
                                               and any(len(unen[i]) > 1 or unen[i] - duenos[i] for i in mios if duenos[i])):
            return False                                                  # Jugador(equipo), en equipo.gente, no une nada: es de ese equipo
        con = [i for i in mios if self.gemelo[i]]
        if con:
            parejas = [i for i in con for j in self.gemelo[i] if len(self.gemelo[i]) == 1 and self.gemelo[j] == {i} and i != j]
            k = {k for p in pasos for i, n in p.get("nodos", {}).items() if n and n["t"] == t for k, x in n["c"].items() if _ref(x) and self.clase.get(str(x["@"])) == t}
            if len(k) != 1 or not parejas or len(con) - len(parejas) > 1 or not any(unen[i] for i in mios) and sum(i not in self.en_filas for i in con) > 2:
                return False                                              # si el programa se para a medias, a la última le puede faltar su vuelta
            self.vuelta[t] = k.pop()
        return True

    def es(self, i: Optional[str]) -> bool:
        return i is not None and self.clase.get(i) in self.son

    def dentro(self, i: str) -> Dict[str, Any]:
        """Lo que lleva. Cuál es su vuelta no, que eso ya lo dice el dibujo."""
        return {k: x for k, x in self.lleva.get(i, {}).items() if k != self.vuelta.get(self.clase[i])}

    def abre(self, x: Any) -> Any:
        i = _ref(x)
        if i is not None:
            return self.dentro(i) if self.es(i) else x
        if isinstance(x, list):
            return [self.abre(y) for y in x]
        return {k: self.abre(y) for k, y in x.items()} if isinstance(x, dict) and "@" not in x else x


def pliega(traza: Dict[str, Any]) -> None:
    """Cambia los punteros a objetos que son solo datos por lo que llevan dentro, en las variables y en los demás nodos."""
    pasos = [dict(p) for p in traza["pasos"]]                             # la traza no se toca hasta el final: si algo falla, se queda como estaba
    d = _Datos(pasos) if any(p.get("nodos") for p in pasos) else None
    if not d or not d.son:
        return
    lleva_alguno = lambda x: any(d.es(r) for r in _refs(x))               # noqa: E731
    como: Dict[str, Any] = {}                                             # las variables que llevan a alguno, como venían
    nodos: Dict[str, Any] = {}                                            # y los nodos de verdad que los guardan
    dichas: Dict[str, Any] = {}                                           # lo último que se ha dicho de cada una
    variables: Dict[str, Any] = {}                                        # y las nuevas

    def campos(n: str, v: Any) -> Dict[str, Any]:                         # Edge* e: lo mismo que Edge e, e.to y e.cap
        return {f"{n}.{k}": x for k, x in d.dentro(str(v["@"])).items()} if _ref(v) else {n: d.abre(v)}

    for p in pasos:
        cambia, quita, tocados = p.pop("cambia", {}), set(p.pop("quita", ())), set()
        ns = p.pop("nodos", {})
        for i, n in ns.items():
            if d.es(i) or i in d.clase and d.clase[i] in d.son:
                tocados.add(i)
                if n:
                    d.lleva[i] = n["c"]
        salen = {i: n for i, n in ns.items() if i not in tocados}
        for i, n in salen.items():
            nodos.pop(i, None)
            if n and lleva_alguno(n["c"]):
                nodos[i] = n
        for i, n in nodos.items():
            if i in salen or tocados & set(_refs(n["c"])):
                salen[i] = {**n, "c": d.abre(n["c"])}
        fuera = set()
        for n in (*quita, *cambia):                                       # la que se va, o deja de señalar a uno
            if _ref(como.pop(n, None)):
                fuera |= {k for k in dichas if k.startswith(n + ".")}
                quita -= {n} - set(cambia)
        nuevas = {n: v for n, v in cambia.items() if lleva_alguno(v)}
        como.update(nuevas)
        ahora: Dict[str, Any] = {}
        for n, v in {**cambia, **{n: v for n, v in como.items() if tocados & set(_refs(v))}}.items():
            for k, x in campos(n, v).items() if n in como else [(n, v)]:
                if n not in como or k not in dichas or dichas[k] != x:
                    ahora[k] = x
                if n in como:
                    dichas[k] = x
                    if k != n:
                        variables.setdefault(k, {"clase": d.clase[str(v["@"])]})
        quita = (quita | fuera) - ahora.keys() - {k for n in nuevas for k in campos(n, nuevas[n])}
        for k in quita:
            dichas.pop(k, None)
        no_cambian = {k for n in (*p.get("vuelven", ()), *(p.get("llamada") or {}).get("args", ())) if n in nuevas and _ref(nuevas[n]) for k in campos(n, nuevas[n])}
        if no_cambian:
            p["vuelven"] = [*(n for n in p.get("vuelven", ()) if n not in nuevas or not _ref(nuevas[n])), *sorted(no_cambian & ahora.keys())]
        p.update({k: v for k, v in (("cambia", ahora), ("quita", sorted(quita)), ("nodos", salen)) if v})
        vuelve = (p.get("llamada") or {}).get("valor")
        if d.es(_ref(vuelve)):
            p["llamada"] = {**p["llamada"], "valor": ",".join(str(x) for x in d.dentro(str(vuelve["@"])).values() if not isinstance(x, (list, dict)))}
    vistas = {n for p in pasos for n in p.get("cambia", {})}
    traza["pasos"][:] = pasos
    for n in [n for n in traza["variables"] if n not in vistas and any(k.startswith(n + ".") for k in variables)]:
        del traza["variables"][n]
    for n in variables:
        traza["variables"].setdefault(n, variables[n])
