"""cabeceras.py — lo que tarda y solo hay que hacer una vez: compilar la librería estándar y las sondas.

Queda en la caché del usuario (~/.cache/dsa_visualizer o ~/Library/Caches/dsa_visualizer), en una carpeta por cada
combinación de compilador, opciones y sondas. Así, el editor arranca al momento a partir de la segunda vez.

    viz.hpp.pch / .gch   la librería y viz.hpp, para compilar programas
    viz.o                viz.cpp
    base.pch             la librería, para que la lea libclang
    remiendos/           las cabeceras que un libclang viejo no entiende, retocadas para él
"""
from __future__ import annotations

import atexit
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Callable, List, Sequence

import clang.cindex as ci

from . import sistema

AQUI = Path(__file__).resolve().parent
CADUCA = 30 * 24 * 3600                                  # lo que no se usa en un mes, se borra
SONDAS = ("viejo.hpp", "viz.hpp", "sistema.hpp", "viz.cpp")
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
            if m and not sistema.es_de_otro(d) and not sistema.vive(int(m.group(1))):
                shutil.rmtree(d, ignore_errors=True)
        except OSError:
            pass
    d = Path(tempfile.mkdtemp(prefix=f"viz_{os.getpid()}_"))
    atexit.register(shutil.rmtree, d, True)
    return d


def _raiz() -> Path:
    d = Path(os.environ.get("VIZ_CACHE") or sistema.cache() / "dsa_visualizer")
    try:
        d.mkdir(parents=True, exist_ok=True)
        if os.access(d, os.W_OK):
            return d
    except OSError:
        pass
    return taller()                                      # sin sitio donde guardar nada: se hace cada vez


def guardado(clave: Sequence[object], hace: Callable[[Path], None], vale: Callable[[Path], bool]) -> Path:
    """La carpeta con lo que deja hecho `hace`. Si ya está y `vale`, no se repite nada."""
    raiz, nombre = _raiz(), hashlib.sha256(repr(clave).encode()).hexdigest()[:16]
    d, listo = raiz / nombre, raiz / nombre / "listo"
    if listo.exists() and vale(d):
        os.utime(listo)
        return d
    with sistema.turno(raiz / "turno"):
        if not (listo.exists() and vale(d)):             # quizá lo ha hecho otro mientras esperábamos
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(exist_ok=True)                       # en Windows no se borra lo que otro editor tiene abierto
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
        version = subprocess.run([cxx, "--version"], capture_output=True, encoding="utf-8", errors="replace").stdout
        self.es_clang = "clang" in version.lower()
        self.base = [sistema.estandar(std), "-O0", "-g0", "-w", "-Wno-narrowing", *NO_SON_ERRORES, "-fno-omit-frame-pointer", "-DONLINE_JUDGE", "-D_GLIBCXX_ASSERTIONS", *extra]
        self.clave = [shutil.which(cxx), version, self.base, *((AQUI / f).read_bytes() for f in (*SONDAS, "cabeceras.py"))]
        self.prepara()

    def prepara(self) -> None:
        """Lanza RuntimeError si este compilador no puede con ellas."""
        d = guardado(self.clave, self._hace, self._vale)
        self.flags, self.objeto = self._opciones(d), d / "viz.o"

    @property
    def sin_digerir(self) -> List[str]:
        """Lo mismo que `flags`, leyendo las cabeceras otra vez."""
        return [x for x in self.flags if x != "-include-pch" and not x.endswith(".pch")]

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
            r = subprocess.run([self.cxx, *self.base, *opc, *mas, "-x", "c++-header", str(d / "viz.hpp"), "-o", str(sale)], capture_output=True, encoding="utf-8", errors="replace")
            if r.returncode == 0:
                r = subprocess.run([self.cxx, *self.base, "-O1", "-c", str(d / "viz.cpp"), "-o", str(d / "viz.o")], capture_output=True, encoding="utf-8", errors="replace")
            if r.returncode == 0:
                (d / "opciones").write_text(" ".join(opc))
                return
            fallo = r.stderr
        raise RuntimeError("No se han podido compilar las cabeceras de C++:\n" + fallo[-1500:])


# ── Para analizar ─────────────────────────────────────────────────────────────
# Lo que libclang no entiende de algunas librerías, y cómo hay que enseñárselo: (archivo, qué se queja, qué se cambia en una copia de ese archivo).
_REMIENDOS = [
    ("bits/stl_iterator.h", "member access into incomplete type", "-> decltype(__lhs.base() - __rhs.base())", "-> difference_type"),      # la de g++ 16, con el 18, que es el de PyPI
    ("valarray", "exception specification in declaration does not match", "valarray<_Tp>& __va) noexcept", "valarray<_Tp>& __va)"),        # la de g++ 9, que es la de Ubuntu 20.04
]
_NO_CONOCE = {"__builtin_popcountg": "-D__builtin_popcountg=__builtin_popcountll", "__builtin_clzg": "-D__builtin_clzg=__builtin_clzll", "__builtin_ctzg": "-D__builtin_ctzg=__builtin_ctzll"}


