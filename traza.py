"""traza.py — ejecuta un programa y devuelve su traza, sea Python o C++.

    from traza import trazar
    t = trazar("cpp", codigo, entrada)

El formato de lo que devuelve está en docs/formato_traza.md. Es lo único que conoce el visor:
quien escriba un trazador para otro lenguaje solo tiene que producir lo mismo.
"""
from __future__ import annotations

import json
import keyword
import re
import time
from collections import deque
from typing import Any, Dict, List, Optional, Sequence, Set

import lectura
from avisos import elige
from avisos.bucles import por_que_no_acaba
from avisos.cual import de_los_nombres
from avisos.cual import de_python as cual_falla
from avisos.pasos import de_los_pasos
from avisos.python import de_python as mira_despistes
from charla import Charla
from errores_python import explica
from instrumentor import CodeInstrumentor, InOrder, big_int, is_big, tipo_de
from jueces import pega
from leetcode import FaltaEntrada, de_cpp, de_python, juez_python, sin_clase
from sintaxis_python import por_que
from tracker import Snapshot, StateTracker
from vistas import recorte, usos_python
from vistas.aprender import Consejero, completa
from vistas.hechos import mascaras, sin_fallar

LENGUAJES = {"cpp": ".cpp", "python": ".py"}
_DE_QUE_SE_SABE_MAS = ["", "tuple", "map", "list", "tuple_list", "structs", "weighted_adj", "ptr", "iter", "str", "set", "deque"]
_PROPIAS = {"line", "source", "out_len", "depth", "call", "final", "error", "error_msg"}
MUCHO, ENTRADA_GRANDE = 4_000_000, 20_000_000      # letras: a partir de cuántas no se sigue probando, y lo más que mide una entrada para ver cuánto tarda
MARCA = "\1"                                # la lleva detrás el nombre de las estructuras hasta que pasan por nombra()


class NoCompila(Exception):
    def __init__(self, linea: int, mensaje: str, original: str = ""):
        super().__init__(f"línea {linea}: {mensaje}")
        self.linea, self.mensaje, self.original = linea, mensaje, original


def seguro(v: Any) -> Any:
    """Un valor de Python → algo que JSON y JavaScript entienden igual."""
    if v is None or isinstance(v, (bool, str)):
        return v
    if isinstance(v, int):
        return v if -10**15 < v < 10**15 else big_int(v) if is_big(v) else str(v)          # JavaScript pierde cifras a partir de 2^53
    if isinstance(v, float):
        return "∞" if v == float("inf") else "-∞" if v == float("-inf") else "NaN" if v != v else float(f"{v:.6g}")
    if isinstance(v, dict):
        res = {big_int(k) if is_big(k) else str(k): seguro(x) for k, x in v.items()}
        return InOrder(res) if isinstance(v, InOrder) else res
    if isinstance(v, (list, tuple, deque)):
        return [seguro(x) for x in v]
    if isinstance(v, (set, frozenset)):
        x = [seguro(y) for y in v]
        try:
            return sorted(x)
        except TypeError:
            return x
    return str(v)


def _largo_js(texto: str):
    """Python cuenta caracteres y JavaScript unidades UTF-16: solo difieren si hay emojis y similares."""
    if all(ord(c) <= 0xFFFF for c in texto):
        return lambda n: min(n, len(texto))
    acumulado = [0]
    for c in texto:
        acumulado.append(acumulado[-1] + (2 if ord(c) > 0xFFFF else 1))
    return lambda n: acumulado[max(0, min(n, len(texto)))]


def lineas(codigo: Sequence[str]) -> List[str]:
    """Sin las líneas en blanco del final."""
    n = len(codigo)
    while n > 1 and not codigo[n - 1].strip():
        n -= 1
    return list(codigo[:n])


