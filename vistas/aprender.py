"""aprender.py — qué dibujo le toca a cada variable, aprendido de lo que ha corregido la gente.

No hay entrenamiento aparte ni archivo de pesos: cada solución de corpus/ lleva en su cabecera
qué dibujo tiene cada variable y qué señales había en el código. Aprender es contar esas parejas.

    1. Memoria. El mismo campo del mismo struct (la plantilla que usa medio club) se dibuja
       como lo corrigió la gente. Basta con una corrección.
    2. Modelo (naive Bayes): suma lo que cada señal dice a favor de cada dibujo. Generaliza a
       variables que nadie ha visto. Con pocos ejemplos se equivoca más que las reglas, así que
       solo se usa cuando las gana prediciendo programas que se le han escondido.

    python3 -m vistas.aprender        # enseña cuánto acierta cada uno
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .hechos import NOMBRE, Uso, nombres, pareja, rectas_de, sin_fallar
from .juntas import junta, visible
from .plegar import pliega
from .reglas import muestras, por_forma, regla, senales

MINIMO = 200          # variables etiquetadas que hacen falta para fiarse del modelo
SUAVE = 3             # cuántos ejemplos imaginarios, normales y corrientes, se suman a los de cada dibujo: con uno
                      # solo no se puede estar seguro de nada


@dataclass(frozen=True)
class Ejemplo:
    programa: str
    nombre: str                     # uf.e
    clase: str                      # UF, o "" si es una variable normal
    senales: Tuple[str, ...]
    vista: str                      # lo que eligió la persona


def con_reglas(nombre: str, senal: Iterable[str]) -> str:
    s = set(senal)
    return regla(nombre, s)[0] or por_forma(nombre, s)


def rasgos(e: Ejemplo) -> List[str]:
    corto = e.nombre.split(".")[-1].lower()
    return [*e.senales, "nombre:" + re.sub(r"\d+$", "", corto), "regla:" + con_reglas(e.nombre, e.senales)] + (["clase:" + e.clase] if e.clase else [])


class Modelo:
    """Naive Bayes sobre señales que están o no están."""

    def __init__(self, ejemplos: Sequence[Ejemplo] = ()) -> None:
        self.total: Counter = Counter()
        self.con: Dict[str, Counter] = defaultdict(Counter)
        for e in ejemplos:
            self.suma(e, 1)

    def suma(self, e: Ejemplo, signo: int) -> None:
        self.total[e.vista] += signo
        for r in set(rasgos(e)):
            self.con[e.vista][r] += signo

    def predice(self, e: Ejemplo) -> Tuple[str, float]:
        """(dibujo, confianza entre 0 y 1)."""
        n = sum(self.total.values())
        if n <= 0:
            return con_reglas(e.nombre, e.senales), 0.0
        suyos = set(rasgos(e))
        media = {r: (sum(c[r] for c in self.con.values()) + .5) / (n + 1) for r in suyos}      # lo frecuente que es cada señal
        puntos = {}
        for v, c in self.total.items():
            if c > 0:
                puntos[v] = math.log(c / n) + sum(math.log((self.con[v][r] + SUAVE * media[r]) / (c + SUAVE)) for r in suyos)
        mejor = max(puntos, key=lambda v: (puntos[v], v))
        z = sum(math.exp(p - puntos[mejor]) for p in puntos.values())
        return mejor, 1 / z


def firma(nombre: str, clase: str) -> Optional[Tuple[str, str]]:
    return (clase, nombre.split(".")[-1]) if clase else None


class Memoria:
    def __init__(self, ejemplos: Sequence[Ejemplo] = ()) -> None:
        self.votos: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
        for e in ejemplos:
            f = firma(e.nombre, e.clase)
            if f:
                self.votos[f][e.vista] += 1

    def predice(self, e: Ejemplo) -> Optional[str]:
        v = self.votos.get(firma(e.nombre, e.clase) or ("", ""))
        if not v:
            return None
        (a, na), *resto = v.most_common(2)
        return None if resto and resto[0][1] == na else a                # empate: que decidan las reglas


def evalua(ejemplos: Sequence[Ejemplo]) -> Dict[str, Any]:
    """Aciertos en programas escondidos: se quita uno, se aprende del resto y se pregunta por él."""
    por_programa: Dict[str, List[Ejemplo]] = defaultdict(list)
    for e in ejemplos:
        por_programa[e.programa].append(e)
    bien, modelo = Counter(), Modelo(ejemplos)
    fallos = []
    for prog, suyos in por_programa.items():
        for e in suyos:
            modelo.suma(e, -1)
        mem = Memoria([e for e in ejemplos if e.programa != prog])
        for e in suyos:
            r, m, p = con_reglas(e.nombre, e.senales), modelo.predice(e)[0], mem.predice(e)
            bien["reglas"] += r == e.vista
            bien["reglas+memoria"] += (p or r) == e.vista
            bien["modelo+memoria"] += (p or m) == e.vista
            if (p or r) != e.vista or (p or m) != e.vista:
                fallos.append((e, p or r, p or m))
        for e in suyos:
            modelo.suma(e, 1)
    n = len(ejemplos)
    return {"variables": n, "programas": len(por_programa), "aciertos": dict(bien), "fallos": fallos,
            "activo": n >= MINIMO and bien["modelo+memoria"] > bien["reglas+memoria"]}


class Consejero:
    """Lo que usa la app: junta reglas, memoria y (si se lo ha ganado) el modelo."""

    def __init__(self, ejemplos: Sequence[Ejemplo] = ()) -> None:
        self.ejemplos = list(ejemplos)
        self.memoria = Memoria(self.ejemplos)
        self.informe = evalua(self.ejemplos)
        self.modelo = Modelo(self.ejemplos) if self.informe["activo"] else None

    def propone(self, nombre: str, clase: str, senal: List[str], uso: Optional[Uso]) -> Dict[str, Any]:
        """{'vista', 'por', 'motivo'} o {} si basta con la forma del valor."""
        e = Ejemplo("", nombre, clase, tuple(senal), "")
        v = self.memoria.predice(e)
        if v:
            return {"vista": v, "por": "memoria", "motivo": f"en el corpus, {clase}.{nombre.split('.')[-1]} se dibuja así"}
        v, hecho = regla(nombre, set(senal))
        if self.modelo:
            m, seguro = self.modelo.predice(e)
            if seguro >= .6 and m != (v or por_forma(nombre, set(senal))):
                return {"vista": m, "por": "modelo", "motivo": f"por parecido con {len(self.ejemplos)} variables del corpus"}
        if v:
            prueba = uso.hechos.get(hecho, "") if uso else ""
            return {"vista": v, "por": "regla", "motivo": f"el código hace {nombre.split('.')[-1]}{prueba}" if prueba.startswith("[") else f"el código hace {prueba}" if prueba else ""}
        return {}


def une_usos(usos: Dict[str, Uso], variables: Dict[str, Dict[str, Any]], alias: Iterable[Tuple[str, str]]) -> Dict[str, Uso]:
    """Los usos van por nombre o por Clase.campo; aquí se llevan a los nombres con los que se ven en la traza.
    `alias`: (visible, otro) cuando una función recibe la misma estructura con otro nombre."""
    res: Dict[str, Uso] = {}
    for n, d in variables.items():
        corto, clase = n.split(".")[-1], d.get("clase", "")
        for k in ([n] if "[]." in n else [f"{clase}.{corto}", f".{corto}"] if "." in n else [n.removesuffix("[]")]):
            if k in usos:
                res.setdefault(n, Uso()).une(usos[k])
    for visible, otro in alias:
        if otro in res or otro in usos:
            res.setdefault(visible, Uso()).une(res.get(otro) or usos[otro])
    return res


def _suelta(info: Dict[str, Any], m: Dict[str, Any], uso: Optional[Uso]) -> bool:
    """Lo que se lee mejor como una variable más que como un dibujo."""
    tipo = info.get("tipo", "")
    if m["forma"] == "texto":                 # una cadena solo se despieza si el código mira sus letras
        return tipo != "str" or not (uso and (uso.indices or uso.recorre or uso.hechos.keys() & {"ordena", "revuelve"}))
    return m["forma"] != "mapa" and (tipo == "" or tipo == "tuple" and m["largo"] <= 4)           # pair, tupla corta


def _junta(rangos) -> List[List[int]]:
    """Rangos de líneas que se pisan → uno solo."""
    res: List[List[int]] = []
    for a, b in sorted(rangos):
        if res and a <= res[-1][1]:
            res[-1][1] = max(res[-1][1], b)
        else:
            res.append([a, b])
    return res


def _senala(u: Uso, quietas: Set[str], recorre: bool = False) -> Dict[str, Any]:
    """Qué nombres señalan casillas de una estructura, cuáles toca cada línea y qué bucles la recorren. `recorre`: en otro sitio sí se va de fila en fila."""
    q = u.senala(quietas)
    d: Dict[str, Any] = {"indices": {k: _junta(r) for k, r in sorted(q["indices"].items())}}
    if u.recorre or recorre:                             # en X[u][i], si la fila es una lista, la i es un puesto en ella: no va de fila en fila
        eligen = {n for es in u.casillas for n in nombres(es[0])} if "fila_crece" in u.hechos else set(u.indices)
        d["recorre"] = {k: _junta(u.indices.get(k, set()) | u.recorre.get(k, set())) for k in sorted((eligen & u.indices.keys() | u.recorre.keys()) - quietas)}
    if q["pares"]:
        d["pares"] = [[a, b, _junta(r)] for (a, b), r in q["pares"].items()]
    if q["accesos"]:
        d["accesos"] = [[list(e), sorted(r)] for e, r in q["accesos"].items() if r]
    if u.vueltas:
        d["vueltas"] = [{"nombres": list(n), "lineas": list(r), **({"fila": list(e)} if e else {}), **({"orden": list(o)} if o != ("0", 1) else {})}
                        for n, r, e, o in sorted(u.vueltas, key=lambda x: x[1])]
    return d


def _otros_vertices(grafo: Dict[str, Any], variables: Dict[str, Dict[str, Any]]) -> None:
    """lca(a, b) no toca el grafo, pero mira up[a][j] y prof[b]. Son listas que van por vértices, porque en el DFS se usan con la misma u que el
    grafo: así que a y b también lo son, y se marcan en él."""
    van = {n: list(map(tuple, rs)) for n, rs in grafo["recorre"].items()}
    def pisa(n: str, a: int, b: int) -> bool:
        return any(a <= y and x <= b for x, y in van.get(n, ()))
    for d in variables.values():
        if d is grafo or d.get("tipo") not in ("list", "set", "dict") or d.get("vista") in ("grafo", "aristas"):
            continue
        suyas = {n: rs for n, rs in d.get("indices", {}).items() if re.fullmatch(r"\w+", n) and n in {es[0] for es, _ in d.get("accesos", ())}}
        if any(pisa(n, *r) for n, rs in suyas.items() for r in rs):
            for n, rs in suyas.items():
                grafo["recorre"][n] = _junta([*map(tuple, grafo["recorre"].get(n, ())), *(tuple(r) for r in rs if not pisa(n, *r))])


def _aparta_lo_que_sobra(traza: Dict[str, Any], ms: Dict[str, Dict[str, Any]]) -> None:
    """Un array que se declara, lleno de ceros, y luego no se usa: solo quita sitio a los demás."""
    escrito = Counter(re.findall(r"[^\W\d]\w*", re.sub(r"//.*|#(?!define).*|\"[^\"\n]*\"", "", "\n".join(traza["codigo"]))))
    valor = {n: v for p in reversed(traza["pasos"]) for n, v in p.get("cambia", {}).items()}
    sobran = [n for n, m in ms.items() if "." not in n and m["cambios"] == 1 and escrito[n.removesuffix("[]")] == 1 and isinstance(valor[n], list) and all(x == valor[n][0] for x in valor[n])]
    for n in sobran if len(sobran) < len(ms) else ():
        traza["variables"][n].update(vista="oculta", por="sin usar")


_CON_NODOS = {"grafo", "matriz", "bipartito", "funcional", "aristas", "bosque", "arbol", "segmentos", "monticulo", "trie"}


def _llamadas_donde_se_ven(variables: Dict[str, Dict[str, Any]]) -> None:
    """Qué llamadas están a medias se ve en el grafo, el árbol o la tabla que recorre la función. Si además se viera en cada lista que mira, estorbaría."""
    def bien(d: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [x for x in d["llaman"] if (d.get("vista") in _CON_NODOS if len(x["en"]) < 2 else d.get("vista", "rejilla") == "rejilla" or "malla" in d)]      # sin vista, la da la forma

    con = [d for d in variables.values() if "llaman" in d]
    ya = {tuple(x["lineas"]) for d in con for x in bien(d)}
    for d in con:
        lista = d.get("vista", "lista") in ("lista", "barras", "texto", "mapa") and "trozos" not in d and not {"2d", "2d_desigual"} & set(d.get("senales", ()))
        suyas = bien(d) or [x for x in d["llaman"] if lista and len(x["en"]) < 2 and tuple(x["lineas"]) not in ya]
        d.pop("llaman")
        if suyas:
            d["llaman"] = suyas
        for x in d.get("segun", {}).values():
            if "llaman" in x:
                x["llaman"] = [y for y in x["llaman"] if y in suyas]


def _como_se_ve(datos: Dict[str, Any], cerca: str, variables: Dict[str, Any]) -> Dict[str, Any]:
    """Los nombres de otras estructuras, como están en la traza: en el código de una clase la lista es Dinic.level, y lo que se ve es d.level, el de este d."""
    ve = lambda q: visible(q, cerca, variables) or q      # noqa: E731
    de_fuera = lambda q: [] if visible(q, cerca, variables) else [n for n, d in variables.items() if q in d.get("alias", ())]      # noqa: E731

    def apunta(x: Dict[str, Any]) -> Dict[str, Any]:
        """La d de bfs(s, d) es dist, si siempre es ella. Y en avanza(q, suyo, otro), suyo y otro son las dos, cada vez una: lo visitado es lo de las dos."""
        son, quiza = de_fuera(x["lista"]), x.get("quiza", ())
        dos = len(son) > 1 and any(set(son) & set(de_fuera(q)) for q in quiza)
        tambien = son[1:] if dos else [ve(q) for q in x.get("tambien", ())]
        return {**{k: v for k, v in x.items() if k not in ("quiza", "tambien")}, "lista": son[0] if dos or len(son) == 1 else ve(x["lista"]), **({"tambien": tambien} if tambien else {})}

    res = {k: ve(v) if k in ("grupo", "aristas_en", "pareja") else v for k, v in datos.items()}
    if "visto" in res:
        res["visto"] = apunta(res["visto"])
    if "vistos" in res:
        res["vistos"] = [apunta(x) for x in res["vistos"]]
    if "llaman" in res:
        res["llaman"] = [{**x, "fuera": {**x["fuera"], "lista": ve(x["fuera"]["lista"])}} if "fuera" in x else x for x in res["llaman"]]
    if "esperan" in res:
        res["esperan"] = {n: v for q, v in res["esperan"].items() for n in de_fuera(q) or [ve(q)]}
    return res


_DE_LA_LLAMADA = ("visto", "vistos", "esperan", "grupo", "llaman", "trozos")


def _por_separado(traza: Dict[str, Any], ms: Dict[str, Dict[str, Any]], usos: Dict[str, Uso], propios: Dict[str, Uso], alias: List[Tuple[str, str]], quietas: Set[str]) -> None:
    """por(r, base) y luego por(base, base): lo que la función llama `a` unas veces es una y otras otra. Y si hay dos objetos de la misma clase, lo que en
    un método es this.t unas veces es de uno y otras del otro. Se cuenta por separado, y cada llamada dice cuál es (`son`)."""
    variables = traza["variables"]

    def de(n: str, u: Optional[Uso], vale: Callable[[str, Any], bool] = lambda k, x: True) -> Dict[str, Any]:
        if u is None:
            return {}
        return {**_senala(u, quietas, n in propios and bool(propios[n].recorre)), **_como_se_ve({k: u.datos[k] for k in _DE_LA_LLAMADA if k in u.datos and vale(k, u.datos[k])}, n, variables)}

    veces = Counter(otro for n, otro in {(n, otro) for n, otro in alias if n in ms})
    # Un nombre que también es de otra: en f(b, a), la a de f es la b de fuera; y desde `a = sorted(a)`, ya no es la que recibió
    suelto = {n.removesuffix("[]") for n in ms} | {k for p in traza["pasos"] for k, v in p.get("son", {}).items() if v is None}
    solos = une_usos(usos, variables, ())                                 # lo que se hace con cada nombre, sin lo de los otros nombres que tenga
    for n in {n for n, otro in alias if n in ms and (veces[otro] > 1 or otro in suelto or len(variables[n].get("alias", ())) > 1)}:
        variables[n]["segun"] = {"": de(n, solos.get(n)), **{otro: de(n, solos.get(otro) or usos[otro]) for m, otro in alias if m == n and (otro in solos or otro in usos)}}
    for n in [n for n in ms if n.removesuffix("[]") in veces and "segun" not in variables[n]]:       # con fft(a) y fft(b), la a de fft es la de main solo en la primera
        variables[n]["segun"] = {"": de(n, propios.get(n))}
    # Los campos: en cada función, de qué objetos son
    campo = lambda n: (variables[n].get("clase"), n.split(".")[-1])      # noqa: E731
    cuantas = Counter(campo(n) for n in ms if "." in n)
    dicen = {k for p in traza["pasos"] for k in p.get("son", ())}
    for n in [n for n in ms if "." in n and cuantas[campo(n)] > 1 and n in propios and propios[n].por]:
        u, partes = propios[n], defaultdict(list)
        for k, x in u.por.items():
            suya = k in dicen or any(k.startswith(q + ".") for q in dicen)
            if suya or k == n.removesuffix("[]") or k not in variables and k + "[]" not in variables:
                partes[k if suya else ""].append(x)       # si no se sabe de cuál es, puede ser de todos
        res = {}
        for k, xs in {"": [], **partes}.items():
            v = Uso(hechos=u.hechos)
            for x in xs + (partes[""] if k else []):
                v.une(x)
            v.recorre = {q: r for q, rs in u.recorre.items() for r in [{b for b in rs if any(f[0] <= b[1] and b[0] <= f[1] for f in v.donde)}] if r}
            v.hechos, v.datos = u.hechos, u.datos
            res[k] = de(n, v, lambda c, x, k=k: bool(k) or c in ("visto", "grupo") and "." in (x if isinstance(x, str) else x["lista"]))      # lo que apunta en otro campo suyo vale siempre
        variables[n]["segun"] = {**variables[n].get("segun", {}), **res}


def _filas_de_mapas(traza: Dict[str, Any], usos: Dict[str, Uso]) -> None:
    """map<int, int> g[N], o {a: {b: peso}} en Python: cada fila es un mapa, y llega como si fuera un vector de parejas, [[vecino, peso], …].
    En un trie no: ahí lo que hay en {letra: nodo} es a dónde se baja."""
    filas = lambda v: v if isinstance(v, list) else list(v.values())      # noqa: E731
    for n, d in traza["variables"].items():
        vs = [v for p in traza["pasos"] for v in [p.get("cambia", {}).get(n)] if isinstance(v, (list, dict)) and v and "@" not in v]
        if d.get("tipo") not in ("weighted_adj", "list", "map") or not vs or not all(isinstance(f, dict) and "@" not in f for v in vs for f in filas(v)):
            continue
        hechos = {h for k, u in usos.items() if k.split(".")[-1] == n.split(".")[-1].removesuffix("[]") for h in u.hechos}
        if {"salta2", "crea_nodo"} <= hechos or d["tipo"] != "weighted_adj" and "vecinos" not in hechos:
            continue
        d["tipo"], d["mapas"] = "weighted_adj", True
        for v in vs:
            for k, f in enumerate(v) if isinstance(v, list) else v.items():
                v[k] = [[int(a) if re.fullmatch(r"-?\d{1,15}", a) else a, b] for a, b in f.items()]


_PAREJA = re.compile(r"[(\[](-?\d{1,9}), ?(-?\d{1,9})[)\]]")


def _malla(traza: Dict[str, Any], n: str, u: Uso, quietas: Set[str]) -> Optional[Dict[str, Any]]:
    """Una tabla que no llega como tabla: X[i*m + j] en una lista, o X[(i, j)] en un mapa. Cómo se monta, y qué fila y qué columna es cada índice."""
    vs = [v for p in traza["pasos"] for v in [p.get("cambia", {}).get(n)] if v]
    if vs and "partes" in u.datos and all(isinstance(v, str) or isinstance(v, list) and not any(isinstance(x, (list, dict)) for x in v) for v in vs):
        ancho, partes, largo = u.datos["columnas"], u.datos["partes"], max(map(len, vs))
        w = int(ancho) if ancho.isdigit() else next((v for p in reversed(traza["pasos"]) for k, v in p.get("cambia", {}).items() if k == ancho or k.endswith("." + ancho)), traza.get("constantes", {}).get(ancho))
        if not isinstance(w, int) or not 1 < w <= 60 or largo <= w:
            return None
        base = int(largo % w == 1)                                        # (i-1)*m + j, con la j desde 1: la casilla 0 sobra
        res = {"columnas": ancho, "base": base}
        desde = [int(all(re.fullmatch(r".*[A-Za-z_]\w*-\d", x[0]) for x in partes.values())), base or int(all(x[1].endswith("-1") for x in partes.values()))]
    elif vs and all(isinstance(v, dict) and all(not isinstance(x, (list, dict)) or len(x) < 3 and isinstance(x, list) for x in v.values()) for v in vs):
        claves = [_PAREJA.fullmatch(k) for v in vs for k in v]
        if not all(claves):
            return None
        (a, b), (c, d) = ((min(x), max(x)) for x in ([int(m[k]) for m in claves] for k in (1, 2)))
        cuantas = len({m[0] for m in claves})
        if not (0 < b - a < 40 and 0 < d - c < 30 and cuantas > 2 and cuantas >= (.1 if "malla" in u.hechos else .45) * (b - a + 1) * (d - c + 1)):
            return None                                                   # si el código no dice que son casillas, que al menos la llenen
        partes = {es[0]: q for es in u.casillas for q in [pareja(es[0])] if q}
        res, desde = {"filas": [a, b], "columnas": [c, d]}, [0, 0]
    else:
        return None
    nombre = lambda x, k: f"{x}+1" if k and NOMBRE.fullmatch(x) else re.sub(r"-(\d+)$", lambda m: f"-{int(m[1]) - 1}" if int(m[1]) > 1 else "", x) if k else x      # noqa: E731
    res["partes"] = []
    for i, q in partes.items():
        f, c = nombre(q[0], desde[0]), nombre(q[1], desde[1] and not res.get("base"))
        senala = NOMBRE.fullmatch(f) and NOMBRE.fullmatch(c) and not {f, c} <= quietas      # mientras dure el bucle, ahí están la i y la j
        res["partes"].append([i, f, c, _junta({b for es, sitios in u.casillas.items() if es[0] == i for _, b in sitios}) if senala else []])
    if "filas" not in res and any(desde):
        res["desde"] = desde
    u.hechos.setdefault("malla", f"[{next(iter(partes), '(i, j)')}]")
    return res


def _de_un_campo(traza: Dict[str, Any], usos: Dict[str, Uso]) -> None:
    """struct Ciudad { vector<int> ady; bool vista; } red[N]: además de la tabla, el grafo que hay en ese campo, «red[].ady»."""
    for k, u in usos.items():
        base, _, campo = k.partition("[].")
        if not campo or "vecinos" not in u.hechos or not u.recorre or base not in traza["variables"]:
            continue
        pone, antes = [], None
        for p in traza["pasos"]:
            v = p.get("cambia", {}).get(base)
            if not isinstance(v, list) or not v:
                continue
            filas = [x.get(campo) if isinstance(x, dict) else None for x in v]
            if not all(isinstance(f, list) for f in filas):
                pone = []
                break
            if filas != antes:
                pone.append((p, filas))
                antes = filas
        for p, filas in pone:
            p["cambia"] = {k: filas, **p["cambia"]}
        if pone:
            traza["variables"][k] = {"tipo": "weighted_adj" if any(isinstance(x, (list, dict)) for _, filas in pone for f in filas for x in f) else "list", "deriva": [base]}
            for p in traza["pasos"]:
                if base in p.get("quita", ()):
                    p["quita"] = [*p["quita"], k]


def completa(traza: Dict[str, Any], usos: Dict[str, Uso], consejero: Optional[Consejero] = None) -> None:
    """Añade a traza['variables'] qué dibujo le toca a cada una, por qué, y qué nombres la señalan."""
    variables = traza["variables"]
    sin_fallar(pliega, traza)
    sin_fallar(_de_un_campo, traza, usos)
    _filas_de_mapas(traza, usos)
    ms = muestras(traza["pasos"])
    for n in ms:
        variables.setdefault(n, {})
    if "" in usos:
        traza.update(usos[""].datos)
    letras = {k.split(".")[-1]: u.datos["letra"] for k, u in usos.items() if "." in k and "letra" in u.datos}
    if letras:                                            # u->hijo[c - 'a']: en ese campo de un nodo, la posición k es una letra
        traza["letras"] = letras
    alias = [(n, otro) for v, otro in traza.pop("alias", []) for n in (v, v + "[]") if n in variables][:500]
    propios = une_usos(usos, variables, alias)
    for visible, otro in alias:
        if visible in variables and otro not in variables[visible].setdefault("alias", []):
            variables[visible]["alias"].append(otro)
    for n in [n for n, m in ms.items() if _suelta(variables[n], m, propios.get(n))]:
        variables[n]["suelta"] = True
        del ms[n]
    # Una variable que nunca cambia (la n) no señala nada: solo ensucia el dibujo.
    valores: Dict[str, set] = defaultdict(set)
    for i, p in enumerate(traza["pasos"]):
        for n, v in p.get("cambia", {}).items():
            if isinstance(v, (int, float)) and len(valores[n]) < 3 and (i or v):       # una global de C++ nace a 0
                valores[n].add(v)
    quietas = {n for n, v in valores.items() if len(v) < 2}
    c = consejero or Consejero()
    for n, u in propios.items():
        if n not in ms and variables[n].get("tipo") == "list" and not variables[n].get("suelta"):      # una lista de punteros sale con sus nodos, pero también se recorre
            variables[n]["indices"] = {k: _junta(r) for k, r in sorted(u.senala(quietas)["indices"].items())}
    codigo = "\n".join(traza["codigo"])
    for n, m in ms.items():
        d, u = variables[n], propios.get(n)
        if m["campos"] and (r := rectas_de(codigo, m["campos"])):         # struct Recta {k, b} con su k * x + b
            u = propios[n] = Uso({"rectas": f"{r['campos'][0]} * {r['x']} + {r['campos'][1]}"}, datos={"rectas": r}) if u is None else u
            u.hechos.setdefault("rectas", f"{r['campos'][0]} * {r['x']} + {r['campos'][1]}")
            u.datos.setdefault("rectas", r)
        malla = sin_fallar(_malla, traza, n, u, quietas) if u else None
        if malla:
            d["malla"] = malla
        elif u:
            u.hechos.pop("malla", None)
        s = senales(d, u, m)
        d.update(c.propone(n, d.get("clase", ""), s, u))
        gemela = n.startswith(("self.", "this.")) and any(k != n and k.split(".")[-1] == n[5:] and variables[k].get("clase") == d.get("clase") for k in ms)
        if not gemela:                        # self.parent, mientras se construye, es el mismo dsu.parent de después
            d["senales"] = s
        if u:
            d.update(_senala(u, quietas))
            if "lowbit0" in u.hechos or "hijos0" in u.hechos:
                d["base"] = 0
            d.update(_como_se_ve({k: v for k, v in u.datos.items() if k not in ("columnas", "partes")}, n, variables))
    sin_fallar(_por_separado, traza, ms, usos, propios, alias, quietas)
    _aparta_lo_que_sobra(traza, ms)
    for n in list(variables):
        if "junta" in variables[n]:
            sin_fallar(junta, traza, n, variables[n].pop("junta"))
    sin_fallar(_llamadas_donde_se_ven, variables)
    for d in [d for d in variables.values() if d.get("vista") == "grafo" and "recorre" in d]:
        sin_fallar(_otros_vertices, d, variables)


def informe(ejemplos: Sequence[Ejemplo]) -> str:
    r = evalua(ejemplos)
    n = r["variables"]
    if not n:
        return "El corpus está vacío: de momento deciden las reglas."
    lineas = [f"{n} variables de {r['programas']} programas. Aciertos en programas escondidos:"]
    lineas += [f"  {k:16} {r['aciertos'].get(k, 0):4} de {n}  ({100 * r['aciertos'].get(k, 0) / n:.0f} %)" for k in ("reglas", "reglas+memoria", "modelo+memoria")]
    if r["activo"]:
        lineas.append("El modelo gana: está activo.")
    elif n < MINIMO:
        lineas.append(f"Deciden las reglas y la memoria. El modelo espera a tener {MINIMO} variables.")
    else:
        lineas.append("Deciden las reglas y la memoria: el modelo aún no las gana.")
    for e, reg, mod in r["fallos"][:12]:
        lineas.append(f"  {e.programa}: {e.nombre} es {e.vista}; reglas dicen {reg}, modelo dice {mod}")
    return "\n".join(lineas)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from contribuir import ejemplos
    print(informe(ejemplos()))
