"""archivo.py — el programa se escribe en otro editor: python3 app.py mia.cpp

La página lo enseña, y lo vuelve a dibujar cada vez que se guarda. Solo se lee ese archivo, el que se ha dicho en la terminal, y nunca se escribe en él.
"""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict, Optional

CADA = .12                                                   # segundos entre una mirada y la siguiente
FALTA = 2.0                                                  # los que puede no estar: hay editores que para guardar lo quitan y ponen otro
MAXIMO = 500_000


class Archivo:
    def __init__(self) -> None:
        self.ruta: Optional[Path] = None

    def sigue(self, ruta: Optional[Path]) -> None:
        self.ruta = ruta

    def marca(self) -> str:
        """Es otra cada vez que se guarda. «» si no está."""
        ruta = self.ruta
        try:
            s = ruta.stat() if ruta else None
        except OSError:
            s = None
        return f"{ruta}|{s.st_mtime_ns}|{s.st_size}|{s.st_ino}" if s else ""

    def espera(self, desde: str, segundos: float) -> Dict[str, Any]:
        """Lo que lleva escrito, en cuanto no sea lo de la marca `desde`. Si pasa ese rato y no ha cambiado, solo la marca."""
        fin, falta, antes = time.monotonic() + segundos, 0.0, ""
        while True:
            ruta = self.ruta                                     # mientras se espera pueden decir otro
            if not ruta:
                return {"nada": True}
            m = self.marca()
            falta = falta + CADA if not m else 0.0
            if falta > FALTA and desde != "no está":
                return {"marca": "no está", "nombre": ruta.name, "no_esta": True}
            if m and m != desde and m == antes:                  # dos veces igual: ya ha acabado de guardarlo
                return self.lee(ruta, m)
            if time.monotonic() > fin:
                return {"marca": desde}
            antes = m
            time.sleep(CADA)

    @staticmethod
    def lee(ruta: Path, marca: str) -> Dict[str, Any]:
        d = {"marca": marca, "ruta": str(ruta), "nombre": ruta.name, "lenguaje": "python" if ruta.suffix.lower() in (".py", ".pyw") else "cpp"}
        try:
            texto = ruta.read_bytes()[:MAXIMO + 1].decode("utf-8-sig", "replace")
        except OSError as e:
            return {**d, "fallo": f"No se puede leer {ruta.name}: {e.strerror}"}
        return {**d, "codigo": texto.replace("\r\n", "\n")} if len(texto) <= MAXIMO else {**d, "fallo": f"{ruta.name} es demasiado grande"}


ARCHIVO = Archivo()