def se_llama(pasos: List[Dict[str, Any]], ahora: Dict[str, Any], info: Dict[str, Dict[str, Any]], alias: List[Any], viejo: str, nuevo: str, desde: int, hasta: int) -> None:
    """Mientras se construía, en los pasos de `desde` a `hasta`, el campo de un objeto era «this.x» o «self.x».
    En el paso `ahora` el objeto ya tiene nombre: se le pone también en esos pasos."""
    sigue = pasos[hasta + 1] if hasta + 1 < len(pasos) else ahora
    for m in ("", MARCA):                                 # suelto o, con la marca, como estructura: ver traza.nombra
        a, b, valor = viejo + m, nuevo + m, {}
        otro: Dict[str, Any] = {}                         # «self.x» era antes el de otro objeto, y sigue ahí
        if a not in pasos[desde].get("quita", ()):
            otro = next((p.get("cambia", {}) for p in reversed(pasos[:desde]) if a in p.get("cambia", ()) or a in p.get("quita", ())), {})
        for i, p in enumerate(pasos[desde:hasta + 1]):
            for c in ("quita", "vuelven"):
                if c in p and (i or c == "vuelven"):
                    p[c] = [b if k == a else k for k in p[c]]
            if "son" in p:
                p["son"] = {k: v if v is None else b if v == a else b[:len(v) - len(a)] if a.startswith(v + ".") and b.endswith(a[len(v):]) else v for k, v in p["son"].items()}      # this.t era de this: ahora es de bit
            if a in p.get("mide", ()):
                p["mide"][b] = p["mide"].pop(a)
            if "cambia" in p:
                p["cambia"] = {b if k == a else k: v for k, v in p["cambia"].items()}
                for v in p["cambia"].values():
                    if isinstance(v, dict) and isinstance(v.get("@"), list) and v["@"][0] == a:
                        v["@"][0] = b
                if b in p["cambia"]:
                    valor = {b: p["cambia"][b]}
            if b in p.get("quita", ()):
                valor = {}
        if a not in otro and a in sigue.get("quita", ()):     # no se va: es el mismo
            sigue["quita"].remove(a)
        elif a in otro and a not in sigue.get("quita", ()):   # vuelve el del otro objeto
            v = sigue.get("cambia", {}).pop(a, valor.get(b, otro[a]))
            if v != otro[a]:
                sigue.setdefault("cambia", {})[a] = v
        if b in valor and b in ahora.get("cambia", ()) and ahora["cambia"][b] == valor[b]:
            del ahora["cambia"][b]
        if a in info:
            info[b] = {**info[a], **info.get(b, {})}
            info[b].pop("mudada", None)
            info[a]["mudada"] = True
    if not sigue.get("quita", True):
        del sigue["quita"]
    alias += [type(q)((nuevo, q[1])) for q in alias if q[0] == viejo]


def nombra(traza: Dict[str, Any]) -> None:
    """Quita la marca del nombre de las estructuras. Si mientras se ve la lista «v» hay también un número «v»
    (el parámetro de una función, por ejemplo), la lista pasa a llamarse «v[]»."""
    hay, chocan, todas = set(), set(), set()
    for p in traza["pasos"]:
        nuevas = set(p.get("cambia", ())) - hay
        hay = (hay | nuevas).difference(p.get("quita", ()))
        todas |= nuevas
        chocan |= {k for k in nuevas if (k[:-1] if k[-1:] == MARCA else k + MARCA) in hay}
    for k in [k for k, d in traza["variables"].items() if d.pop("mudada", False) and k not in todas]:      # todos sus pasos son ahora de otra: ver se_llama
        del traza["variables"][k]
    pone = {k: k[:-1] + ("[]" if k in chocan or k[:-1] in chocan else "") for k in todas | set(traza["variables"]) if k[-1:] == MARCA}
    if not pone:
        return
    for p in traza["pasos"]:
        if "son" in p:
            p["son"] = {k: v and pone.get(v + MARCA, v) for k, v in p["son"].items()}
        if "mide" in p:
            p["mide"] = {pone.get(k, k): v for k, v in p["mide"].items()}
        if "cambia" in p:
            p["cambia"] = {pone.get(k, k): v for k, v in p["cambia"].items()}
            for v in p["cambia"].values():       # un iterador lleva dentro el nombre de la estructura
                if isinstance(v, dict) and isinstance(v.get("@"), list):
                    v["@"][0] = pone.get(v["@"][0], v["@"][0])
        for c in ("quita", "vuelven"):
            if c in p:
                p[c] = [pone.get(k, k) for k in p[c]]
        if "quita" in p and "cambia" in p:        # el texto «a» pasa a ser la lista «a»: no se va nadie
            p["quita"] = [k for k in p["quita"] if k not in p["cambia"]]
            if not p["quita"]:
                del p["quita"]
    variables = {}
    for k, d in traza["variables"].items():
        variables.setdefault(pone.get(k, k), {}).update(d if k in pone or not variables.get(k) else {})
    traza["variables"] = variables


