"""motor.py — C++ de principio a fin: instrumentar, compilar, ejecutar y leer la traza."""
from __future__ import annotations

import copy
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

import clang.cindex as ci

import leetcode
from avisos import Aviso
from avisos.cpp import de_cpp as mira_despistes
from charla import SILENCIO, Charla
from instrumentor import turns_for
from traza import se_llama
from vistas import usos_cpp
from vistas.hechos import Uso, sin_fallar
from vistas.recorte import CABEN, Lista

from . import sistema
from .arreglos import _TEXTO, SUFIJO, arregla
from .cabeceras import AQUI, NO_SON_ERRORES, POCAS_CUENTAS, SE_RINDE, Compilador, taller
from .instrumentar import ErrorDeCompilacion, Instrumentador
from .sistema import falta

MAX_SALIDA = 200_000


def herramientas() -> Tuple[str, List[str]]:
    """(compilador, opciones) para esta máquina. VIZ_CXX elige otro compilador, y VIZ_OPCIONES añade opciones."""
    extra, cxx = os.environ.get("VIZ_OPCIONES", "").split(), sistema.compilador()
    if not ci.Config.loaded:
        suyo = sistema.libclang_de(cxx) or sistema.libclang_de("clang")      # el de la misma versión que las cabeceras del sistema
        if suyo:
            ci.Config.set_library_file(suyo)
            ci.Config.set_compatibility_check(False)
            try:
                ci.conf.lib
            except ci.LibclangError:                     # no se deja cargar: el del paquete
                ci.Config.library_file = None
    if sistema.MAC:
        sdk = sistema.dice("xcrun", "--show-sdk-path")
        extra = ["-stdlib=libc++", "-I", str(AQUI / "shim"), *(["-isysroot", sdk] if sdk else []), "-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST", *extra]
    return cxx, extra


# ── Errores, en cristiano. Los de compilación están en errores.py ───────────
VACIO = "front(), back(), top() o pop() con el contenedor vacío"
SIN_DECIR = 117                                                           # con lo que sale si se rompe y no puede ni contarlo: ver viz.cpp
_AL_EJECUTAR = {
    "timeout": "Se ha pasado de tiempo: ¿bucle infinito?",
    "largo": "No ha terminado a tiempo: ¿bucle infinito, o una entrada demasiado grande para dibujarla?",
    "output": "Imprime sin parar: ¿bucle infinito?",
    "nulo": "Has usado un puntero nulo",
    "pila": "Se ha llenado la pila: ¿recursión sin fin?",
    "espera": "El programa espera más datos",
    "honda": "No ha terminado a tiempo, con miles de llamadas abiertas: ¿recursión sin fin?",
    "segfault": "Acceso a memoria que no es tuya: ¿índice fuera de rango o puntero suelto?",
    "fpe": "División entre cero",
    "primero": "El iterador ya está en el primero, begin(): no hay ninguno antes",
    "borrado": "Ese elemento ya se ha borrado: después de s.erase(it), it no vale para nada (it = s.erase(it) da el siguiente)",
    "desborda": "Desbordamiento: el resultado no cabe en su tipo (¿int en lugar de long long?)",
    "array": "Índice fuera de rango",
    "sin_return": "La función termina sin devolver nada: falta un return",
    "desplaza": "Desplazamiento de bits imposible (¿1 << i en lugar de 1LL << i?)",
    "abort": "El programa ha abortado",
    "trap": "El programa se ha parado en esta línea: ¿índice fuera de rango, o un contenedor vacío?",
    "trampa": "El programa se ha parado en esta línea: ¿índice fuera de rango, desbordamiento, división entre cero o un return que falta?",
}


def primer_error(stderr: str) -> Optional[ErrorDeCompilacion]:
    """De todo lo que escribe el compilador, el primer error, puesto en la línea del programa que lo provoca."""
    m = re.search(r"^(.*?):(\d+):\d+: (?:fatal )?error: (.*)", stderr, re.M)
    if not m:
        return None
    if Path(m.group(1)).name == "main.cpp":
        return ErrorDeCompilacion(int(m.group(2)), m.group(3))
    n = re.search(r"main\.cpp:(\d+):\d+: +(?:note: in instantiation|required from here)", stderr)
    return ErrorDeCompilacion(int(n.group(1)) if n else 0, m.group(3), 0, True)


def _cual_de_ellas(linea: str) -> str:
    """g++ para el programa y no dice cuál de sus comprobaciones ha fallado. Si en la línea solo cabe una, es esa."""
    limpia = re.sub(_TEXTO, "", linea)
    fuera = limpia
    while "[" in fuera and re.search(r"\[[^\[\]]*\]", fuera):       # i - 1, en a[i - 1], no es lo que desborda
        fuera = re.sub(r"\[[^\[\]]*\]", "", fuera)
    caben = [q for q, hay in (("array", re.search(r"[\w\]]\s*\[", limpia)), ("fpe", re.search(r"[/%]", limpia)), ("desborda", re.search(r"[*+]|-(?!>)", fuera)),
                              ("desplaza", re.search(r"\d\w*\s*<<", fuera)), ("sin_return", re.fullmatch(r"\s*\}\s*", limpia))) if hay]
    return caben[0] if len(caben) == 1 else "trampa"


