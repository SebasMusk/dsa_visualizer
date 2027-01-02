"""diagnostico.py — qué hay en este ordenador y cuánto tarda cada pieza.

    python3 diagnostico.py

Si el editor va lento o C++ no funciona, lo que escribe esto es lo que hace falta para saber por qué: pégalo en la incidencia.
No lee ni manda nada tuyo: solo prueba programas suyos.
"""
from __future__ import annotations

import faulthandler
import os
import platform
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any, Callable

import arranque

DUELE = 45                                                # si algo se queda parado más de estos segundos, se dice dónde
SUMA = """// %d
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    vector<int> v(n);
    for (int& x : v) cin >> x;
    sort(v.begin(), v.end());
    map<int, int> m;
    for (int x : v) m[x] += %d;
    cout << v[0] << ' ' << m.size() << '\\n';
}
"""


FALLOS = []


def dice(que: str, vale: Any = "") -> None:
    print(f"{que:44} {vale}", flush=True)


def mide(que: str, f: Callable[[], Any], cuenta: Callable[[Any], Any] = lambda x: "") -> Any:
    """Hace `f`, y escribe cuánto ha tardado y qué ha salido. Si se rompe, lo cuenta y sigue."""
    faulthandler.dump_traceback_later(DUELE, repeat=True)
    t = time.perf_counter()
    try:
        r = f()
        dice(que, f"{(time.perf_counter() - t) * 1000:7.0f} ms  {cuenta(r)}")
        return r
    except Exception:
        dice(que, f"{(time.perf_counter() - t) * 1000:7.0f} ms  HA FALLADO\n{traceback.format_exc()}")
        FALLOS.append(que)
        return None
    finally:
        faulthandler.cancel_dump_traceback_later()


def orden(*partes: str) -> str:
    try:
        r = subprocess.run(partes, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        return (r.stdout.strip() or r.stderr.strip()).split("\n")[0] or f"(nada, y sale con {r.returncode})"
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"no: {e}"


def quejas(tu: Any) -> str:
    serias = [d for d in tu.diagnostics if d.severity >= 3]
    return "sin errores" if not serias else f"{len(serias)} errores:" + "".join(f"\n      {d.location.file}:{d.location.line}: {d.spelling}" for d in serias[:6])


def por_que_no(ci: Any, m: Any) -> None:
    """La librería ya leída no vale: se repite paso a paso, para ver cuál falla y qué dice."""
    args = m.inst.args[m.inst.args.index("viejo.hpp") + 1:]
    index = ci.Index.create()
    with tempfile.TemporaryDirectory() as d:
        base, pch = Path(d) / "base.hpp", Path(d) / "base.pch"
        base.write_text('#include "viejo.hpp"\n')
        tu = mide("  leerla", lambda: index.parse(str(base), ["-x", "c++-header", *args], options=0x40), quejas)
        if tu and mide("  guardarla", lambda: tu.save(str(pch)) or pch.stat().st_size, lambda n: f"{n >> 20} MB"):
            mide("  usarla", lambda: index.parse("prueba.cpp", ["-x", "c++", "-include-pch", str(pch), *args], unsaved_files=[("prueba.cpp", "std::vector<int> v;\nint main() {}\n")]), quejas)
            dice("  y clang++, con esa misma", orden(m.cxx, "-x", "c++", "-include-pch", str(pch), *args, "-fsyntax-only", os.devnull))
        dice("  opciones", " ".join(args))


def mira() -> None:
    dice("Sistema", f"{platform.system()} {platform.release()} {platform.machine()}")
    if sys.platform == "darwin":
        dice("macOS", platform.mac_ver()[0])
        dice("Herramientas de Xcode", orden("xcode-select", "-p"))
        dice("SDK", orden("xcrun", "--show-sdk-path"))
    dice("Python", f"{platform.python_version()}  {sys.executable}")
    dice("Procesadores", os.cpu_count())
    from traza import trazar
    codigo = "n = int(input())\nv = sorted(map(int, input().split()))\nprint(v[0], n)\n"
    mide("Un programa de Python", lambda: trazar("python", codigo, "3\n3 1 2\n"), lambda t: f"{len(t['pasos'])} pasos, escribe {t['salida'].strip()!r}")
    try:
        import clang.cindex as ci

        from cpp import cabeceras, falta
        from cpp.motor import herramientas
    except ImportError as e:
        return dice("C++", f"no: {e}")
    if falta():
        return dice("C++", falta())
    cxx, extra = herramientas()
    dice("Compilador", f"{cxx}: {orden(cxx, '--version')}")
    dice("libclang", f"{ci.conf.get_filename()}  {ci.__file__}")
    dice("Opciones", " ".join(extra) or "ninguna")
    dice("Caché", cabeceras._raiz())
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / "nada.cpp", Path(d) / ("nada.exe" if sys.platform == "win32" else "nada")
        src.write_text("int main() {}\n")
        mide("Compilar un programa vacío", lambda: subprocess.run([cxx, *extra, str(src), "-o", str(exe)], capture_output=True, encoding="utf-8", errors="replace"), lambda r: r.stderr.strip()[:300])
        for vez in ("primera", "segunda"):                # en un Mac, la primera vez el sistema lo examina
            mide(f"  ejecutarlo por {vez} vez", lambda: subprocess.run([str(exe)]), lambda r: "" if r.returncode == 0 else f"sale con {r.returncode}")
        mide("  solo compilarlo", lambda: subprocess.run([cxx, *extra, "-c", str(src), "-o", f"{exe}.o"], capture_output=True, encoding="utf-8", errors="replace"), lambda r: r.stderr.strip()[:300])
        mide("  solo enlazarlo", lambda: subprocess.run([cxx, *extra, f"{exe}.o", "-o", str(exe)], capture_output=True, encoding="utf-8", errors="replace"), lambda r: r.stderr.strip()[:300])
        mide("  el compilador, sin hacer nada", lambda: subprocess.run([cxx, "--version"], capture_output=True))
    m = mide("Preparar C++ (solo la primera vez es largo)", lambda: __import__("cpp.motor", fromlist=["x"]).motor())
    if m is None:
        return
    dice("  estándar y opciones", f"{m.std}  {' '.join(m.con.flags)}")
    ya = "-include-pch" in m.inst.args
    dice("  la librería, ya leída por libclang", "sí" if ya else "NO: cada programa se analiza desde cero")
    if not ya:
        por_que_no(ci, m)
    for k in range(1, 4):
        codigo = SUMA % (k, k)
        inst = mide(f"Programa {k}: leerlo y poner las sondas", lambda: m.inst.instrumentar(codigo), lambda x: f"{len(x)} letras")
        if inst:
            exe = mide("  compilarlo", lambda: m.compilar(inst))
            if exe:
                mide("  ejecutarlo", lambda: m.ejecutar(exe, "5\n3 1 4 1 5\n", 1500, 10.0), lambda r: f"{len(r[0])} pasos, escribe {r[1].strip()!r}, sale con {r[3]} {r[2][:200]}")
        mide("  todo junto", lambda: trazar("cpp", codigo, "5\n3 1 4 1 5\n"), lambda t: f"{len(t['pasos'])} pasos, escribe {t['salida'].strip()!r}" + (f", {t['error']}" if t["error"] else ""))


if __name__ == "__main__":
    arranque.prepara()
    mira()
    sys.exit("\nHa fallado: " + ", ".join(x.strip() for x in FALLOS) if FALLOS else 0)
