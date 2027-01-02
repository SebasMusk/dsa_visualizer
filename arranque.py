"""arranque.py — para que baste con «python3 app.py».

Lo único que hay que instalar es libclang, y va en la carpeta .venv del proyecto: ni el Python de Homebrew ni el de Ubuntu dejan
instalar nada fuera de una. Si ya está ahí, se usa, aunque no se haya activado. Si no, se pregunta.

Y si ya había uno abierto en otra terminal, se va a ese en vez de abrir dos: el navegador guarda los programas de cada uno por su dirección,
y en la de otro puerto parecería que se han perdido.
"""
from __future__ import annotations

import hashlib
import http.client
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

AQUI = Path(__file__).resolve().parent
VENV = AQUI / ".venv"


def prepara() -> None:
    """Si a este Python le falta libclang, sigue con el de la carpeta .venv."""
    if sys.prefix != sys.base_prefix or importlib.util.find_spec("clang"):
        return
    if suyo().exists() or instala():
        sigue([str(suyo()), *sys.argv])


def suyo() -> Path:
    """El Python de la carpeta .venv."""
    return VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def sigue(orden: List[str]) -> None:
    """Este proceso pasa a ser otro."""
    sys.stdout.flush()
    if os.name != "nt":
        os.execv(orden[0], orden)
    try:                                                 # en Windows, execv no espera a que acabe
        raise SystemExit(subprocess.run(orden).returncode)
    except KeyboardInterrupt:
        raise SystemExit(0) from None


def instala() -> bool:
    """True si se ha podido. Sin él todo funciona, menos C++."""
    if not sys.stdin or not sys.stdin.isatty():
        return False
    try:
        if input("Para C++ hace falta un paquete, libclang. ¿Lo instalo en la carpeta .venv de este proyecto? (S/n) ").strip().lower() not in ("", "s", "si", "sí"):
            return False
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("\nSin instalar nada.")
    nueva = not VENV.exists()
    print("Instalando… Tarda unos segundos, y solo es esta vez.", flush=True)
    try:
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
        subprocess.run([str(suyo()), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", str(AQUI / "requirements.txt")], check=True)
        return True
    except (subprocess.CalledProcessError, OSError):
        if nueva:
            shutil.rmtree(VENV, ignore_errors=True)
        print("No se ha podido instalar." + (" En Ubuntu y en Debian suele faltar esto: sudo apt install python3-venv" if sys.platform == "linux" else "") + "\nMientras tanto, se abre solo con Python.\n")
        return False


def sello() -> str:
    """Cambia si cambia el programa. Si es otro que al arrancar, ha llegado una versión nueva y el que está en marcha es el de antes."""
    fs = sorted(f for d in ("", "avisos", "cpp", "retoques", "vistas") for tipo in ("*.py", "*.hpp", "*.cpp") for f in (AQUI / d).glob(tipo))
    return hashlib.sha256(repr([(str(f), f.stat().st_mtime_ns, f.stat().st_size) for f in fs]).encode()).hexdigest()


def _pide(puerto: int, metodo: str, ruta: str, cuerpo: str = "{}", **cabeceras: str) -> str:
    """Lo que contesta quien esté en ese puerto, o "" si no hay nadie o no contesta."""
    c = http.client.HTTPConnection("127.0.0.1", puerto, timeout=2)
    try:
        c.request(metodo, ruta, cuerpo.encode() if metodo == "POST" else None, cabeceras)
        r = c.getresponse()
        dice = r.read()
        return dice.decode("utf-8", "replace") if r.status == 200 else ""
    except (OSError, http.client.HTTPException):
        return ""
    finally:
        c.close()


def abierto(puerto: int) -> Optional[str]:
    """El sello del visualizador de esta misma carpeta que ya está en ese puerto. None si no es él quien está."""
    try:
        d = json.loads(_pide(puerto, "GET", "/api/quien"))
        return d["sello"] if d["carpeta"] == str(AQUI) else None
    except (ValueError, KeyError, TypeError):
        return None


def pide(puerto: int, ruta: str, d: Dict[str, Any]) -> str:
    """Le pide algo a ese visualizador, como si fuera su página."""
    llave = re.search(r'<meta name="llave" content="([^"]+)"', _pide(puerto, "GET", "/"))
    return _pide(puerto, "POST", ruta, json.dumps(d), **{"X-Llave": llave[1] if llave else ""})


def releva(puerto: int, segundos: float = 6) -> None:
    """Le pide que se cierre, y espera a que deje libre el puerto."""
    pide(puerto, "/api/cierra", {})
    fin = time.monotonic() + segundos
    while time.monotonic() < fin and abierto(puerto):
        time.sleep(.1)