def _al_ejecutar(que: str, stderr: str, linea: str = "") -> str:
    """`linea`: el código de la línea que ha fallado."""
    if que in ("nulo", "segfault", "trap") and re.search(r"\.(top|front|back|pop\w*)\(\)", linea) and "->" not in linea:
        return VACIO                                      # no todas las librerías lo comprueban
    if que == "trap" and re.search(r"\w\s*\[", linea) and "->" not in linea:      # la de Mac no dice qué ha comprobado
        que = "array"
    if que == "trampa":
        que = _cual_de_ellas(linea)
    if que == "nulo" and re.search(r"\b(?:prev|r?begin|r?end|max_element|min_element)\s*\(", linea) and "->" not in linea:
        que = "fin"
    if que == "fin":
        de = re.search(r"\b(r?begin|max_element|min_element)\s*\(", linea)
        if re.search(r"\.\s*erase\s*\(", linea):
            return "erase() de algo que no está: el iterador está al final, end()"
        if re.search(r"(?:\bprev\s*\(|--)[^;]*\.end\s*\(", linea):
            return "Está vacío: antes de end() no hay ningún elemento"
        return f"{de[1]}() de algo vacío: no hay ningún elemento" if de and not re.search(r"_bound|\bfind", linea) else "Aquí no hay ningún elemento: el iterador está al final, end(), porque la búsqueda no ha encontrado nada"
    if que == "abort":
        if "__position != end()" in stderr or "non-dereferenceable" in stderr:
            return "erase() de algo que no está: el iterador está al final, end()"
        if "invalid_argument" in stderr and "sto" in linea:
            return "Ahí no hay ningún número que stoi, o stoll, pueda leer"
        if "out_of_range" in stderr and re.search(r"\bsto(?:i|l|ll|ul|ull)\s*\(", linea):
            return "Ese número no cabe: para los grandes, stoll"
        if "Assertion '__n < this->size()'" in stderr or "Assertion '__pos <= size()'" in stderr or "_M_range_check" in stderr or "out_of_range" in stderr:
            return "Índice fuera de rango"
        if "!this->empty()" in stderr:
            return VACIO
        if "get() != pointer()" in stderr or "_M_get() != nullptr" in stderr:      # *p, con un unique_ptr
            return _AL_EJECUTAR["nulo"]
        if "ios_base::failure" in stderr or "basic_ios::clear" in stderr:
            return "Se ha acabado la entrada: el programa intenta leer más de lo que hay"
        if re.search(r"bad_alloc|bad_array_new_length|length_error", stderr):
            return "Pide más memoria de la que hay (¿tamaño negativo o enorme?)"
        m = re.search(r"Assertion [`'](.+?)' failed", stderr) or re.search(r"Assertion failed: \((.+?)\), f", stderr) or re.search(r"Assertion failed: (.+), file .*, line \d", stderr)      # Linux, macOS, Windows
        if m:
            return f"No se cumple assert({m.group(1)})"
        m = re.search(r"(?:instance of '|exception of type )([\w:]*\w)", stderr)
        if m:
            return f"Excepción sin capturar: {m.group(1)}"
    return _AL_EJECUTAR.get(que, que)


# De qué se queja el analizador cuando un programa usa algo que llegó con C++23.
_DE_23 = re.compile(r"C\+\+2[3b]|(?:undeclared identifier|no template named) '(?:println|print|expected|unexpected|flat_\w+|byteswap|unreachable|to_underlying|generator|mdspan|move_only_function)'|"
                    r"named '(?:println|print|expected|unexpected|flat_\w+|byteswap|unreachable|to_underlying|generator|mdspan|move_only_function|to|zip\w*|enumerate|chunk\w*|slide|stride|adjacent\w*|"
                    r"pairwise\w*|cartesian_product|join_with|repeat|as_const|as_rvalue|contains\w*|starts_with|ends_with|fold_\w+|find_last\w*|from_range)' in namespace 'std|"
                    r"named '(?:contains|\w+_range|and_then|or_else)' in '(?:const )?std::(?:__\w+::)?(?:basic_string|optional|vector)(?!.*contains)")