def desde_snapshots(snaps: Sequence[Snapshot], codigo: Sequence[str] = (), salida: str = "", entrada: str = "",
                    alias: Sequence = (), consejero: Optional[Consejero] = None, cambian: Sequence = (), lejos: Optional[Dict[str, Dict[int, Any]]] = None) -> Dict[str, Any]:
    """Los Snapshot de StateTracker (los de instrumentor.py o unos hechos a mano) → la traza común. `lejos`: de una lista enorme, las casillas
    que se han ido pidiendo aparte y qué había en ellas (ver vistas/recorte.py)."""
    js, variables, pasos, antes = _largo_js(salida), {}, [], {}
    for s in snaps:
        m = s.metadata
        ahora = {k: seguro(v) for k, v in s.variables.items()}
        texto = {k: json.dumps(v, ensure_ascii=False) for k, v in ahora.items()}
        for k, v in m.get("__far__", {}).items():
            if k in ahora:
                ahora[k] = recorte.Lista(ahora[k])
                ahora[k].lejos = {i: seguro(x) for i, x in v.items()}
                texto[k] += json.dumps(ahora[k].lejos)
        p: Dict[str, Any] = {"linea": m.get("line") or 0, "salida": js(int(m.get("out_len") or 0))}
        if m.get("depth"):
            p["nivel"] = m["depth"]
        cambia = {k: v for k, v in ahora.items() if antes.get(k) != texto[k] or k in m.get("__fresh__", ())}
        if cambia:
            p["cambia"] = cambia
            if m.get("__sizes__"):
                p["mide"] = {k: n for k, n in m["__sizes__"].items() if k in cambia}
        quita = [k for k in antes if k not in ahora]
        if quita:
            p["quita"] = quita
        if m.get("__nodes__"):
            p["nodos"] = {k: v if v is None else {"t": v["t"], "c": seguro(v["c"])} for k, v in m["__nodes__"].items()}
        if m.get("__back__"):
            p["vuelven"] = [k for k in m["__back__"] if k in cambia]
        if m.get("__same__"):
            p["son"] = dict(m["__same__"])
        if m.get("__turns__"):
            p["vueltas"] = [list(x) for x in m["__turns__"]]
        if m.get("__skipped__"):
            p["salta"] = list(m["__skipped__"])
        if m.get("__ran__") and (cambia or m.get("__turns__") or m.get("__nodes__") or pasos and p["salida"] != pasos[-1]["salida"]):
            p["tras"] = m["__ran__"]
        if m.get("__tests__"):
            p["si"] = [list(x) for x in m["__tests__"]]
        if m.get("call"):
            c = m["call"]
            p["llamada"] = {"tipo": "entra" if c["kind"] == "call" else "sale", "texto": c["text"], **({"ret": c["ret"]} if isinstance(c.get("ret"), bool) else {}),
                            **({"args": c["args"]} if c.get("args") else {}), **({"valor": c["value"]} if c.get("value") else {})}
        if any(s.highlights.values()) if isinstance(s.highlights, dict) else s.highlights:
            p["resalta"] = {k: seguro(v) for k, v in s.highlights.items()}
        extra = {k: seguro(v) for k, v in m.items() if k not in _PROPIAS and not k.startswith("__")}
        if extra:
            p["extra"] = extra
        if m.get("final"):
            p["fin"] = True
            if m.get("error"):
                p["error"] = m.get("error_msg") or "Error"
        tipos = {k: t for k, v in s.variables.items() if (t := tipo_de(v))}       # los de un StateTracker hecho a mano no los traen
        for k, t in {**tipos, **m.get("__kinds__", {})}.items():
            d = variables.setdefault(k, {})
            if _DE_QUE_SE_SABE_MAS.index(t) >= _DE_QUE_SE_SABE_MAS.index(d.get("tipo", "")):
                d["tipo"] = t
        for k, c in m.get("__classes__", {}).items():
            variables.setdefault(k, {})["clase"] = c
        for k, n in m.get("__sizes__", {}).items():
            variables.setdefault(k, {})["n"] = max(n, variables.get(k, {}).get("n", 0))
        antes = texto
        pasos.append(p)
    alias = list(alias)
    for ahora, viejo, nuevo, desde, hasta in cambian:
        if ahora < len(pasos):
            se_llama(pasos[:ahora], pasos[ahora], variables, alias, viejo, nuevo, desde, hasta)
    for k, d in variables.items():
        d.setdefault("tipo", "")
        if k.endswith("()"):                               # no es una variable: es lo que recuerda una función con @cache
            d["recuerda"] = k[:-2]
    for k, ks in (lejos or {}).items():
        if k in variables:
            variables[k]["lejos"] = {i: seguro(x) for i, x in ks.items()}
    traza = {"formato": 1, "lenguaje": "python", "codigo": lineas(codigo), "entrada": entrada, "salida": salida, "variables": variables, "pasos": pasos,
             "error": None, "truncada": False, "alias": alias}
    nombra(traza)
    sin_fallar(espera_a_la_libreria, traza)
    _recorta_colas(traza)
    _cuanto_mide(traza)
    completa(traza, sin_fallar(usos_python.usos, "\n".join(codigo), si_falla={}), consejero)
    return traza


