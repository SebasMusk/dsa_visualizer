"""cabeceras.py — lo que tarda y solo hay que hacer una vez: compilar la librería estándar y las sondas.

Queda en la caché del usuario (~/.cache/dsa_visualizer o ~/Library/Caches/dsa_visualizer), en una carpeta por cada
combinación de compilador, opciones y sondas. Así, el editor arranca al momento a partir de la segunda vez.

    viz.hpp.pch / .gch   la librería y viz.hpp, para compilar programas
    viz.o                viz.cpp
    base.pch             la librería, para que la lea libclang
"""
from __future__ import annotations

import atexit
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator, List, Sequence

import clang.cindex as ci

AQUI = Path(__file__).resolve().parent
CADUCA = 30 * 24 * 3600                                  # lo que no se usa en un mes, se borra
SONDAS = ("viejo.hpp", "viz.hpp", "viz.cpp")
# Opciones que ayudan a encontrar fallos. No todos los compiladores las tienen: se prueban una vez.
_PATRON = ["-ftrivial-auto-var-init=pattern"]            # lo no inicializado sale como «¿?», no como basura
_COMPRUEBA = "signed-integer-overflow,integer-divide-by-zero,bounds,return,shift-exponent"
_TRAMPAS_CLANG = [f"-fsanitize={_COMPRUEBA}", f"-fsanitize-trap={_COMPRUEBA}"]
_TRAMPAS_GCC = [f"-fsanitize={_COMPRUEBA}", "-fsanitize-undefined-trap-on-error"]


def taller() -> Path:
    """Una carpeta para lo de este proceso. Se borra al terminar y, si no dio tiempo, la barre el siguiente."""
    for d in Path(tempfile.gettempdir()).glob("viz_*_*"):
        m = re.fullmatch(r"viz_(\d+)_\w+", d.name)
        try:
            if m and d.stat().st_uid == os.getuid():
                os.kill(int(m.group(1)), 0)              # no manda nada: solo pregunta si sigue vivo
        except ProcessLookupError:
            shutil.rmtree(d, ignore_errors=True)
        except OSError:
            pass
    d = Path(tempfile.mkdtemp(prefix=f"viz_{os.getpid()}_"))
    atexit.register(shutil.rmtree, d, True)
    return d


def _raiz() -> Path:
    casa = Path.home() / "Library/Caches" if sys.platform == "darwin" else Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    d = Path(os.environ.get("VIZ_CACHE") or casa / "dsa_visualizer")
    try:
        d.mkdir(parents=True, exist_ok=True)
        if os.access(d, os.W_OK):
            return d
    except OSError:
        pass
    return taller()                                      # sin sitio donde guardar nada: se hace cada vez