class Motor:
    """Compilador y analizador ya calientes. Uno por proceso; un trabajo cada vez."""

    def __init__(self, std: str = "") -> None:
        problema = falta()
        if problema:
            raise RuntimeError(problema)
        self.cxx, self.extra = herramientas()
        sistema.mucha_pila()
        self.dir = taller()
        self.cerrojo = threading.Lock()
        for self.std in [std] if std else ["c++20", "c++17"]:      # C++20 entiende casi todo lo anterior; un compilador viejo puede no tenerlo
            try:
                self.con = Compilador(self.cxx, self.extra, self.std)
                break
            except RuntimeError:
                if self.std == "c++17" or std:
                    raise
        self.inst = Instrumentador(self.std, self.extra, self.dir)
        self.inst_leetcode: Optional[Instrumentador] = None
        self.modos: Dict[str, Any] = {}                  # lo mismo con otros estándares, si han hecho falta (ver en_su_estandar)
        self.mirado = self.inst                          # con cuál se ha analizado el último programa
        self.falta = ""
        self.suya = False                                # le cambia a cin de dónde lee: lo que haya ahí al acabar ya no es la entrada
        self.ultimo: Optional[Path] = None               # el último programa compilado, y su código si no hubo que arreglarle nada (ver arreglos.py)
        self.de = ""
        self.usos: Dict[str, Uso] = {}
        self.corta: Dict[str, str] = {}                  # qué vueltas de qué bucles no se han enseñado
        self.a_ciegas: List[str] = []                    # en qué funciones no se han podido poner sondas
        self.avisos: List[Aviso] = []                    # los despistes que se le han visto (ver avisos/)
        self.fijas: Dict[str, Any] = {}                  # cuánto vale cada constante
        self.rapido, self.exe_rapido = "", self.dir      # el último compilado sin sondas, para ver cuánto tarda
        self.enlaza = sistema.enlazador(self.con.es_clang)

    # ── el estándar ───────────────────────────────────────────────────────────
    def _pasa_a(self, std: str) -> bool:
        """False si este compilador no lo tiene."""
        self.modos[self.std] = (self.con, self.inst, self.inst_leetcode)
        if std not in self.modos:
            try:
                self.modos[std] = (Compilador(self.cxx, self.extra, std), Instrumentador(std, self.extra, self.dir), None)
            except RuntimeError:
                self.modos[std] = None
        if self.modos[std]:
            self.std, (self.con, self.inst, self.inst_leetcode), self.rapido = std, self.modos[std], ""
        return self.std == std

    def en_su_estandar(self, hace: Callable[[], Any]) -> Any:
        """Lo que da `hace`. Casi todo se escribe para C++20 o antes; C++23 se prepara, y tarda unos segundos, solo si un programa lo necesita."""
        try:
            return hace()
        except ErrorDeCompilacion as e:
            antes, otro = self.std, "c++20" if self.std == "c++23" else "c++23" if self.std == "c++20" and _DE_23.search(e.mensaje) else ""
            if not otro or not self._pasa_a(otro):
                raise
            try:
                return hace()
            except ErrorDeCompilacion:
                self._pasa_a(antes)
                raise e from None

    # ── pasos sueltos ─────────────────────────────────────────────────────────
    def compilar(self, codigo: str) -> Path:
        src, exe = self.dir / "main.cpp", sistema.para_programa(self.dir, "programa")
        src.write_text(codigo, encoding="utf-8")
        def compila():
            return self._compilador([*self.con.flags, str(src), str(self.con.objeto), *self.enlaza, "-o", str(exe)])
        r = compila()
        if r.returncode and "requires target feature" in r.stderr:      # clang no hace caso de #pragma GCC target("avx2"): se le dice con opciones, y entonces no le valen las cabeceras ya compiladas
            r = self._compilador([*self.con.sin_digerir, *_instrucciones(codigo), str(src), str(self.con.objeto), *self.enlaza, "-o", str(exe)])
        if r.returncode and ("main.cpp:" not in r.stderr or not self.con.objeto.exists()):   # no es cosa del programa: han borrado la caché, o el sistema se ha actualizado
            self.con.prepara()
            r = compila()
        if r.returncode:
            raise primer_error(r.stderr) or _falta_escribir(r.stderr, codigo) or ErrorDeCompilacion(0, "el compilador no puede con él: " + (r.stderr.strip()[-200:] or "no dice por qué"))
        return exe

    def _compilador(self, opciones: Sequence[str]) -> "subprocess.CompletedProcess[str]":
        for deprisa in ([POCAS_CUENTAS], []) if self.con.es_clang else ([],):
            r = subprocess.run([self.cxx, *deprisa, *opciones], capture_output=True, encoding="utf-8", errors="replace", cwd=self.dir, env={**os.environ, "LC_ALL": "C"})      # g++ traduce sus mensajes al idioma del sistema
            if not r.returncode or SE_RINDE not in r.stderr:
                break
        return r

    def ejecutar(self, exe: Path, entrada: str, max_pasos: int, limite: float, charla: Optional[Charla] = None, corta: Optional[Dict[str, str]] = None, espera: float = 3.0) -> Tuple[List[Dict[str, Any]], str, str, int]:
        """`limite`: lo que puede trabajar. `espera`: lo que se le da de más. Una parte, por si el ordenador está muy cargado y no le dejan; el resto, para que
        acabe por su cuenta y cuente hasta dónde ha llegado."""
        traza, sale, avisa = self.dir / "traza.jsonl", self.dir / "salida.txt", self.dir / "avisa"
        traza.write_bytes(b"")
        if avisa.exists():
            avisa.unlink()
        env = sistema.entorno({"VIZ_OUT": str(traza), "VIZ_MAX": str(max_pasos), "VIZ_TIMEOUT_MS": str(int(limite * 1000)), "VIZ_DE_MAS_MS": str(int(espera * 667)),
                               "MALLOC_PERTURB_": "85", "MallocPreScribble": "1", "MallocScribble": "1",      # memoria nueva con 0xAA, liberada con 0x55
                               **({"VIZ_CHARLA": "1", "VIZ_AVISA": str(avisa)} if charla else {}), **({"VIZ_SIN_RESTO": "1"} if self.suya else {}), **(corta or {})})
        with open(sale, "wb") as fo, tempfile.TemporaryFile() as fe, sistema.entrada_de(self.dir, entrada.encode()) as (de, datos):
            p = subprocess.Popen([str(exe)], stdin=subprocess.PIPE if charla else de, stdout=fo, stderr=fe, env=env, cwd=self.dir)
            try:
                if charla:
                    charla.con_proceso(p, sale, lambda: sistema.despierta(p, avisa))
                    p.wait(limite + 3)
                else:
                    p.communicate(datos, limite + espera)
                fe.seek(0)
                stderr, rc = fe.read().decode(errors="replace"), sistema.acaba(p.returncode)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
                stderr, rc = "", -9
            if charla:
                charla.acaba()
        pasos = []
        with open(traza, encoding="utf-8", errors="replace") as f:
            for linea in f:
                try:
                    pasos.append(json.loads(linea.replace(SUFIJO, "")))
                except ValueError:
                    pass                                   # la última línea puede quedar a medias
        lee = {k: v for p in pasos if "lee" in p for k, v in p["lee"].items()}      # lo que ha pasado con la entrada (ver lectura.py), delante
        pasos = [{"lee": lee}] * bool(lee) + [p for p in pasos if "lee" not in p]
        with open(sale, "rb") as f:
            salida = f.read(MAX_SALIDA + 1)
        if charla and not salida and not charla.leido and charla.silencio < SILENCIO * 3 and any(p.get("error") in ("espera", "timeout") for p in pasos[-1:]):
            charla.otra_vez(SILENCIO * 3)                 # no ha llegado a decir nada: aún estaba preparando algo o, en un ordenador muy cargado, arrancando
            return self.ejecutar(exe, entrada, max_pasos, limite, charla, corta)
        return pasos, salida[:MAX_SALIDA].decode(errors="ignore"), stderr, rc

    def _analiza(self, codigo: str, a_medias: bool, inst: Optional[Instrumentador] = None, previo: str = "") -> Tuple[str, str]:
        """(código, código con sondas). Si el análisis se queja de algo que tiene arreglo, lo arregla y repite."""
        inst = inst or self.inst
        for intento in range(12):
            try:
                return codigo, inst.instrumentar(codigo, previo=previo)
            except ErrorDeCompilacion as e:
                nuevo = arregla(codigo, e, a_medias) if intento < 11 else None
                if nuevo is None:
                    e.mensaje = e.mensaje.replace(SUFIJO, "")
                    raise
                codigo = nuevo
        raise AssertionError

    # ── todo junto ────────────────────────────────────────────────────────────
    def trazar(self, codigo: str, entrada: str = "", max_pasos: int = 1500, limite: float = 3.0, a_medias: bool = False, charla: Optional[Charla] = None) -> Tuple[Dict[str, Any], Dict[str, Uso]]:
        """(traza en el formato de docs/formato_traza.md, qué hace el código con cada estructura).
        Lanza ErrorDeCompilacion si no compila. `a_medias`: aún se está escribiendo (ver arreglos.py)."""
        return self.en_su_estandar(lambda: self._traza(codigo, entrada, max_pasos, limite, a_medias, charla))

    def _traza(self, codigo: str, entrada: str, max_pasos: int, limite: float, a_medias: bool, charla: Optional[Charla]) -> Tuple[Dict[str, Any], Dict[str, Uso]]:
        with self.cerrojo:
            self.de = ""
            t0 = time.perf_counter()
            clase, inst, previo, juez, self.falta = leetcode.de_cpp(codigo, entrada), self.inst, "", "", ""
            if clase:                                     # una clase Solution, como se entrega en LeetCode
                inst, previo = self._de_leetcode(codigo)
                codigo_c = codigo
            elif not re.search(r"\bmain\s*\(", codigo):    # aún no hay main: no hay nada que ejecutar
                codigo_c = codigo + "\nint main() {}\n"
            else:
                codigo_c = codigo
            self.suya = bool(re.search(r"\brdbuf\s*\(\s*\w", codigo))
            codigo_c, instrumentado = self._analiza(codigo_c, a_medias, inst, previo)
            self.mirado = inst
            self.avisos = sin_fallar(mira_despistes, inst.tu, inst.ruta, codigo_c, a_medias, sin_fallar, si_falla=[])
            if clase:
                juez, self.falta = leetcode.juez_cpp(codigo, clase, inst.firmas(clase), entrada)
            usos = {k.replace(SUFIJO, ""): u.sin(SUFIJO) for k, u in sin_fallar(usos_cpp.usos, inst, si_falla={}).items()}
            exe = self._compila_con_sondas(inst, codigo_c, instrumentado, previo, juez)
            self.ultimo, self.de = exe, codigo if codigo_c == codigo else ""
            crudos, salida, stderr, rc = self.ejecutar(exe, entrada, max_pasos, limite, charla)
            corta: Dict[str, str] = {}
            self.usos, self.corta, self.a_ciegas = usos, corta, inst.a_ciegas
            self.fijas = {n: v for n, v in inst.fijas.items() if v is not None and not (isinstance(v, (int, float)) and abs(v) >= 2 ** 53)}      # JavaScript perdería cifras
            while _hay_que_cortar(crudos, corta):         # no caben todos los pasos: otra vez, sin las vueltas que sobran de los bucles largos
                if charla:
                    charla.otra_vez()
                if crudos and crudos[-1].get("error") == "timeout":
                    limite = min(limite, 0.5)                             # ya se sabe que no acaba
                crudos, salida, stderr, rc = self.ejecutar(exe, entrada, max_pasos, limite, charla, corta)
            if rc == 77 and "LEETCODE falta" in stderr:
                raise leetcode.FaltaEntrada(self.falta)
            ms = (time.perf_counter() - t0) * 1000
        return a_traza(codigo, entrada, crudos, salida, stderr, rc, ms, self.fijas), usos

    def _compila_con_sondas(self, inst: Instrumentador, codigo: str, instrumentado: str, previo: str, juez: str) -> Path:
        """El análisis no ha visto ningún error: si no compila, será cosa de las sondas. Se quitan las de los return; si no basta, todas las de la
        función en la que falla, y al final, las de todas. Es mejor ver solo la salida que decirle a alguien que su programa está mal."""
        sin: List[int] = []
        todas = range(1, codigo.count("\n") + 2)
        for intento in range(6):
            try:
                return self.compilar(instrumentado + juez)
            except ErrorDeCompilacion as e:
                if "LEETCODE_TIPO" in e.mensaje:
                    raise leetcode.FaltaEntrada("No sé leer de la entrada, o escribir, algún tipo de los que usa ese método.") from None
                if len(sin) == len(todas):
                    raise
                if intento:
                    sin = [*sin, e.linea] if e.linea and e.linea not in sin and intento < 4 else list(todas)
                instrumentado = inst.instrumentar(codigo, retornos=False, previo=previo, sin=sin)
        raise AssertionError

    def con_casillas(self, codigo: str, entrada: str, casillas: Dict[str, List[int]], max_pasos: int, limite: float, charla: Optional[Charla] = None) -> Tuple[Dict[str, Any], Dict[str, Uso]]:
        """El último programa trazado, otra vez, y de esas listas enormes también esas casillas, que están lejos."""
        with self.cerrojo:
            t0 = time.perf_counter()
            pide = ";".join(f"{n} {' '.join(map(str, ks))}" for n, ks in casillas.items())
            crudos, salida, stderr, rc = self.ejecutar(self.ultimo, entrada, max_pasos, limite, charla, {**self.corta, "VIZ_CASILLAS": pide})
        return a_traza(codigo, entrada, crudos, salida, stderr, rc, (time.perf_counter() - t0) * 1000, self.fijas), self.usos

    def _de_leetcode(self, codigo: str) -> Tuple[Instrumentador, str]:
        """El analizador para una clase suelta, con lo que LeetCode pone por delante (ListNode, TreeNode…), y eso mismo para compilar."""
        shutil.copy(AQUI / "leetcode.hpp", self.dir)     # al lado del programa: en Windows, g++ no siempre entiende una ruta con acentos
        delante = self.dir / "previo.hpp"
        delante.write_text(leetcode.previo_cpp(codigo), encoding="utf-8")
        if self.inst_leetcode is None:
            self.inst_leetcode = Instrumentador(self.std, self.extra, self.dir, ["-include", str(delante)])
        return self.inst_leetcode, '#include "leetcode.hpp"\n' + leetcode.previo_cpp(codigo, sondas=True)

    def mide(self, codigo: str, entrada: str, limite: float) -> Dict[str, Any]:
        """Lo que tarda de verdad, sin sondas y con -O2: {"ms": lo que ha trabajado el procesador, "error"}."""
        return self.en_su_estandar(lambda: self._mide(codigo, entrada, limite))

    def _mide(self, codigo: str, entrada: str, limite: float) -> Dict[str, Any]:
        src = self.dir / "rapido.cpp"
        with self.cerrojo:
            entero, clase = codigo, leetcode.de_cpp(codigo, entrada)
            if clase:
                inst, previo = self._de_leetcode(codigo)
                self._analiza(codigo, False, inst, previo)
                juez, self.falta = leetcode.juez_cpp(codigo, clase, inst.firmas(clase), entrada)
                entero = f'#include "leetcode.hpp"\nnamespace __viz {{ struct vz_frame {{ vz_frame(const char*) {{}} }}; }}\n{leetcode.previo_cpp(codigo)}#line 1 "rapido.cpp"\n{codigo}{juez}'
            if entero != self.rapido:
                self.rapido = ""
                src.write_text(entero, encoding="utf-8")
                exe = sistema.para_programa(self.dir, "rapido")
                opciones = [x for x in self.extra if "HARDENING" not in x]
                r = self._compilador(["-O2", "-w", *NO_SON_ERRORES, sistema.estandar(self.std), *opciones, str(src), *self.enlaza, "-o", str(exe)])
                if r.returncode:
                    raise primer_error(r.stderr.replace("rapido.cpp", "main.cpp")) or ErrorDeCompilacion(0, r.stderr.strip()[-200:] or "el compilador no puede con él")
                self.rapido, self.exe_rapido = entero, exe
            try:
                roto, ms = sistema.corre([str(self.exe_rapido)], entrada.encode(), limite, self.dir)
            except subprocess.TimeoutExpired:
                return {"ms": None, "error": {"tipo": "timeout", "mensaje": f"Tarda más de {limite:g} segundos.", "linea": 0}}
        if roto:
            return {"ms": None, "error": {"tipo": "roto", "mensaje": roto, "linea": 0}}
        return {"ms": round(ms, 2), "error": None}

    def repite(self, codigo: str, entrada: str, limite: float = 3.0, charla: Optional[Charla] = None) -> Dict[str, Any]:
        """El último programa trazado, con otra entrada y sin dibujar nada: solo interesa qué escribe y si falla."""
        with self.cerrojo:
            crudos, salida, stderr, rc = self.ejecutar(self.ultimo, entrada, 0, limite, charla)
        if rc == 77 and "LEETCODE falta" in stderr:
            return {"salida": "", "error": {"tipo": "entrada", "mensaje": self.falta, "linea": 0}}
        return a_traza(codigo, entrada, crudos, salida, stderr, rc, 0)