def _sentencia(lineas_: Sequence[str], n: int) -> str:
    """La línea n y, si no se han cerrado sus paréntesis, las que siguen."""
    t = ""
    for li in lineas_[max(0, n - 1):n + 9]:
        t += li + "\n"
        if t.count("(") <= t.count(")") and t.strip():
            break
    return t


def espera_a_la_libreria(traza: Dict[str, Any]) -> None:
    """Mientras sort llama a la función que compara, la lista está a medio ordenar (en Python, vacía), y una cola de prioridad tiene un hueco. Eso no
    lo ha hecho el programa: hasta que la librería acaba, se sigue viendo como estaba."""
    pasos, codigo, py = traza["pasos"], traza["codigo"], traza["lenguaje"] != "cpp"
    nivel = lambda p: p.get("nivel", 0)      # noqa: E731
    vars_: Dict[str, Any] = {}
    corre = {0: ""}                                       # qué función hay abierta en cada nivel
    otros: Dict[str, Set[str]] = {}                       # cómo llaman las funciones a cada lista que se les pasa
    for n, otro in traza.get("alias", ()):
        otros.setdefault(n, set()).add(otro)

    def nombra_a(texto: str, n: str) -> bool:
        return any(re.search(rf"(?<!\w){re.escape(x.split('.')[-1])}(?!\w)", texto) for x in {n.removesuffix("[]"), *otros.get(n, ()), *otros.get(n.removesuffix("[]"), ())})
    i = 0
    while i < len(pasos):
        p, dice = pasos[i], pasos[i].get("llamada", {})
        if i and nivel(p) > nivel(pasos[i - 1]) and (py or dice.get("tipo") == "entra"):
            quien = re.split(r"[.:]", dice.get("texto", "").split("(")[0])[-1] if dice else ""
            llama = _sentencia(codigo, p.get("tras") or pasos[i - 1]["linea"])
            sola = quien != corre.get(nivel(p) - 1) and not re.search(rf"(?<!\w){re.escape(quien)}\s*(?:<[^;()]*>\s*)?\(", llama) if quien else re.search(r"\bkey\s*=|\b(?:map|filter|reduce)\(", llama)
            corre[nivel(p)] = quien
            fin = next((j for j in range(i + 1, len(pasos)) if nivel(pasos[j]) < nivel(p)), len(pasos) - 1) if sola else i
            suyas = "\n".join(codigo[k - 1] for k in {q.get("tras") or 0 for q in pasos[i:fin] if q.get("llamada", {}).get("tipo") != "entra"} if k and codigo[k - 1] not in llama) + llama.partition("lambda")[2]      # lo que hace la función por su cuenta sí se ve
            queda: Dict[str, Any] = {}
            for q in pasos[i:fin]:
                for n in [n for n, v in q.get("cambia", {}).items() if isinstance(v, (list, dict)) and isinstance(vars_.get(n), (list, dict)) and "@" not in v and not nombra_a(suyas, n)]:
                    queda[n] = q["cambia"].pop(n)
                if q.get("cambia") == {}:
                    del q["cambia"]
            if queda:
                queda = {n: v for n, v in queda.items() if v != vars_[n] or n in pasos[fin].get("cambia", {})}
                pasos[fin]["cambia"] = {**queda, **pasos[fin].get("cambia", {})}
                if not pasos[fin]["cambia"]:
                    del pasos[fin]["cambia"]
        for n in p.get("quita", ()):
            vars_.pop(n, None)
        vars_.update(p.get("cambia", {}))
        i += 1


