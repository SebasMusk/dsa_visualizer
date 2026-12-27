"""sistema.py — lo que cada sistema hace a su manera: Linux, Mac y Windows. La otra mitad, la que va dentro del programa, está en sistema.hpp."""
from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from itertools import count
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

WINDOWS, MAC = sys.platform == "win32", sys.platform == "darwin"
PILA = 256 << 20
_ARRAY = "Suele ser un array que se queda pequeño, o demasiadas llamadas unas dentro de otras."
_MEMORIA = "Suele ser que pide más memoria de la que hay, o un .at() fuera de sitio."

if WINDOWS:
    import ctypes
    import msvcrt
    from ctypes import wintypes

    _k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _k32.OpenProcess.restype = wintypes.HANDLE
    _k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    _k32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    _k32.CloseHandle.argtypes = [wintypes.HANDLE]
    _k32.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(ctypes.c_ulonglong)] * 4
    _k32.SetErrorMode(0x8003)                            # si un programa se rompe, que no salga la ventana de Windows: ya se dice aquí
    # Con qué número acaba un programa sin sondas que se rompe, y lo que suele ser. Ver corre.
    _POR_QUE = {3: _MEMORIA, 0xC0000005: _ARRAY, 0xC00000FD: "Demasiadas llamadas unas dentro de otras.", 0xC0000094: "Suele ser una división entre cero.", 0xC0000095: "Suele ser una división entre cero.",
               0xC0000409: _MEMORIA, 0xC0000374: "Suele ser un array que se queda pequeño.", 0xC0000017: "Pide más memoria de la que hay."}
else:
    import fcntl
    import resource
    _POR_QUE = {-signal.SIGSEGV: _ARRAY, -signal.SIGBUS: _ARRAY, -signal.SIGFPE: "Suele ser una división entre cero.", -signal.SIGABRT: _MEMORIA, -signal.SIGKILL: "Pide más memoria de la que hay."}


# ── Archivos ──────────────────────────────────────────────────────────────────
def cache() -> Path:
    """Dónde guarda cada sistema lo que se puede volver a hacer."""
    if WINDOWS:
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    return Path.home() / "Library/Caches" if MAC else Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")


def es_de_otro(d: Path) -> bool:
    return not WINDOWS and d.stat().st_uid != os.getuid()


@contextmanager
def turno(archivo: Path) -> Iterator[None]:
    """De uno en uno: dos editores a la vez no compilan lo mismo en el mismo sitio."""
    with open(archivo, "w", encoding="utf-8") as f:
        if WINDOWS:
            while True:
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)      # se cansa a los diez segundos
                    break
                except OSError:
                    pass
        else:
            fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if WINDOWS:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def para_programa(d: Path, nombre: str) -> Path:
    """Dónde dejar un programa recién compilado. En Windows no se puede escribir encima de uno que aún está abierto, y el antivirus los abre
    todos: cada vez, en un archivo nuevo."""
    if not WINDOWS:
        return d / nombre
    for viejo in d.glob(f"{nombre}_*.exe"):
        try:
            viejo.unlink()
        except OSError:                                  # la próxima vez
            pass
    return next(p for p in (d / f"{nombre}_{n}.exe" for n in count()) if not p.exists())


# ── Procesos ──────────────────────────────────────────────────────────────────
def vive(pid: int) -> bool:
    """¿Sigue en marcha ese proceso?"""
    if not WINDOWS:
        try:
            os.kill(pid, 0)                              # no manda nada: solo pregunta
        except ProcessLookupError:
            return False
        except OSError:
            pass
        return True
    h, como = _k32.OpenProcess(0x1000, False, pid), wintypes.DWORD()      # en Windows, os.kill(pid, 0) es un Ctrl+C
    if not h:
        return False
    _k32.GetExitCodeProcess(h, ctypes.byref(como))
    _k32.CloseHandle(h)
    return como.value == 259                             # STILL_ACTIVE


def mucha_pila() -> None:
    """Más pila para la recursión: los jueces dan 256 MB. En Mac no pasa de 64, y en Windows la pide cada programa (ver enlazador)."""
    if WINDOWS:
        return
    try:
        blando, duro = resource.getrlimit(resource.RLIMIT_STACK)
        tope = PILA if duro == resource.RLIM_INFINITY else min(PILA, duro)
        if blando != resource.RLIM_INFINITY and blando < tope:
            resource.setrlimit(resource.RLIMIT_STACK, (tope, duro))
    except (ValueError, OSError):
        pass


def entorno(suyo: Dict[str, str]) -> Dict[str, str]:
    """Las variables de entorno de un programa: las justas, para que salga siempre lo mismo."""
    quedan = ("PATH", "SYSTEMROOT", "TEMP", "TMP") if WINDOWS else ("PATH",)
    return {**{k: os.environ[k] for k in quedan if k in os.environ}, **suyo}