def _instrucciones(codigo: str) -> List[str]:
    """#pragma GCC target("avx2,bmi2") → -mavx2 -mbmi2"""
    todas = [x.strip() for m in re.findall(r'^\s*#\s*pragma\s+GCC\s+target\s*(.*)', codigo, re.M) for t in re.findall(r'"([^"]*)"', m) for x in t.split(",")]
    return [f"-m{x.replace('abm', 'lzcnt')}" for x in dict.fromkeys(todas) if x and not x.startswith("tune=")]


def _falta_escribir(stderr: str, codigo: str) -> Optional[ErrorDeCompilacion]:
    """Un error al enlazar: void f(int);  se usa, y no está."""
    m = re.search(r"undefined (?:symbol: |reference to [`'])([^\n']+)|Undefined symbols[^\n]*\n\s*\"([^\"]+)\"", stderr)
    if not m:
        return None
    que = (m[1] or m[2]).strip()
    donde = re.search(r"\b" + re.escape(re.split(r"[ :]", re.split(r"[(\[<]", que)[0])[-1]) + r"\b", codigo.split('#line 1 "main.cpp"\n', 1)[-1])
    return ErrorDeCompilacion(donde.string.count("\n", 0, donde.start()) + 1 if donde else 0, f"«{que}» está declarada, pero falta escribirla")


