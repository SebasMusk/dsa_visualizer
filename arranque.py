"""arranque.py — para que baste con «python3 app.py».

Lo único que hay que instalar es libclang, y va en la carpeta .venv del proyecto: ni el Python de Homebrew ni el de Ubuntu dejan
instalar nada fuera de una. Si ya está ahí, se usa, aunque no se haya activado. Si no, se pregunta.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
VENV = AQUI / ".venv"


def prepara() -> None:
    """Si a este Python le falta libclang, sigue con el de la carpeta .venv."""
    if os.name == "nt" or sys.prefix != sys.base_prefix or importlib.util.find_spec("clang"):      # en Windows, C++ va por WSL
        return
    suyo = VENV / "bin" / "python"
    if suyo.exists() or instala():
        sys.stdout.flush()
        os.execv(str(suyo), [str(suyo), *sys.argv])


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
        subprocess.run([str(VENV / "bin" / "python"), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", str(AQUI / "requirements.txt")], check=True)
        return True
    except (subprocess.CalledProcessError, OSError):
        if nueva:
            shutil.rmtree(VENV, ignore_errors=True)
        print("No se ha podido instalar." + (" En Ubuntu y en Debian suele faltar esto: sudo apt install python3-venv" if sys.platform == "linux" else "") + "\nMientras tanto, se abre solo con Python.\n")
        return False