def _recorta_colas(traza: Dict[str, Any], minimo: int = 64) -> None:
    """[0] * 200005: de una lista enorme solo interesa la parte que llega a cambiar."""
    listas: Dict[str, List[list]] = {}
    for p in traza["pasos"]:
        for n, v in p.get("cambia", {}).items():
            if isinstance(v, list) and len(v) > minimo:
                listas.setdefault(n, []).append(v)
                p.setdefault("mide", {}).setdefault(n, len(v))
    enes = [v for p in traza["pasos"] for k, v in p.get("cambia", {}).items() if k in ("n", "N") and isinstance(v, int) and 0 < v <= 120]
    for n, vs in listas.items():
        util = max(enes) + 1 if enes else 1
        for v in vs:
            k = len(v)
            while k > 1 and v[k - 1] == v[-1] and v[k - 2] == v[-1]:
                k -= 1
            util = max(util, k - 1 if k < len(v) else k)          # si no se repite, no es cola
        if all(isinstance(f, str) for v in vs for f in v) and vs[-1][-1] == "":       # [""] * 1005: las filas que nunca se leen
            util = 1 + max((i for v in vs for i, f in enumerate(v) if f), default=0)
        if util < max(map(len, vs)):
            d = traza["variables"].setdefault(n, {})
            d["n"] = max(p["mide"][n] for p in traza["pasos"] if n in p.get("mide", ()))
        for v in vs:
            if util < len(v):
                d["cola"] = v[-1]
                del v[util:]


def _cuanto_mide(traza: Dict[str, Any]) -> None:
    """De las que no han viajado enteras se sabe lo que miden, `n`. Una cola o un vector cambian de tamaño: ahí, lo que mide en cada paso, si es otra cosa."""
    for p in traza["pasos"]:
        tam = p.pop("mide", {})
        otro = {n: k for n, v in p.get("cambia", {}).items() if isinstance(v, (list, dict)) and "n" in traza["variables"].get(n, ()) and (k := tam.get(n, len(v))) != traza["variables"][n]["n"]}
        if otro:
            p["mide"] = otro


def trazar_python(codigo: str, entrada: str = "", max_pasos: int = 1500, limite: float = 8.0, consejero: Optional[Consejero] = None,
                  medir: bool = False, charla: Optional[Charla] = None) -> Dict[str, Any]:
    t0 = time.perf_counter()
    nodos: Optional[Set[str]] = None if charla else set()       # las clases cuyos objetos se enlazan entre sí: si alguna se descubre a medias, otra vez desde el principio
    while True:
        tracker = StateTracker()
        ins = CodeInstrumentor(tracker, max_snapshots=max_pasos, timeout_seconds=limite)
        juez = juez_python(codigo, entrada) if de_python(codigo) else None
        ins.run(codigo, entrada, measure=medir, judge=juez, streams=charla.con_python() if charla else None, nodes=nodos)
        if not ins.late_nodes:
            break
        nodos |= ins.late_nodes
    e = ins.error_info
    if e and e["type"] == "SyntaxError":
        raise NoCompila(*por_que(e["msg"], codigo, e["line"]), e["msg"])
    t = desde_snapshots(tracker.snapshots, codigo.split("\n"), ins.output, entrada, sorted(ins.alias), consejero, ins.renames, ins._far)
    lee = None if charla or juez else sin_fallar(lectura.de_python, codigo, ins.short, e, ins.unread, ins.last)
    if e:
        dice = _explica(e, codigo)
        if lee and lee.get("falta") == e["line"] and e["type"] != "EOFError" and not (e["type"] == "StopIteration" and "stdin" not in codigo):
            dice = explica("EOFError", "EOF when reading a line")
        t["error"] = {"tipo": "entrada", "mensaje": dice, "linea": 0} if e["type"] == "FaltaEntrada" else {"tipo": e["type"], "mensaje": dice, "linea": e["line"] or 0, **({"original": f"{e['type']}: {e['msg']}"} if dice != e["msg"] else {})}
        t["pasos"][-1]["error"] = dice
    t.update(truncada=ins.truncated,
             ms=round((time.perf_counter() - t0) * 1000))
    if ins.exec_time_ms is not None:
        t["ms_programa"] = round(ins.exec_time_ms, 3)
    if juez:
        sin_clase(t)
    if lee is not None:
        t["lectura"] = lee
    return t