def _hay_que_cortar(crudos: List[Dict[str, Any]], corta: Dict[str, str]) -> bool:
    """¿Hay que volver a ejecutarlo para que se vea entero? Pone en `corta` lo que hay que decirle a viz.cpp: de qué bucles se saltan
    vueltas, cuántas se enseñan y, si se ha roto en una de las que se saltaba, o ha salido de ahí con un break, en cuál hay que volver a mirar."""
    dice = next((p for p in reversed(crudos) if "largos" in p), None)
    if dice and "VIZ_LARGOS" not in corta:
        corta.update(VIZ_LARGOS=" ".join(map(str, dice["largos"])), VIZ_VUELTAS=str(min(turns_for(dice["hondura"]), dice["vueltas"])))
        return True
    if "VIZ_LARGOS" not in corta or dice:                 # ni así han cabido
        return False
    ya = corta.get("VIZ_MIRA", "").split()
    salto = crudos[-1].get("salto") if crudos and crudos[-1].get("error") not in ("timeout", "espera", "output") else None
    otras = [str(k) for k in ([salto] if salto else next((p["salidas"] for p in reversed(crudos) if "salidas" in p), [])) if str(k) not in ya]
    if otras and len(ya) < 60:
        corta["VIZ_MIRA"] = " ".join(ya + otras)
    return bool(otras) and len(ya) < 60