@contextmanager
def _turno(d: Path) -> Iterator[None]:
    """De uno en uno: dos editores a la vez no compilan lo mismo en el mismo sitio."""
    import fcntl
    with open(d / "turno", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def guardado(clave: Sequence[object], hace: Callable[[Path], None], vale: Callable[[Path], bool]) -> Path:
    """La carpeta con lo que deja hecho `hace`. Si ya está y `vale`, no se repite nada."""
    raiz, nombre = _raiz(), hashlib.sha256(repr(clave).encode()).hexdigest()[:16]
    d, listo = raiz / nombre, raiz / nombre / "listo"
    if listo.exists() and vale(d):
        os.utime(listo)
        return d
    with _turno(raiz):
        if not (listo.exists() and vale(d)):             # quizá lo ha hecho otro mientras esperábamos
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir()
            hace(d)
            listo.write_text("")
        for x in raiz.iterdir():
            if x != d and (x / "listo").exists() and time.time() - (x / "listo").stat().st_mtime > CADUCA:
                shutil.rmtree(x, ignore_errors=True)
    return d


# ── Para compilar ─────────────────────────────────────────────────────────────
# Con C++20, clang intenta hacer ya al compilar un «vector<int> g[200005];» global, casilla a casilla: más de un segundo para nada. Con esto se
# rinde antes. A los programas que de verdad calculan mucho al compilar, con constexpr, hay que quitárselo.
NO_SON_ERRORES = ["-Wno-error=parentheses", "-Wno-register"]      # 1 < x < 5 y register int i: clang los da por error, y con el g++ de los jueces compilan
POCAS_CUENTAS = "-fconstexpr-steps=20000"
SE_RINDE = "maximum step limit"                           # lo que dice cuando no le basta


class Compilador:
    """clang++ o g++, con las cabeceras ya compiladas: `flags` y `objeto` son lo que hay que pasarle."""

    def __init__(self, cxx: str, extra: Sequence[str], std: str) -> None:
        self.cxx = cxx
        version = subprocess.run([cxx, "--version"], capture_output=True, text=True).stdout
        self.es_clang = "clang" in version.lower()
        self.base = [f"-std={std}", "-O0", "-g0", "-w", "-Wno-narrowing", *NO_SON_ERRORES, "-fno-omit-frame-pointer", "-DONLINE_JUDGE", "-D_GLIBCXX_ASSERTIONS", *extra]
        self.clave = [shutil.which(cxx), version, self.base, *((AQUI / f).read_bytes() for f in (*SONDAS, "cabeceras.py"))]
        self.prepara()

    def prepara(self) -> None:
        """Lanza RuntimeError si este compilador no puede con ellas."""
        d = guardado(self.clave, self._hace, self._vale)
        self.flags, self.objeto = self._opciones(d), d / "viz.o"

    def _opciones(self, d: Path) -> List[str]:
        return [*self.base, *(d / "opciones").read_text().split(), *(["-include-pch", str(d / "viz.hpp.pch")] if self.es_clang else []), "-I", str(d)]

    def _vale(self, d: Path) -> bool:
        """Si el sistema se ha actualizado, las cabeceras compiladas dejan de valer."""
        prueba = d / "prueba.cpp"
        return prueba.exists() and subprocess.run([self.cxx, *self._opciones(d), "-fsyntax-only", str(prueba)], capture_output=True).returncode == 0

    def _hace(self, d: Path) -> None:
        for f in SONDAS:
            shutil.copy(AQUI / f, d)
        (d / "prueba.cpp").write_text('#include "viz.hpp"\nint main() {}\n')
        trampas = _TRAMPAS_CLANG if self.es_clang else _TRAMPAS_GCC
        # Con esto clang resuelve ya aquí las plantillas de la librería: la mitad de tiempo por edición.
        una_vez = ["-fpch-instantiate-templates"] if self.es_clang else []
        fallo = ""
        for opc, mas in ((_PATRON + trampas, una_vez), (trampas, una_vez), (_PATRON, una_vez), (_PATRON + trampas, []), ([], [])):
            sale = d / ("viz.hpp.pch" if self.es_clang else "viz.hpp.gch")
            r = subprocess.run([self.cxx, *self.base, *opc, *mas, "-x", "c++-header", str(d / "viz.hpp"), "-o", str(sale)], capture_output=True, text=True)
            if r.returncode == 0:
                r = subprocess.run([self.cxx, *self.base, "-O1", "-c", str(d / "viz.cpp"), "-o", str(d / "viz.o")], capture_output=True, text=True)
            if r.returncode == 0:
                (d / "opciones").write_text(" ".join(opc))
                return
            fallo = r.stderr
        raise RuntimeError("No se han podido compilar las cabeceras de C++:\n" + fallo[-1500:])


# ── Para analizar ─────────────────────────────────────────────────────────────
def base_de_libclang(index: ci.Index, args: Sequence[str], cxx: str = "") -> List[str]:
    """Opciones para que libclang lea la librería ya digerida. Lista vacía si no hay manera, y entonces la lee entera con cada programa.

    La guarda libclang mismo. Pero el de los Xcode de 2026 no quiere usar lo que él guarda («compilation involves pch was disabled in
    precompiled file»), y entonces la hace `cxx`, si es un clang de esa misma versión."""
    def opciones(d: Path) -> List[str]:
        return ["-include-pch", str(d / "base.pch"), *(d / "opciones").read_text().split()]

    def sirve(d: Path) -> bool:
        try:
            tu = index.parse("prueba.cpp", ["-x", "c++", *opciones(d), *args], unsaved_files=[("prueba.cpp", "std::vector<int> v;\nint main() {}\n")])
        except ci.TranslationUnitLoadError:
            return False
        return not any(x.severity >= ci.Diagnostic.Error for x in tu.diagnostics)

    def con_libclang(d: Path) -> None:
        # 0x40: sin mirar los cuerpos de las funciones, que aquí no hacen falta
        index.parse(str(d / "base.hpp"), ["-x", "c++-header", *args], options=0x40).save(str(d / "base.pch"))

    def con_clang(d: Path) -> None:
        # Con las plantillas ya resueltas; si no, libclang las resuelve otra vez en cada programa: 300 ms
        subprocess.run([cxx, "-x", "c++-header", "-w", *args, "-fpch-instantiate-templates", str(d / "base.hpp"), "-o", str(d / "base.pch")], capture_output=True, check=True)

    def hace(d: Path) -> None:
        (d / "base.hpp").write_text('#include "viejo.hpp"\n')
        for como, mas in ((con_libclang, ""), (con_clang, ""), (con_libclang, "-Xclang -fno-validate-pch")):
            (d / "opciones").write_text(mas)
            try:
                como(d)
                if sirve(d):
                    return
            except (ci.TranslationUnitSaveError, ci.TranslationUnitLoadError, subprocess.CalledProcessError, OSError):
                pass

    libreria = Path(ci.conf.get_filename())
    d = guardado(["libclang", str(libreria), libreria.stat().st_mtime if libreria.exists() else 0, cxx, list(args), Path(__file__).read_bytes(), (AQUI / "viejo.hpp").read_bytes()], hace, sirve)
    return opciones(d) if sirve(d) else []