def trazar_cpp(codigo: str, entrada: str = "", max_pasos: int = 1500, limite: float = 3.0, consejero: Optional[Consejero] = None,
               a_medias: bool = False, charla: Optional[Charla] = None, casillas: Optional[Dict[str, List[int]]] = None) -> Dict[str, Any]:
    """`casillas`: el mismo programa otra vez, y de esas listas también lo que hay en esas posiciones."""
    from cpp import ErrorDeCompilacion, motor
    from cpp import explica as por_que
    from cpp.cual import cual, sin_valor
    try:
        t, usos = motor().trazar(codigo, entrada, max_pasos, limite, a_medias, charla) if casillas is None else motor().con_casillas(codigo, entrada, casillas, max_pasos, limite, charla)
    except ErrorDeCompilacion as e:
        raise NoCompila(*por_que(e, codigo), e.mensaje) from None
    if motor().a_ciegas:
        t["a_ciegas"] = motor().a_ciegas
    t["avisos"] = motor().avisos
    t["codigo"] = lineas(t["codigo"])
    nombra(t)
    _cuanto_mide(t)
    if t["error"]:
        sin_fallar(cual, t, motor().mirado)
    elif not any("darle un valor" in (dice or "") or "dado un valor" in (dice or "") for _, dice, _ in t["avisos"]):
        nadie = sin_fallar(sin_valor, t, motor().mirado)
        if nadie:
            t["avisos"] = [*t["avisos"], (*nadie, None)]
    sin_fallar(espera_a_la_libreria, t)
    completa(t, usos, consejero)
    lee = t.pop("lee", None)
    if de_cpp(codigo, entrada):
        sin_clase(t)
    elif lee and not charla:
        lee = sin_fallar(lectura.de_cpp, lee, codigo, entrada, bool(t["error"]))
        if lee is not None:
            t["lectura"] = lee
    return t


def trazar(lenguaje: str, codigo: str, entrada: str = "", a_medias: bool = False, juez: str = "", **k) -> Dict[str, Any]:
    """`a_medias`: el código se está escribiendo, y se perdona lo que aún falta por cerrar. `juez`: el que le contesta, si es interactivo (ver
    charla.py); entonces la `entrada` es suya, y el programa no la ve."""
    if lenguaje not in LENGUAJES:
        raise ValueError(f"No sé trazar «{lenguaje}»: solo {', '.join(LENGUAJES)}")
    codigo, entrada = codigo.replace("\r\n", "\n"), lectura.limpia(entrada)
    charla = Charla(juez, entrada, k.get("limite", 3.0)) if juez.strip() else None
    t = trazar_cpp(codigo, entrada, a_medias=a_medias, charla=charla, **k) if lenguaje == "cpp" else trazar_python(codigo, entrada, charla=charla, **k)
    tocan = sin_fallar(recorte.tocadas, t, si_falla={})      # de las listas enormes, solo las casillas por las que se pasa
    lejos = recorte.lejos(t, tocan) if lenguaje == "cpp" and tocan else {n: d.pop("lejos") for n, d in t["variables"].items() if "lejos" in d}
    if lenguaje == "cpp" and lejos and not (t["error"] and t["error"]["tipo"] == "timeout"):
        if charla:
            charla.otra_vez()
        pide = {x: ks for n, ks in lejos.items() for x in {n.removesuffix("[]"), "this." + n.removesuffix("[]").split(".")[-1]}}
        ms = t["ms"]
        t = trazar_cpp(codigo, entrada, charla=charla, casillas=pide, **k)
        t["ms"] += ms
        tocan = sin_fallar(recorte.tocadas, t, si_falla={})
    if tocan:
        sin_fallar(recorte.recorta, t, tocan, lejos, si_falla=None)
    sin_fallar(recorte.tablas, t)
    for d in t["variables"].values():
        d.pop("cola", None)
    if charla:
        charla.apunta(t, lenguaje)
    sin_fallar(por_que_no_acaba, t)
    despistes = t.pop("avisos") if lenguaje == "cpp" else sin_fallar(mira_despistes, codigo, t, a_medias, sin_fallar, si_falla=[])
    despistes = [*despistes, *sin_fallar(de_los_pasos, t, despistes, si_falla=[])]
    despistes = sin_fallar(elige, despistes, t, si_falla=[])
    if despistes:
        t["avisos"] = despistes
    for p in t["pasos"]:                                      # al final, cuando cada una tiene ya el nombre con el que se ve
        en_orden = {n: list(v) for n, v in p.get("cambia", {}).items() if isinstance(v, InOrder)}
        if en_orden:
            p["orden"] = en_orden
    for n in mascaras(codigo) & {n for p in t["pasos"] for n, v in p.get("cambia", {}).items() if isinstance(v, int)}:
        t["variables"].setdefault(n, {})["bits"] = True
    return t