def a_traza(codigo: str, entrada: str, crudos: List[Dict[str, Any]], salida: str, stderr: str, rc: int, ms: float, fijas: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Las líneas JSON que escribe viz.hpp → la traza común."""
    lineas, bruto, info, pasos, error, truncada, alias = codigo.split("\n"), salida.encode(), {}, [], None, False, []
    salta = None
    van, antes = [], 0                                    # dónde ha ido a parar cada paso, y cuánto se había escrito en el último
    lee: Dict[str, Any] = {}
    nacen: Dict[str, Any] = {}
    acaba: Dict[str, Any] = {}
    for p in crudos:
        if "lee" in p:
            lee = p["lee"]
            continue
        if "nacen" in p:
            nacen = p["nacen"]
            continue
        if "error" in p:
            que = p["error"]
            if p.pop("eof", None):
                lee["fin_en"] = p["linea"]
            salta = p.get("salta")                        # ha llenado la salida en un bucle del que ya no se enseñaban las vueltas
            texto = "".join(lineas[p["linea"] - 1:p["linea"]]) if p["linea"] else ""
            error = {"tipo": que, "mensaje": _al_ejecutar("largo" if truncada and que == "timeout" else que, stderr, texto), "linea": p["linea"]}
            break
        if "truncada" in p:
            truncada = True
            continue
        if "largos" in p or "salidas" in p:
            continue
        if "acaba" in p:                                  # lo que ha dicho el último if, si detrás ya no ha pasado nada
            acaba = p
            continue
        if p.keys() == {"salta"}:                         # ha acabado sin salir del bucle, con un exit()
            salta = p["salta"]
            continue
        if pasos and pasos[-1].pop("detras", None):       # la línea que sigue a ese paso: la primera a la que se ha llegado, o la que ha hecho lo siguiente, como llamar a una función
            llama = p.get("llamada", {}).get("tipo") == "entra"
            pasos[-1]["linea"] = p.get("sigue") or (p.get("tras") if p.get("nivel", 0) == pasos[-1].get("nivel", 0) + llama and ("llamada" not in p or llama) else 0) or 0
        if "sigue" in p:
            continue
        for n, (tipo, clase, *tam) in p.pop("nuevas", {}).items():
            d = info.setdefault(n, {})
            if tipo:
                d["tipo"] = tipo
            if clase:
                d["clase"] = clase
            if tam:
                d["n"] = max(d.get("n", 0), tam[0])
            if tam[1:]:
                d["ancho"] = tam[1]
        for n, v in p.get("cambia", {}).items():
            if isinstance(v, dict) and v.keys() == {"~", "+"}:       # con casillas que están lejos: ver vistas/recorte.py
                p["cambia"][n] = Lista(v["~"])
                p["cambia"][n].lejos = v["+"]
        alias += p.pop("alias", [])
        van.append(len(pasos))
        for viejo, nuevo, desde, hasta in p.pop("eran", []):
            se_llama(pasos, p, info, alias, viejo, nuevo, van[desde - 1], van[hasta - 1])
        if p.get("cambia") == {} and not {"quita", "nodos", "llamada", "si", "vueltas", "salta"} & p.keys() and p["salida"] == antes:
            pasos[-1]["linea"] = pasos[-1]["linea"] if "llamada" in pasos[-1] else p["linea"]      # solo traía el nombre
            continue
        antes = p["salida"]
        p["salida"] = len(bruto[:p["salida"]].decode(errors="ignore"))
        if not p.get("nivel"):
            p.pop("nivel", None)
        pasos.append(p)
    ultima = (pasos[-1].get("tras") or pasos[-1]["linea"]) if pasos else 0
    if pasos and pasos[-1].pop("detras", None):
        pasos[-1]["linea"] = error["linea"] if error else 0
    if error is None and rc != 0:
        linea = pasos[-1]["linea"] or ultima if pasos and (rc < 0 or rc == SIN_DECIR) else ultima      # si se ha roto, en la que iba a correr
        if rc == 78 and "LEETCODE metodo " in stderr:
            error = {"tipo": "entrada", "mensaje": leetcode.no_tiene(stderr.rsplit("LEETCODE metodo ", 1)[1].strip()), "linea": 0}
        elif rc == -9:
            error = {"tipo": "timeout", "mensaje": _AL_EJECUTAR["largo" if truncada else "timeout"], "linea": linea}
        elif rc > 0 and rc != SIN_DECIR:
            error = {"tipo": "salida", "mensaje": f"main ha devuelto {rc}, y un programa que acaba bien devuelve 0", "linea": linea}
        else:
            error = {"tipo": "senal", "mensaje": _AL_EJECUTAR["segfault"], "linea": linea}
    fin = {"linea": error["linea"] if error else acaba["si"][-1][0] if "si" in acaba else ultima, "salida": len(salida), "fin": True, **{k: acaba[k] for k in ("si", "vueltas") if k in acaba and not error}}
    if error:
        fin["error"] = error["mensaje"]
        if nacen:
            fin["cambia"] = nacen
    if salta:
        fin["salta"] = salta
    pasos.append(fin)
    _rellena_colas(pasos, info)
    _char_de_numeros(pasos, info)
    return {"formato": 1, "lenguaje": "cpp", "codigo": lineas, "entrada": entrada, "salida": salida, "variables": info,
            "pasos": pasos, "error": error, "truncada": truncada, "ms": round(ms), "alias": alias, **({"constantes": fijas} if fijas else {}), **({"lee": lee} if lee else {})}


def _char_de_numeros(pasos: List[Dict[str, Any]], info: Dict[str, Dict[str, Any]]) -> None:
    """char vis[N] o vector<char> con ceros y unos: no son letras, son números de un byte, y así se escriben."""
    def letras(v: Any) -> Set[str]:
        return set(v) if isinstance(v, str) else set().union(*map(letras, v)) if isinstance(v, list) else {"?"}

    def numeros(v: Any, largo: int) -> Any:               # `largo`: lo que mide un texto entero; 0 si van letra a letra
        if isinstance(v, list):
            return [numeros(x, largo) for x in v]
        return [*map(ord, v)] + [0] * (largo - len(v)) if largo else ord(v) if v else 0
    for n, d in info.items():
        vs = [p["cambia"][n] for p in pasos if p.get("cambia", {}).get(n)] if d.get("tipo") in ("str", "list") else []
        una = vs[0] if vs else 0
        while isinstance(una, list) and una:
            una = una[0]
        hay = letras(vs) if isinstance(una, str) else set()
        if not any("\0" < c < "\t" for c in hay) or any(c >= " " or c in "\t\n\r" for c in hay):
            continue
        textos = vs if d["tipo"] == "str" else [x for v in vs for x in v]      # en char vis[N][M], una fila de texto por cada una
        largo = max(map(len, textos)) if all(isinstance(x, str) for x in textos) else 0
        largo = largo if d["tipo"] == "str" or largo > 1 else 0
        d["tipo"] = "list"
        d.pop("ancho", None)
        for p in pasos:
            if n in p.get("cambia", {}):
                p["cambia"][n] = numeros(p["cambia"][n], largo)
        if "cola" in d:
            d["cola"] = numeros(d["cola"], largo)


def _rellena_colas(pasos: List[Dict[str, Any]], info: Dict[str, Dict[str, Any]]) -> None:
    """Una lista grande llega sin su cola repetida. Se deja en todos los pasos el mismo largo, para que el
    dibujo no salte: hasta la última posición que se usa, y como poco hasta n si hay una variable n."""
    largo: Dict[str, int] = {}
    ancho: Dict[str, int] = {}
    todos: Dict[str, set] = {}                            # lo largas que llegan las filas
    for p in pasos:
        for n, v in p.get("cambia", {}).items():
            if info.get(n, {}).get("n") and isinstance(v, list) and v:
                largo[n] = max(largo.get(n, 0), len(v) + (n not in p.get("mide", ())))      # la que ha llegado entera no trae cola
                if all(isinstance(f, list) and f for f in v) and info[n].get("tipo") == "list" or "ancho" in info[n] and all(isinstance(f, str) for f in v):
                    todos.setdefault(n, set()).update(map(len, v))
                    ancho[n] = max(todos[n])
    def hasta(usado: int, nombres: str, total: int) -> int:
        """El último valor es la cola y sobra, si no llegan todos; pero si n (o m) dice que hay alguna posición más, se deja."""
        if usado >= min(total, CABEN):
            return usado
        enes = [v + 1 for p in pasos for k, v in p.get("cambia", {}).items() if k in nombres.split() and isinstance(v, int) and usado <= v + 1 <= 121]
        return max(usado - 1, max(enes) if enes and max(enes) - usado <= 60 else 1)

    largo = {n: hasta(k, "n N", info[n]["n"]) for n, k in largo.items()}
    for n in largo:                                       # string g[1005];  Las filas que nunca se leen están vacías
        vs = [p["cambia"][n] for p in pasos if isinstance(p.get("cambia", {}).get(n), list)]
        if all(isinstance(f, str) for v in vs for f in v) and vs[-1] and vs[-1][-1] == "":
            largo[n] = min(largo[n], 1 + max((i for v in vs for i, f in enumerate(v) if f), default=0))
    tablas = {n: w for n, w in ancho.items() if any(isinstance(f, str) for p in pasos for f in (p.get("cambia", {}).get(n) or [])[:1])}      # char g[20][20]: cada fila, un texto
    ancho = {n: max(k if k >= info[n].get("ancho", k + 1) else k - 1, min((v + 1 for p in pasos for x, v in p.get("cambia", {}).items() if x in ("m", "M", "W", "k", "n") and isinstance(v, int) and k <= v + 1 <= k + 3), default=1))
             for n, k in ancho.items() if n not in tablas and (len(todos[n]) > 1 or k == 1)}      # si siempre miden lo mismo, es que no se han recortado: up[N][20]
    for p in pasos:
        for n, v in p.get("cambia", {}).items():
            if n in largo and isinstance(v, list) and v:
                if n in ancho and all(isinstance(f, list) and f for f in v):
                    for f in v:
                        f += [f[-1]] * (ancho[n] - len(f))
                        del f[ancho[n]:]
                if n in tablas:
                    v[:] = [f if f else "\0" * tablas[n] for f in v] if tablas[n] > 1 else v
                if n in p.get("mide", ()):
                    info[n]["cola"] = v[-1]                # lo que hay en lo que se quita, por si a alguien le hace falta (vistas/juntas.py)
                    v += [copy.copy(v[-1]) for _ in range(min(largo[n], p["mide"][n]) - len(v))]
                del v[largo[n]:]


_motor: Optional[Motor] = None


def motor() -> Motor:
    global _motor
    if _motor is None:
        _motor = Motor()
    return _motor
