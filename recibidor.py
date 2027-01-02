"""recibidor.py — trae problemas al editor con la extensión Competitive Companion: un clic en la página del problema
y llegan su nombre y sus ejemplos, sin copiar ni pegar.

Es un servidor aparte del editor, y mucho más corto de miras: guarda el último problema que ha llegado y nada más.
No ejecuta código. Solo escucha en este ordenador y solo hace caso a una extensión del navegador, no a una web
cualquiera que tengas abierta. El editor pregunta antes de usar lo que llega.
"""
from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional, Sequence

# Los puertos a los que escribe la extensión sin configurar nada. Otros programas usan alguno: vale el primero que esté libre.
PUERTOS = (10042, 10043, 6174, 4244, 1327, 10045, 27121)
EXTENSIONES = ("chrome-extension://", "moz-extension://", "safari-web-extension://")
MAX_CUERPO, MAX_CASOS, MAX_TEXTO = 4_000_000, 9, 200_000


class Buzon:
    """El último problema que ha llegado, y cuántos van. Se puede esperar a que llegue otro. Cada uno se entrega una vez."""

    def __init__(self) -> None:
        self.n = self.entregado = self.turno = 0
        self.problema: Optional[Dict[str, Any]] = None
        self.aviso = threading.Condition()

    def mete(self, problema: Dict[str, Any]) -> None:
        with self.aviso:
            self.n, self.problema = self.n + 1, problema
            self.aviso.notify_all()

    def espera(self, segundos: float) -> Dict[str, Any]:
        """{"problema": el que llegue, o None}. Solo espera uno, el último en ponerse: a los demás se les dice que hay «otra»
        página esperando. Así no se entrega a una pestaña que ya se ha cerrado."""
        with self.aviso:
            self.turno += 1
            mio = self.turno
            self.aviso.notify_all()
            llega = self.aviso.wait_for(lambda: self.turno != mio or self.n > self.entregado, segundos)
            if self.turno != mio:
                return {"problema": None, "otra": True}
            if not llega:
                return {"problema": None}
            self.entregado = self.n
            return {"problema": self.problema}


BUZON = Buzon()


def limpia(d: Any) -> Optional[Dict[str, Any]]:
    """Lo que manda la extensión → lo que usa el editor: solo textos y con un tamaño razonable. None si no es un problema."""
    if not isinstance(d, dict) or not isinstance(d.get("name"), str) or not isinstance(d.get("tests"), list):
        return None
    texto = lambda x, n=MAX_TEXTO: x[:n] if isinstance(x, str) else ""      # noqa: E731
    url = texto(d.get("url"), 500)
    casos = [{"entrada": texto(t.get("input")), "esperada": texto(t.get("output"))} for t in d["tests"][:MAX_CASOS] if isinstance(t, dict)]
    return {"titulo": " ".join(texto(d["name"], 200).split()), "juez": " ".join(texto(d.get("group"), 100).split()), "url": url if url.startswith("https://") else "", "casos": casos, "interactivo": d.get("interactive") is True}


class _Manejador(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_: Any) -> None:
        pass

    def dice(self, codigo: int) -> None:
        self.send_response(codigo)
        self.send_header("Content-Length", "0")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True

    def do_POST(self) -> None:
        casa = {f"{h}:{self.server.server_port}" for h in ("localhost", "127.0.0.1")}
        origen, n = self.headers.get("Origin"), int(self.headers.get("Content-Length") or 0)
        if self.headers.get("Host") not in casa or origen is not None and not origen.startswith(EXTENSIONES):
            return self.dice(403)
        if n > MAX_CUERPO:
            return self.dice(413)
        try:
            problema = limpia(json.loads(self.rfile.read(n)))
        except ValueError:
            problema = None
        if problema is None:
            return self.dice(400)
        BUZON.mete(problema)
        self.dice(200)


class _Servidor(ThreadingHTTPServer):
    allow_reuse_address = sys.platform != "win32"        # ahí significa que dos programas pueden quedarse con el mismo puerto


def abre(puertos: Sequence[int] = PUERTOS) -> Optional[ThreadingHTTPServer]:
    """Se pone a escuchar en segundo plano, o None si no hay ningún puerto libre."""
    for p in puertos:
        try:
            s = _Servidor(("127.0.0.1", p), _Manejador)
        except OSError:
            continue
        threading.Thread(target=s.serve_forever, daemon=True).start()
        return s
    return None