def prueba(lenguaje: str, codigo: str, entradas: Sequence[str], limite: float = 3.0, juez: str = "") -> List[Dict[str, Any]]:
    """Lo que escribe el programa con otras entradas, sin dibujarlo: [{"salida", "error"}, …]. Se pide después de trazar(). Con un `juez`, también
    qué le parece: "juez"."""
    codigo, res = codigo.replace("\r\n", "\n"), []
    for e in map(lectura.limpia, entradas):
        charla = Charla(juez, e, limite) if juez.strip() else None
        if lenguaje == "cpp":
            from cpp import motor
            t = motor().repite(codigo, e, limite, charla)
            res.append({"salida": t["salida"], "error": t["error"]})
        else:
            ins = CodeInstrumentor(StateTracker(), max_snapshots=2, timeout_seconds=limite)
            try:
                ins.run(codigo, e, measure=False, judge=juez_python(codigo, e) if de_python(codigo) else None, streams=charla.con_python() if charla else None)
            except FaltaEntrada as falta:
                res.append({"salida": "", "error": {"tipo": "entrada", "mensaje": str(falta), "linea": 0}})
                continue
            err = ins.error_info
            res.append({"salida": ins.output, "error": {"tipo": err["type"], "mensaje": _explica(err, codigo), "linea": err["line"] or 0} if err else None})
        if charla:
            charla.apunta(res[-1], lenguaje)
    return res


def _explica(e: Dict[str, Any], codigo: str) -> str:
    """Un error de Python, en castellano y, si se sabe, con qué trozo de la línea ha sido."""
    nombres = sin_fallar(de_los_nombres, e, codigo, si_falla="") if e.get("line") else ""
    if nombres:
        return nombres
    dice, cual = explica(e["type"], e["msg"], _nombres(codigo), _linea(codigo, e["line"])), sin_fallar(cual_falla, e, codigo, si_falla="")
    if not cual:
        return dice
    solo = e["type"] in ("KeyError", "AttributeError", "ValueError") or e["type"] == "TypeError" and "operand" not in e["msg"] and "not supported between" not in e["msg"]
    return cual if solo else f"{dice.split(':')[0] if e['type'] == 'IndexError' else dice}. {cual}"


def _linea(codigo: str, n: Optional[int]) -> str:
    ls = codigo.split("\n")
    return ls[n - 1] if n and n <= len(ls) else ""


def _nombres(codigo: str) -> set:
    """Los del programa, por si uno está mal escrito."""
    return set(re.findall(r"[^\W\d]\w*", codigo)) - set(keyword.kwlist)


def _prepara(lenguaje: str, codigo: str, entrada: str, limite: float, juez: str = "") -> None:
    """Deja el programa listo para prueba(), compilado si hace falta, o dice por qué no se puede."""
    if lenguaje == "cpp":
        from cpp import motor
        if motor().de != codigo:
            trazar(lenguaje, codigo, entrada, juez=juez, max_pasos=1, limite=limite)
    else:
        trazar(lenguaje, codigo, entrada, juez=juez, max_pasos=2, limite=limite)


def salidas(lenguaje: str, codigo: str, entradas: Sequence[str], limite: float = 1.0, hasta: float = 10.0, fallos: int = 0, juez: str = "") -> List[Dict[str, Any]]:
    """Lo que escribe con cada entrada, como prueba(). Lo deja a los `hasta` segundos, o cuando no ha acabado a tiempo con dos.
    `fallos`: si no es 0, también al fallar con tantas."""
    codigo, res, mal, escrito, t0 = codigo.replace("\r\n", "\n"), [], [], 0, time.perf_counter()
    if entradas:
        _prepara(lenguaje, codigo, entradas[0], limite, juez)
    for e in entradas:
        res += prueba(lenguaje, codigo, [e], limite, juez)
        mal += [res[-1]["error"]["tipo"]] if res[-1]["error"] else []
        escrito += len(res[-1]["salida"])
        if time.perf_counter() - t0 > hasta or escrito > MUCHO or fallos and len(mal) >= fallos or sum(t in ("timeout", "TimeoutError") for t in mal) > 1:
            break
    return res