@contextmanager
def entrada_de(donde: Path, datos: bytes) -> Iterator[Tuple[Any, Optional[bytes]]]:
    """(lo que va en stdin, lo que hay que mandarle con communicate). En Windows, un archivo: si no, y el programa deja de leer, communicate se
    queda parado mandándosela y no mira la hora."""
    if not WINDOWS:
        yield subprocess.PIPE, datos
        return
    (donde / "entrada.txt").write_bytes(datos)
    with open(donde / "entrada.txt", "rb") as f:
        yield f, None


def despierta(p: subprocess.Popen, archivo: Path) -> None:
    """Le dice a un programa con sondas que lo deje, y que cuente cómo está. En Windows no hay señales: ve que aparece `archivo` (VIZ_AVISA), y lo borra."""
    if not WINDOWS:
        return p.send_signal(signal.SIGALRM)
    archivo.touch()
    hasta = time.monotonic() + 1
    while archivo.exists() and p.poll() is None and time.monotonic() < hasta:
        time.sleep(.002)


def acaba(rc: int) -> int:
    """Con qué número ha acabado un programa: menor que 0 si se ha roto."""
    if not WINDOWS or rc < 1 << 31:
        return rc
    return -1 if 0xC0000000 <= rc < 0xD0000000 else rc & 0xFF


def corre(orden: Sequence[str], entrada: bytes, limite: float, donde: Path) -> Tuple[str, float]:
    """(por qué se ha roto, o "", y los milisegundos que ha trabajado el procesador). Lanza TimeoutExpired."""
    antes = None if WINDOWS else resource.getrusage(resource.RUSAGE_CHILDREN)
    with entrada_de(donde, entrada) as (de, datos), subprocess.Popen(orden, stdin=de, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=donde) as p:
        try:
            p.communicate(datos, timeout=limite)
        except subprocess.TimeoutExpired:
            p.kill()
            raise
        if WINDOWS:
            t = [ctypes.c_ulonglong() for _ in range(4)]
            _k32.GetProcessTimes(int(p._handle), *map(ctypes.byref, t))      # type: ignore[attr-defined]
            ms = (t[2].value + t[3].value) / 1e4
    if not WINDOWS:
        ahora = resource.getrusage(resource.RUSAGE_CHILDREN)
        ms = (ahora.ru_utime + ahora.ru_stime - antes.ru_utime - antes.ru_stime) * 1000
    roto = acaba(p.returncode) < 0 or WINDOWS and p.returncode == 3       # 3: abort()
    return _POR_QUE.get(p.returncode, "El programa no llega al final.") if roto else "", ms


# ── El compilador ─────────────────────────────────────────────────────────────
def dice(*orden: str) -> str:
    """Lo que escribe una orden, o "" si falla."""
    r = subprocess.run(orden, capture_output=True, encoding="utf-8", errors="replace") if shutil.which(orden[0]) else None
    return r.stdout.strip() if r is not None and r.returncode == 0 else ""


def donde_busca(cxx: str) -> List[str]:
    """Las carpetas de las que saca las cabeceras."""
    r = subprocess.run([cxx, "-E", "-v", "-x", "c++", os.devnull], capture_output=True, encoding="utf-8", errors="replace", env={**os.environ, "LC_ALL": "C"})
    trozo = re.search(r"#include <\.\.\.>[^\n]*\n(.*?)\nEnd of search list", r.stderr, re.S)
    return [str(Path(x.strip()).resolve()) for x in trozo[1].split("\n")] if trozo else []


# Dónde deja el compilador cada programa que lo trae, por si no está en el PATH: es lo que más se olvida.
_SITIOS = (r"C:\msys64\ucrt64\bin", r"C:\msys64\mingw64\bin", r"C:\mingw64\bin", r"C:\MinGW\bin", r"C:\w64devkit\bin", r"C:\TDM-GCC-64\bin",
           r"%ProgramFiles%\CodeBlocks\MinGW\bin", r"%ProgramFiles(x86)%\CodeBlocks\MinGW\bin", r"%ProgramFiles(x86)%\Dev-Cpp\MinGW64\bin", r"%ProgramFiles(x86)%\Embarcadero\Dev-Cpp\TDM-GCC-64\bin")


MINIMO = 8                                               # el de Code::Blocks 20.03. Los de antes no entienden viz.hpp


@lru_cache(maxsize=None)
def _version(cxx: str) -> str:
    return dice(cxx, "-dumpversion")


def _es_viejo(cxx: str) -> bool:
    n = _version(cxx).split(".")[0]
    return n.isdigit() and int(n) < MINIMO