def _serios(tu: ci.TranslationUnit) -> List[ci.Diagnostic]:
    return [x for x in tu.diagnostics if x.severity >= ci.Diagnostic.Error]


def _remienda(quejas: Sequence[ci.Diagnostic], d: Path) -> List[str]:
    """Las opciones para que no se vuelva a quejar de eso. En `d` deja las copias retocadas."""
    res: List[str] = []
    for q in quejas:
        donde = Path(q.location.file.name) if q.location.file else Path()
        for archivo, dice, viejo, nuevo in _REMIENDOS:
            copia = d / "remiendos" / archivo
            if dice in q.spelling and donde.as_posix().endswith("/" + archivo) and not copia.exists():
                copia.parent.mkdir(parents=True, exist_ok=True)
                copia.write_text(donde.read_text(encoding="utf-8", errors="replace").replace(viejo, nuevo), encoding="utf-8")
                res += ["-isystem", str(d / "remiendos")]
        res += [opcion for n, opcion in _NO_CONOCE.items() if f"'{n}'" in q.spelling and opcion not in res]
    return res


def base_de_libclang(index: ci.Index, args: Sequence[str], cxx: str = "") -> List[str]:
    """Opciones para que libclang lea la librería ya digerida o, si no hay manera, entera con cada programa.

    La guarda libclang mismo. Pero el de los Xcode de 2026 no quiere usar lo que él guarda («compilation involves pch was disabled in
    precompiled file»), y entonces la hace `cxx`, si es un clang de esa misma versión. Lanza RuntimeError si no entiende la librería."""
    def opciones(d: Path) -> List[str]:
        return json.loads((d / "opciones").read_text(encoding="utf-8"))

    def sirve(d: Path) -> bool:
        try:
            tu = index.parse("prueba.cpp", ["-x", "c++", *opciones(d), *args], unsaved_files=[("prueba.cpp", "std::vector<int> v;\nint main() {}\n")])
        except (ci.TranslationUnitLoadError, OSError, ValueError):
            return False
        return not _serios(tu)

    def lee(d: Path, mas: Sequence[str]) -> ci.TranslationUnit:
        # 0x40: sin mirar los cuerpos de las funciones, que aquí no hacen falta
        return index.parse(str(d / "base.hpp"), ["-x", "c++-header", *mas, *args], options=0x40)

    def con_clang(d: Path, mas: Sequence[str]) -> None:
        # Con las plantillas ya resueltas; si no, libclang las resuelve otra vez en cada programa: 300 ms
        subprocess.run([cxx, "-x", "c++-header", "-w", *mas, *args, "-fpch-instantiate-templates", str(d / "base.hpp"), "-o", str(d / "base.pch")], capture_output=True, check=True)

    def hace(d: Path) -> None:
        (d / "base.hpp").write_text('#include "viejo.hpp"\n', encoding="utf-8")
        mas: List[str] = []
        for _ in range(4):
            tu = lee(d, mas)
            quejas = _serios(tu)
            nuevas = _remienda(quejas, d) if quejas else []
            if not nuevas:
                break
            mas += nuevas
        if quejas:
            raise RuntimeError(f"El analizador de C++ no entiende la librería de tu compilador: quizá es más nueva que él. Instala clang, o pon al día libclang (pip install -U libclang).\n{quejas[0]}")
        base = str(d / "base.pch")
        for como, otra in ((lambda: tu.save(base), []), (lambda: con_clang(d, mas), []), (lambda: tu.save(base), ["-Xclang", "-fno-validate-pch"])):
            (d / "opciones").write_text(json.dumps(["-include-pch", base, *otra, *mas]), encoding="utf-8")
            try:
                como()
                if sirve(d):
                    return
            except (ci.TranslationUnitSaveError, ci.TranslationUnitLoadError, subprocess.CalledProcessError, OSError):
                pass
        (d / "opciones").write_text(json.dumps(["-include", "viejo.hpp", *mas]), encoding="utf-8")

    libreria = Path(ci.conf.get_filename())
    clave = ["libclang", str(libreria), libreria.stat().st_mtime if libreria.exists() else 0, cxx, list(args), Path(__file__).read_bytes(), (AQUI / "viejo.hpp").read_bytes()]
    return opciones(guardado(clave, hace, sirve))