def corre(codigo: str, entrada: str = "", limite: float = 2.0, **mas: Any) -> Dict[str, Any]:
    """Un programa de Python sin mirar lo que hace, que va mucho más deprisa: {"salida", "error", "ms"}. `mas`: ver run_plain() en instrumentor.py."""
    codigo = codigo.replace("\r\n", "\n")
    try:
        r = CodeInstrumentor(StateTracker(), timeout_seconds=limite).run_plain(codigo, entrada, ENTRADA_GRANDE, juez_python(codigo, entrada) if de_python(codigo) else None, **mas)
    except SyntaxError as e:
        raise NoCompila(*por_que(e.msg, codigo, e.lineno), e.msg) from None
    e = r["error"] or r["overflowed"] and {"type": "grande", "msg": f"Escribe más de {ENTRADA_GRANDE // 10 ** 6} MB.", "line": 0}
    return {"salida": r["stdout"], "ms": r["elapsed"], "error": {"tipo": e["type"], "mensaje": _explica(e, codigo), "linea": e["line"] or 0} if e else None}


def mide(lenguaje: str, codigo: str, entrada: str, limite: float = 2.0) -> Dict[str, Any]:
    """Cuánto tarda con esa entrada, sin dibujar nada; en C++, compilado como en un juez: {"ms", "error"}."""
    entrada = lectura.limpia(entrada)
    if lenguaje == "python":
        r = corre(codigo, entrada, limite)
        if r["error"] and r["error"]["tipo"] == "TimeoutError":
            r["error"].update(mensaje=f"Tarda más de {limite:g} segundos.", linea=0)
        e = r["error"] if r["error"] and r["error"]["tipo"] != "grande" else None      # que escriba mucho no es un fallo
        return {"ms": None if e else r["ms"], "error": e}
    from cpp import ErrorDeCompilacion, motor
    from cpp import explica as por_que
    try:
        r = motor().mide(codigo.replace("\r\n", "\n"), entrada, limite)
    except ErrorDeCompilacion as e:
        raise NoCompila(*por_que(e, codigo), e.mensaje) from None
    if r["error"]:                                                  # con las sondas se sabe en qué línea, si le da tiempo a llegar. También si no acaba: puede ser por escribir fuera de un array
        f = primer_fallo(lenguaje, codigo, [(entrada, None)], limite)
        if f and f["error"] and f["error"]["tipo"] != "timeout":
            r["error"] = f["error"]
    return r


def coincide(da: str, espera: str) -> bool:
    """Como la mayoría de los jueces: dato a dato, y con los decimales un margen de una millonésima. Lo mismo que hace web/casos.js."""
    a, b = da.split(), espera.split()
    numero = lambda x: re.fullmatch(r"-?\d*\.?\d+(?:e-?\d+)?", x, re.I)      # noqa: E731
    return len(a) == len(b) and all(x == y or "." in y and numero(x) and numero(y) and abs(float(x) - float(y)) <= 1e-6 * max(1, abs(float(y))) for x, y in zip(a, b))


def primer_fallo(lenguaje: str, codigo: str, casos: Sequence[Sequence[Optional[str]]], limite: float = 1.0, problema: str = "", juez: str = "") -> Optional[Dict[str, Any]]:
    """El primero de los casos (entrada, salida que se espera) con el que el programa falla o da otra cosa. None si van bien todos.
    Si no se sabe qué se espera (None), solo se mira que no falle. Si el `problema` admite varias respuestas, decide su juez (ver
    jueces.py), y en `pega` va qué tiene de malo la que ha dado. Si es interactivo, decide su `juez`."""
    codigo = codigo.replace("\r\n", "\n")
    if casos:
        _prepara(lenguaje, codigo, casos[0][0], limite, juez)
    for entrada, espera in casos:
        r = prueba(lenguaje, codigo, [entrada], limite, juez)[0]
        if juez:
            if r["error"] or r["juez"]["mal"]:
                return {"entrada": entrada, "esperada": None, **r}
            continue
        if espera is None and not r["error"]:
            continue
        mal = None if r["error"] else pega(problema, entrada, r["salida"], espera)
        if r["error"] or mal or mal is None and not coincide(r["salida"], espera):
            return {"entrada": entrada, "esperada": espera, **r, **({"pega": mal} if mal else {})}
    return None
