"""app.py — el visualizador, en tu navegador:

    python3 app.py

Es un servidor que solo atiende a este ordenador. Ejecuta código, así que comprueba en cada
petición que viene de su propia página: ninguna otra web que tengas abierta puede usarlo.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import secrets
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote

import arranque
import contribuir
import recibidor
from archivo import ARCHIVO
from avisos.nada import por_que_no_escribe
from avisos.salida import por_que_no_es
from generador import FORMAS, NO_SE, agranda, con_forma, deduce
from js_renderer import WEB, archivos_js, html_de_traza
from jueces import pega
from reconoce import por_enlace
from traza import LENGUAJES
from vistas.aprender import con_reglas
from vistas.hechos import sin_fallar

AQUI, SELLO = Path(__file__).resolve().parent, arranque.sello()
MAX_CUERPO, MAX_CASOS, MAX_N = 1_000_000, 8, 1_000_000
LOTE = 250                                                   # entradas que se prueban de una vez al buscar un fallo
LIMITE = {"cpp": (0.3, 3.0), "python": (1.0, 8.0)}           # segundos de ejecución: en vivo, y al pulsar Ejecutar
MARGEN = {"cpp": 25.0, "python": 6.0}                        # lo que además puede tardar en compilar y escribir la traza


class Obrero:
    """Un proceso que traza. Si se atasca, se tira y se arranca otro."""

    def __init__(self, lenguaje: str) -> None:
        self.lenguaje, self.cerrojo = lenguaje, threading.Lock()
        self.p: Optional[subprocess.Popen] = None

    def arranca(self) -> Optional[str]:
        """None si está listo; si no, qué ha fallado."""
        if self.p is not None and self.p.poll() is None:
            return None
        self.para()
        self.p = subprocess.Popen([sys.executable, "-X", "utf8", str(AQUI / "obrero.py"), self.lenguaje], cwd=AQUI, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  encoding="utf-8")
        r = self.lee(60)
        return None if r.get("listo") else r.get("fallo") or "El trazador no arranca."

    def calienta(self) -> None:
        with self.cerrojo:
            self.arranca()

    def lee(self, segundos: float) -> Dict[str, Any]:
        reloj = threading.Timer(segundos, self.p.kill)
        reloj.start()
        try:
            linea = self.p.stdout.readline()
        finally:
            reloj.cancel()
        return json.loads(linea) if linea.endswith("\n") else {}

    def para(self) -> None:
        p, self.p = self.p, None                                 # al cerrar el visualizador puede haber otro hilo haciendo lo mismo
        if p is not None:
            p.kill()
            p.wait()
            for tubo in (p.stdin, p.stdout):
                try:
                    tubo.close()
                except (OSError, ValueError):                    # quedaba algo por mandarle
                    pass

    def traza(self, codigo: str, entrada: str, vivo: bool, casos: Sequence[str] = (), juez: str = "") -> Dict[str, Any]:
        """La traza con `entrada` y, si hay más casos, lo que escribe el programa con cada uno."""
        limite = LIMITE[self.lenguaje][0 if vivo else 1]
        return self.pide({"codigo": codigo, "entrada": entrada, "limite": limite, "vivo": vivo, "casos": casos, "juez": juez}, limite * (1 + len(casos)) + 2 * bool(juez))

    def pide(self, trabajo: Dict[str, Any], segundos: float) -> Dict[str, Any]:
        """Un trabajo para el proceso (ver obrero.py). `segundos`: lo que puede tardar en ejecutar, además de compilar."""
        with self.cerrojo:
            r: Dict[str, Any] = {"lleno": True}
            for _ in range(2):                                   # si no le queda memoria, puede que sea por lo de antes: otra vez, con uno nuevo
                if not r.get("lleno"):
                    break
                fallo = self.arranca()
                if fallo:
                    self.para()
                    return {"fallo": fallo}
                try:
                    self.p.stdin.write(json.dumps(trabajo) + "\n")
                    self.p.stdin.flush()
                    r = self.lee(segundos + MARGEN[self.lenguaje])
                except (OSError, ValueError, AttributeError):    # ya no está, o lo han cerrado mientras tanto
                    r = {}
                if r.get("lleno"):
                    self.para()
            if not r or r.get("lleno"):
                self.para()
                return {"fallo": "El programa ha tumbado el trazador: ¿usa muchísima memoria o no termina nunca?"}
            if any(((x or {}).get("error") or {}).get("tipo") == "TimeoutError" for x in (r.get("traza"), r.get("falla"), r.get("mide"), *r.get("casos", []), *r.get("salidas", []))):
                self.para()                              # en Python puede quedar un hilo que no para nunca
            return r


OBREROS = {k: Obrero(k) for k in LENGUAJES}


def trazar(d: Dict[str, Any]) -> Dict[str, Any]:
    len_ = d.get("lenguaje")
    if len_ not in OBREROS:
        return {"fallo": "No conozco ese lenguaje."}
    entrada, casos = str(d.get("entrada", "")), d.get("casos") or []
    casos = [str(c) for c in casos[:MAX_CASOS]] if isinstance(casos, list) else []
    r = OBREROS[len_].traza(str(d.get("codigo", "")), entrada, bool(d.get("vivo")), casos, str(d.get("juez") or ""))
    if d.get("ejercicio") and "traza" in r and not d.get("juez"):
        juzga(d["ejercicio"], d.get("esperadas"), [entrada, *casos], [r["traza"], *r.get("casos", [])], r)
    if "traza" in r and not d.get("juez") and (r.get("pegas") or [None])[0] is None:      # si no es lo que se espera, de dónde sale
        espera = str(d.get("esperada") or "")
        origen = sin_fallar(por_que_no_es, r["traza"], espera, entrada) or sin_fallar(por_que_no_escribe, r["traza"], espera, bool(d.get("vivo")))
        if origen:
            r["traza"]["origen"] = origen
    return r


def juzga(ejercicio: Any, esperadas: Any, entradas: Sequence[str], salidas: Sequence[Dict[str, Any]], r: Dict[str, Any]) -> None:
    """Si el problema admite varias respuestas, deja en r["pegas"] qué tiene de malo cada una: "" si vale, None si no se sabe cuál es una buena."""
    if isinstance(ejercicio, dict) and isinstance(esperadas, list):
        base = _base(ejercicio)
        r["pegas"] = [None if s["error"] or not str(b).strip() else pega(base, e, s["salida"], str(b)) for e, s, b in zip(entradas, salidas, esperadas)]


def _base(ejercicio: Any) -> str:
    """Cómo se llama su juez, si lo tiene: «cses-1667»."""
    e = ejercicio if isinstance(ejercicio, dict) else {}
    return contribuir.Ficha("cpp", "", str(e.get("titulo", "")), str(e.get("problema") or "")).base


def probar(d: Dict[str, Any]) -> Dict[str, Any]:
    """Una solución de un ejercicio, con todos sus casos: {"probados": cuántos hay, "falla": el primero que va mal, o null}."""
    len_, archivo = d.get("lenguaje"), str(d.get("archivo", ""))
    f, casos = next((f for f in contribuir.todas() if f.archivo == archivo), None), contribuir.casos().get(archivo)
    if len_ not in OBREROS:
        return {"fallo": "No conozco ese lenguaje."}
    if not f or not casos:
        return {"fallo": "Este ejercicio no tiene más casos."}
    return {"probados": len(casos), **OBREROS[len_].pide({"codigo": str(d.get("codigo", "")), "prueba": casos, "problema": f.base, "juez": f.juez, "limite": 1.0}, 20.0)}


# ── Buscar un fallo: el programa, con muchas entradas al azar ─────────────────
def deducir(d: Dict[str, Any]) -> Dict[str, Any]:
    """Un programa que hace entradas como la del ejemplo."""
    return {"genera": sin_fallar(deduce, str(d.get("entrada", "")), str(d.get("codigo", "")), si_falla=NO_SE)}


def generar(d: Dict[str, Any]) -> Dict[str, Any]:
    """Unas cuantas de las entradas que hace ese programa: {"entradas": […]}, o {"mal": qué le pasa}."""
    entradas, mal = _entradas(str(d.get("genera", "")), d.get("semilla"), 5)
    return {"mal": mal} if mal else {"entradas": entradas}


def _entradas(genera: str, semilla: Any, cuantas: int) -> Tuple[List[str], str]:
    r = OBREROS["python"].pide({"codigo": genera, "salidas": [""] * cuantas, "semilla": str(semilla), "limite": 1.0, "fallos": 1}, 12.0)
    mal = _que_le_pasa(r)
    entradas = [s["salida"] for s in r.get("salidas", [])]
    return entradas, mal or ("" if any(e.strip() for e in entradas) else "No escribe nada: la entrada se escribe con print.")


def _que_le_pasa(r: Dict[str, Any]) -> str:
    """Lo primero que ha ido mal al sacar unas salidas, y en qué línea."""
    e = r.get("no_compila") or next((s["error"] for s in r.get("salidas", []) if s["error"]), None)
    return (f"Línea {e['linea']}: " if e["linea"] else "") + e["mensaje"] if e else r.get("fallo") or r.get("falta") or ""


def _solucion(archivo: str) -> Optional[Dict[str, Any]]:
    """La de un ejercicio. La de otra persona no se ejecuta sola."""
    f = next((f for f in contribuir.todas() if f.archivo == archivo and f.autor == "ejemplo"), None)
    return {"lenguaje": f.lenguaje, "codigo": f.codigo} if f else None


def cual(d: Dict[str, Any]) -> Dict[str, Any]:
    """De qué ejercicio son un programa y sus casos, los más probables delante: {"fichas": [archivo, …], "por": "enlace", "salida" o "entrada"}."""
    fs, casos = por_enlace(str(d.get("codigo", "")), contribuir.todas()), d.get("casos")
    if fs:
        return {"fichas": [f.archivo for f in fs], "por": "enlace"}
    casos = [[str(e), str(s)] for e, s in casos[:MAX_CASOS]] if isinstance(casos, list) and all(isinstance(c, list) and len(c) == 2 for c in casos) else []
    return OBREROS["python"].pide({"reconoce": casos}, 9.0)


def buscar(d: Dict[str, Any]) -> Dict[str, Any]:
    """El programa con LOTE entradas al azar: {"probadas": cuántas, "falla": la más pequeña con la que va mal, o null}. Se compara con lo que
    escribe otro programa, que puede ser la solución de un ejercicio; sin él, solo se mira que no se rompa. Si lo que está mal es el que hace
    las entradas, o el otro: {"mal": qué le pasa, "de": "genera" u "otro"}."""
    len_, otro = d.get("lenguaje"), d.get("otro")
    if isinstance(otro, dict) and otro.get("archivo"):
        otro = _solucion(otro["archivo"])
    if len_ not in OBREROS or otro and otro.get("lenguaje") not in OBREROS:
        return {"fallo": "No conozco ese lenguaje."}
    r, t0 = _tanda(d, otro, str(d.get("semilla")), LOTE), time.monotonic()
    for k in range(4):                                        # quizá falle con algo más pequeño, que se entiende mejor
        if not r.get("falla") or time.monotonic() - t0 > 4:
            break
        menor = _tanda(d, otro, f"{d.get('semilla')} {k}", LOTE, len(r["falla"]["entrada"]))
        r["falla"] = menor.get("falla") or r["falla"]
    return r


def _tanda(d: Dict[str, Any], otro: Optional[Dict[str, Any]], semilla: str, cuantas: int, menos_de: int = MAX_CUERPO) -> Dict[str, Any]:
    entradas, mal = _entradas(str(d.get("genera", "")), semilla, cuantas)
    if mal:
        return {"mal": mal, "de": "genera"}
    entradas = sorted({e for e in entradas if len(e) < menos_de}, key=lambda e: (len(e), e))
    casos: List[Tuple[str, Optional[str]]] = [(e, None) for e in entradas]
    juez = str(d.get("juez") or "")                           # si es interactivo, ya hay quien diga si está bien
    if otro and entradas and not juez:
        r = OBREROS[otro["lenguaje"]].pide({"codigo": str(otro.get("codigo", "")), "salidas": entradas, "limite": 2.0}, 14.0)
        casos = [(e, s["salida"]) for e, s in zip(entradas, r.get("salidas", [])) if not s["error"]]      # si el que lo hace bien se rompe, esa entrada no vale
        if not casos:
            return {"mal": _que_le_pasa(r), "de": "otro", "entrada": entradas[0]}
    r = OBREROS[d["lenguaje"]].pide({"codigo": str(d.get("codigo", "")), "prueba": casos, "problema": _base(d.get("ejercicio")), "juez": juez, "limite": 1.0}, 1.0 * len(casos)) if casos else {"falla": None}
    return {"probadas": len(casos), **r}


def _parecen(d: Dict[str, Any]) -> List[Dict[str, str]]:
    """Los ejercicios que puede que esté resolviendo, si son pocos: el del enlace, o a los que les van bien sus casos."""
    r = cual(d)
    fs = {f.base: f for f in contribuir.todas() if f.archivo in r.get("fichas", ()) and not f.juez} if r.get("por") != "entrada" else {}
    return [{"archivo": f.archivo, "titulo": f.titulo} for f in fs.values()] if len(fs) < 4 else []


def linea(d: Dict[str, Any]) -> Dict[str, Any]:
    """En qué línea está el fallo de un programa que da mal algún caso. Se prueban cambios pequeños, y se dice con cuál pasan todos: lo que cuenta retoques.busca().
    Con `archivo`, el ejercicio que es, también tienen que pasar los suyos. Si no se dice, y puede que sea alguno, primero se contesta con cuáles: {"parecen": [{"archivo",
    "titulo"}, …]}; y si no lo es ninguno, se vuelve a pedir con `solo`. Con `uno`, no se busca si son dos fallos a la vez. Va por tandas de unos segundos: para
    seguir, otra vez con `desde`."""
    len_, archivo, casos = d.get("lenguaje"), str(d.get("archivo") or ""), d.get("casos")
    if len_ not in OBREROS:
        return {"fallo": "No conozco ese lenguaje."}
    f = next((f for f in contribuir.todas() if f.archivo == archivo), None)
    suyos = [[str(c[0]), str(c[1])] for c in casos[:MAX_CASOS] if isinstance(c, list) and len(c) == 2 and str(c[1]).strip()] if isinstance(casos, list) else []
    suyos += [c for c in contribuir.casos().get(archivo, []) if c not in suyos]
    if not suyos:
        return {"fallo": "Hace falta algún caso del que se sepa qué tiene que salir."}
    parecen = [] if f or d.get("solo") or d.get("desde") else _parecen(d)
    if parecen:
        return {"parecen": parecen}
    r = OBREROS[len_].pide({"codigo": str(d.get("codigo", "")), "retoca": suyos, "problema": f.base if f else _base(d.get("ejercicio")), "desde": max(0, int(d.get("desde") or 0)), "uno": bool(d.get("uno"))}, 25.0)
    if len_ == "python" and r.get("linea", {}).get("acaba"):              # de los que no acababan puede quedar alguno dando vueltas
        OBREROS[len_].para()
    return r.get("linea") or r


def medir(d: Dict[str, Any]) -> Dict[str, Any]:
    """Cuánto tarda el programa con una entrada de tamaño n: {"ms"}, o {"error"} si se rompe o tarda demasiado. {"mal"}: no se puede hacer
    una entrada así de grande. "letras": lo que ocupa la entrada. Si no se sabe agrandar la del ejemplo, se mide con esa: {"fija": true}. Con "solucion": archivo, se mide la de ese
    ejercicio con la misma entrada. Con "forma", una de FORMAS, con los datos así: {"igual": true} si no tiene nada que poner así."""
    genera, n = str(d.get("genera") or "") or deducir(d)["genera"], min(max(int(d.get("n") or 0), 1), MAX_N)
    if d.get("solucion"):
        d = {**d, **(_solucion(str(d["solucion"])) or {"lenguaje": ""})}
    len_, codigo, entrada = d.get("lenguaje"), str(d.get("codigo", "")), str(d.get("entrada", ""))
    if len_ not in OBREROS:
        return {"fallo": "No conozco ese lenguaje."}
    grande = agranda(genera, n)
    fija = genera == NO_SE or grande == agranda(genera, n + 1)
    if d.get("forma") in FORMAS:
        otra = con_forma(grande, d["forma"])
        if otra == grande:
            return {"igual": True}
        grande = otra
    if not fija:
        r = OBREROS["python"].pide({"codigo": grande, "corre": "", "semilla": n, "limite": 4.0}, 6.0)
        mal = _que_le_pasa(r)
        if mal:
            return {"mal": mal}
        entrada = r["salidas"][0]["salida"]
    r = OBREROS[len_].pide({"codigo": codigo, "mide": entrada, "limite": 2.0}, 6.0)
    return {**r["mide"], "fija": fija, "letras": len(entrada)} if "mide" in r else r


def pagina(d: Dict[str, Any]) -> Dict[str, Any]:
    """La animación en un archivo que se abre solo, para mandársela a alguien. Con los dibujos que se hayan elegido."""
    r = trazar({**d, "vivo": False, "casos": []})
    if "traza" not in r:
        return {"fallo": r.get("fallo") or r.get("falta") or "No compila."}
    vistas = d.get("vistas")
    for n, v in vistas.items() if isinstance(vistas, dict) else ():
        r["traza"]["variables"].setdefault(str(n), {})["vista"] = str(v)
    return {"html": html_de_traza(r["traza"], " ".join(str(d.get("titulo", "")).split())[:80] or "Mi programa")}


def ficha(d: Dict[str, Any]) -> Dict[str, Any]:
    """Prepara una contribución: ejecuta el programa, rellena la ficha y dice qué falta."""
    f = contribuir.Ficha(d.get("lenguaje", ""), str(d.get("codigo", "")), *(" ".join(str(d.get(k, "")).split()) for k in ("titulo", "problema", "autor")), str(d.get("entrada", "")))
    if f.lenguaje not in OBREROS:
        return {"mal": ["No conozco ese lenguaje."]}
    f.juez, f.tema, f.nivel = str(d.get("juez") or ""), str(d.get("tema", "")), int(d["nivel"]) if str(d.get("nivel", "")).isdigit() else 2
    f.original = next((x.original for x in contribuir.todas() if f.problema and x.problema == f.problema and x.original != f.titulo), "")
    f.vistas = {str(n): contribuir.Vista(str(v)) for n, v in (d.get("vistas") or {}).items()}
    contribuir.con_idea(f, str(d.get("idea") or ""))
    mal = contribuir.repasa(f)
    if mal:
        return {"mal": mal}
    r = trazar({**d, "codigo": f.codigo, "vivo": False})
    if "traza" not in r:
        n = r.get("no_compila")
        return {"mal": [f"No compila. Línea {n['linea']}: {n['mensaje']}" if n else r.get("fallo") or r.get("juez_mal") or "No se ha podido ejecutar."]}
    contribuir.rellena(f, r["traza"])
    mal = contribuir.comprueba(f, r["traza"])
    casos = contribuir.casos().get(f.problema) if f.problema and not mal else None
    if casos:                                                    # hay más casos de ese problema: también tienen que salir
        falla = OBREROS[f.lenguaje].pide({"codigo": f.codigo, "prueba": casos, "problema": f.base, "juez": f.juez, "limite": 1.0}, 20.0).get("falla")
        mal = [contribuir.cuenta_fallo(falla)] if falla else []
    if mal:
        return {"mal": mal}
    k = 2
    base = f.nombre
    nombre = base
    while (contribuir.CORPUS / nombre).exists():              # otra solución tuya al mismo problema
        nombre = base.replace(".", f"-{k}.")
        k += 1
    f.archivo = nombre
    url, cabe = contribuir.enlace(f)
    return {"archivo": nombre, "texto": contribuir.escribe(f), "enlace": url, "cabe": cabe, "salida": f.salida}


def guardar(d: Dict[str, Any]) -> Dict[str, Any]:
    r = ficha(d)
    if "texto" in r:
        contribuir.CORPUS.mkdir(exist_ok=True)
        (contribuir.CORPUS / r["archivo"]).write_text(r["texto"], encoding="utf-8")
        r["guardado"] = f"corpus/{r['archivo']}"
    return r


def corpus() -> Dict[str, Any]:
    fichas = contribuir.todas()
    casos = contribuir.casos(fichas)
    return {"temas": list(contribuir.TEMAS.items()), "ruta": contribuir.ruta(),
            "fichas": [{"archivo": f.archivo, "grupo": f.grupo, "titulo": f.titulo, "original": f.original, "autor": f.autor, "problema": f.problema, "tema": f.tema, "nivel": f.nivel, "lenguaje": f.lenguaje,
                        "codigo": f.codigo, "idea": f.idea, "juez": f.juez, "entrada": f.entrada, "salida": f.salida, "casos": len(casos.get(f.archivo, ())), "vistas": {n: v.dibujo for n, v in f.vistas.items()},
                        "elegidas": {n: v.dibujo for n, v in f.vistas.items() if v.senales and con_reglas(n, v.senales) != v.dibujo}} for f in sorted(fichas, key=lambda f: f.orden)]}


def _pagina(llave: str) -> str:
    """El editor, con los guiones del visor y las listas de temas y niveles ya puestas."""
    opciones = lambda d: "".join(f'<option value="{k}">{v}</option>' for k, v in d.items())      # noqa: E731
    pone = {"LLAVE": llave, "VISOR": "".join(f'<script src="/web/{f.relative_to(WEB).as_posix()}"></script>\n' for f in archivos_js()),
            "TEMAS": opciones(contribuir.TEMAS), "NIVELES": opciones(contribuir.NIVELES), "AL_DIA": "hidden" if arranque.sello() == SELLO else ""}
    s = (WEB / "index.html").read_text(encoding="utf-8")
    for k, v in pone.items():
        s = s.replace("{{" + k + "}}", v)
    return s


def sigue(d: Dict[str, Any]) -> Dict[str, Any]:
    """Se ha pedido en otra terminal: python3 app.py mia.cpp, con el visualizador ya abierto."""
    ruta = Path(str(d.get("ruta", "")))
    if not ruta.is_absolute() or not ruta.is_file():
        return {"fallo": "No encuentro ese archivo."}
    ARCHIVO.sigue(ruta)
    return {"bien": True}


POST = {"/api/sigue": sigue, "/api/trazar": trazar, "/api/probar": probar, "/api/deducir": deducir, "/api/generar": generar, "/api/cual": cual, "/api/buscar": buscar, "/api/medir": medir, "/api/linea": linea, "/api/pagina": pagina,
        "/api/ficha": ficha, "/api/guardar": guardar}


class Manejador(BaseHTTPRequestHandler):
    llave = secrets.token_urlsafe(24)
    protocol_version = "HTTP/1.1"

    def log_message(self, *_: Any) -> None:
        pass

    def responde(self, codigo: int, cuerpo: bytes, tipo: str) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'")
        self.end_headers()
        try:
            self.wfile.write(cuerpo)
        except OSError:                                          # la página se ha cerrado sin esperar la respuesta
            self.close_connection = True

    def json(self, d: Dict[str, Any], codigo: int = 200) -> None:
        self.responde(codigo, json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "application/json; charset=utf-8")

    def es_de_casa(self, con_llave: bool) -> bool:
        """El nombre con el que se pide y la llave de la página: sin las dos cosas, no es nuestro editor."""
        casa = {f"{h}:{self.server.server_port}" for h in ("127.0.0.1", "localhost")}
        origen = self.headers.get("Origin")
        return self.headers.get("Host") in casa and (origen is None or origen.removeprefix("http://") in casa) and \
            (not con_llave or secrets.compare_digest(self.headers.get("X-Llave", "").encode(), self.llave.encode()))

    def do_GET(self) -> None:
        ruta = self.path.split("?")[0]
        if not self.es_de_casa(con_llave=ruta.startswith("/api/") and ruta != "/api/quien"):
            return self.json({"fallo": "No permitido."}, 403)
        if ruta == "/":
            return self.responde(200, _pagina(self.llave).encode(), "text/html; charset=utf-8")
        if ruta == "/api/quien":                                 # lo pregunta app.py al arrancar, por si ya había uno abierto (ver arranque.py)
            return self.json({"carpeta": str(AQUI), "sello": SELLO})
        if ruta == "/api/corpus":
            return self.json(corpus())
        if ruta == "/api/problema":                              # contesta cuando llega uno, o al rato
            return self.json(recibidor.BUZON.espera(25))
        if ruta == "/api/archivo":                               # y esta, cuando se guarda el que se está editando en otro programa
            return self.json(ARCHIVO.espera(unquote(self.path.partition("?desde=")[2]), 25))
        archivo = (WEB / ruta.removeprefix("/web/")).resolve()
        if ruta.startswith("/web/") and WEB in archivo.parents and archivo.is_file():
            tipo = mimetypes.guess_type(archivo.name)[0] or "application/octet-stream"
            return self.responde(200, archivo.read_bytes(), tipo + ("; charset=utf-8" if tipo.startswith("text/") or tipo.endswith("javascript") else ""))
        self.json({"fallo": "No existe."}, 404)

    def do_POST(self) -> None:
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_CUERPO:
            self.close_connection = True
            return self.json({"fallo": "Es demasiado grande para dibujarlo: entre el programa y las entradas caben un millón de letras. Prueba con una entrada más pequeña."}, 413)
        cuerpo = self.rfile.read(n)
        if not self.es_de_casa(con_llave=True):
            return self.json({"fallo": "No permitido."}, 403)
        if self.path == "/api/cierra":                           # se ha abierto otra vez, con una versión más nueva
            self.server.relevo = True
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return self.json({})
        accion = POST.get(self.path)
        if accion is None:
            return self.json({"fallo": "No existe."}, 404)
        try:
            d = json.loads(cuerpo)
            if not isinstance(d, dict):
                raise ValueError
        except ValueError:
            return self.json({"fallo": "Petición mal hecha."}, 400)
        try:
            r = accion(d)
        except Exception as e:                                   # un fallo nuestro: que se diga, y no que la página se quede esperando
            traceback.print_exc()
            r = {"fallo": f"Algo ha fallado dentro del visualizador, no en tu programa: {type(e).__name__}. En la terminal está el detalle; si lo abres como «issue» en GitHub, se arregla."}
        self.json(r)


class Servidor(ThreadingHTTPServer):
    relevo = False                                               # ¿se cierra porque ya hay otro?
    allow_reuse_address = sys.platform != "win32"                # ahí significa que dos programas pueden quedarse con el mismo puerto

    def handle_error(self, request: Any, client_address: Any) -> None:
        if not isinstance(sys.exc_info()[1], ConnectionError):  # el navegador ha cortado: se ha cerrado la página, y ya está
            super().handle_error(request, client_address)


def servidor(puerto: int) -> ThreadingHTTPServer:
    """En el puerto pedido o, si está ocupado, en uno de los siguientes."""
    for p in range(puerto, puerto + 20):
        try:
            return Servidor(("127.0.0.1", p), Manejador)
        except OSError:
            continue
    raise SystemExit(f"No hay ningún puerto libre entre {puerto} y {puerto + 19}.")


def main() -> None:
    a = argparse.ArgumentParser(description="Visualizador de C++ y Python para programación competitiva.")
    a.add_argument("archivo", nargs="?", help="un .cpp o un .py que estás escribiendo en otro editor: se dibuja, y otra vez cada vez que lo guardas")
    a.add_argument("--puerto", type=int, default=8765)
    a.add_argument("--sin-navegador", action="store_true", help="no abre la página")
    o = a.parse_args()
    suyo = Path(o.archivo).expanduser().resolve() if o.archivo else None
    if suyo and not suyo.is_file():
        raise SystemExit(f"No encuentro {o.archivo}")
    arranque.prepara()
    url, otro, donde = f"http://127.0.0.1:{o.puerto}", arranque.abierto(o.puerto), "/#archivo" if suyo else ""
    if otro == SELLO:
        print(f"El visualizador ya estaba abierto, en otra terminal: {url}{donde}")
        if suyo:
            arranque.pide(o.puerto, "/api/sigue", {"ruta": str(suyo)})
        if not o.sin_navegador:
            webbrowser.open(url + donde)
        return
    if otro:
        print("Estaba abierto en otra terminal, con la versión de antes: aquel se cierra y sigue este.")
        arranque.releva(o.puerto)
    s = servidor(o.puerto)
    if s.server_port != o.puerto:
        print(f"El puerto {o.puerto} lo está usando otro programa, así que este va en el {s.server_port}. Lo que escribas ahí se guarda aparte.")
    url = f"http://127.0.0.1:{s.server_port}{donde}"
    if suyo:
        ARCHIVO.sigue(suyo)
        print(f"{suyo.name} se vuelve a dibujar cada vez que lo guardas.")
    recibidor.abre()
    for ob in OBREROS.values():                               # que estén calientes cuando llegue la primera tecla
        threading.Thread(target=ob.calienta, daemon=True).start()
    print(f"Visualizador en {url}   (Ctrl+C para parar)")
    if not o.sin_navegador:
        webbrowser.open(url)
    try:
        s.serve_forever()
        if s.relevo:
            print("Se ha abierto otra vez en otra terminal, así que este se cierra.")
    except KeyboardInterrupt:
        print()
    finally:
        s.server_close()
        for ob in OBREROS.values():
            ob.para()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:                                 # antes de acabar de arrancar
        print()