@lru_cache(maxsize=None)
def _de_windows(path: str) -> Tuple[str, bool]:
    """(el g++, o clang++, que se va a usar, si sirve): hace falta uno de 64 bits con la librería de GNU, y el clang que va con Visual Studio, por
    ejemplo, no la trae."""
    sitios = [os.path.expandvars(d) for d in _SITIOS]
    sitios += map(str, Path(os.environ.get("LOCALAPPDATA", "C:\\")).glob("Microsoft/WinGet/Packages/*/mingw64/bin"))
    hay = [shutil.which(c, path=path) for c in ("g++", "clang++", "x86_64-w64-mingw32-g++")] + [shutil.which("g++", path=d) for d in sitios]
    for c in dict.fromkeys(c for c in hay if c):
        if str(Path(c).parent) in sitios:
            os.environ["PATH"] = path + os.pathsep + str(Path(c).parent)      # el de MSYS2 busca ahí sus .dll
        if re.match("x86_64|aarch64", dice(c, "-dumpmachine")) and not _es_viejo(c) and any((Path(d) / "bits/stdc++.h").exists() for d in donde_busca(c)):
            return c, True
    os.environ["PATH"] = path
    return next((c for c in hay if c), "g++"), False


def compilador() -> str:
    """El que se va a usar. VIZ_CXX elige otro."""
    if os.environ.get("VIZ_CXX"):
        return os.environ["VIZ_CXX"]
    if WINDOWS:
        return _de_windows(os.environ.get("PATH", ""))[0]
    # En Mac, el de Apple aunque haya otro instalado: tiene que ser el que va con las cabeceras del sistema.
    return "/usr/bin/clang++" if MAC else "clang++" if shutil.which("clang++") else "g++"


def _como_se_instala() -> str:
    if WINDOWS:
        return "Instala uno con: winget install BrechtSanders.WinLibs.POSIX.UCRT, y abre otra terminal"
    suyo = next((g for g in ("apt install", "dnf install", "pacman -S", "zypper install") if shutil.which(g.split()[0])), "apt install")
    return f"Instala uno con: sudo {suyo} clang"


def falta() -> Optional[str]:
    """Qué hay que instalar para usar C++, o None si está todo."""
    if MAC and not dice("xcode-select", "-p"):           # /usr/bin/clang++ está siempre, pero solo avisa de que falta
        return "Falta el compilador de C++. Instálalo con: xcode-select --install"
    suyo = compilador()
    if not shutil.which(suyo):
        return f"Falta un compilador de C++. {_como_se_instala()}"
    if _es_viejo(suyo):
        return f"Tu compilador de C++ es el {_version(suyo)}, y hace falta el {MINIMO} o uno más nuevo. {_como_se_instala()}"
    if WINDOWS and "VIZ_CXX" not in os.environ and not _de_windows(os.environ["PATH"])[1]:
        return f"{suyo} no sirve: hace falta un g++ de 64 bits. {_como_se_instala()}"
    return None


def estandar(std: str) -> str:
    """En Windows, el de GNU: con el otro no están ni M_PI. En los demás están siempre."""
    return f"-std={std.replace('c++', 'gnu++') if WINDOWS else std}"


def enlazador(es_clang: bool) -> List[str]:
    """Las opciones de enlazar."""
    if WINDOWS:                                          # -static: que no dependa de que estén a mano las .dll del compilador
        return ["-static", f"-Wl,--stack,{PILA}"]
    if MAC:                                              # ahí setrlimit no pasa de 64 MB, pero el programa puede traer su propia pila
        return [f"-Wl,-stack_size,{PILA:#x}"]
    return ["-fuse-ld=lld"] if es_clang and shutil.which("ld.lld") else []      # enlaza en la mitad de tiempo


def version_de_libclang() -> int:
    """La del paquete de Python."""
    try:
        return int(version("libclang").split(".")[0])
    except (PackageNotFoundError, ValueError):
        return 0


def libclang_de(cxx: str) -> Optional[str]:
    """El libclang que va con ese clang++. En Linux, si es más nuevo que el del paquete de Python: sus cabeceras (immintrin.h…) solo las entiende él."""
    if MAC:
        dev = dice("xcode-select", "-p")
        return next((str(f) for f in (Path(dev) / "usr/lib/libclang.dylib", Path(dev) / "Toolchains/XcodeDefault.xctoolchain/usr/lib/libclang.dylib") if dev and f.exists()), None)
    m, suya = re.search(r"clang version (\d+)", dice(cxx, "--version")), version_de_libclang()
    if not m or not suya or int(m[1]) <= suya:
        return None
    suyas = Path(dice(cxx, "-print-resource-dir")).resolve().parents      # /usr/lib/llvm-21/lib/clang/21
    for d in (suyas[1], suyas[2] / "lib64", Path("/usr/lib64")) if len(suyas) > 2 else ():
        for f in sorted(d.glob(f"libclang-{m[1]}.so*")) + sorted(d.glob(f"libclang.so.{m[1]}*")) + sorted(d.glob("libclang.so*")):
            return str(f)
    return None
