"""charla.py — problemas interactivos: el programa pregunta y un juez le contesta.

El juez es otro programa, de Python. Lo que escribe el programa él lo lee con input(), y lo que él escribe con print() es lo que
el programa lee. En `entrada` tiene lo que solo sabe él, como el número escondido, y lo que está mal lo dice con un assert:

    escondido = int(entrada)
    for _ in range(35):
        que, x = input().split()
        if que == "!":
            assert int(x) == escondido, "no era ese número"
            break
        print("YES" if escondido > int(x) else "NO")
    else:
        assert False, "demasiadas preguntas"

Los dos corren a la vez, cada uno por su lado, y el que lee espera a que el otro escriba. Si se quedan esperando los dos, se para.
"""
from __future__ import annotations

import io
import os
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

SILENCIO = 1.0               # segundos que espera el juez a que un programa de C++ le diga algo
PARADO = 100                 # con lo que acaba un programa de C++ al que han parado las sondas (viz.cpp)
ACABADO = "el programa ha acabado, y aún esperaba que dijera algo"


class JuezMal(Exception):
    """El juez no es un programa que se pueda ejecutar."""


class Silencio(BaseException):
    """Lo que recibe un programa de Python que se queda esperando cuando ya nadie le va a contestar."""


class _Entrada(io.TextIOBase):
    """Lo que hace de sys.stdin para uno de los dos: `linea` espera la siguiente, o da "" si ya no va a haber más."""

    def __init__(self, linea: Callable[[], str]) -> None:
        self.linea, self.buffer = linea, _EnBytes(self)

    def readable(self) -> bool:
        return True

    def readline(self, size: int = -1) -> str:               # type: ignore[override]
        return self.linea()

    def read(self, size: Optional[int] = -1) -> str:
        return "".join(iter(self.linea, ""))


class _EnBytes(io.RawIOBase):
    def __init__(self, texto: _Entrada) -> None:
        self.texto = texto

    def readable(self) -> bool:
        return True

    def readline(self, size: Optional[int] = -1) -> bytes:   # type: ignore[override]
        return self.texto.readline().encode()

    def read(self, size: int = -1) -> bytes:                 # type: ignore[override]
        return self.texto.read().encode()


class _Salida(io.StringIO):
    """Lo que hace de sys.stdout: guarda lo que se escribe y, al vaciarla, se lo pasa al otro. `sola`: se vacía sin que se lo pidan."""
    overflowed = False

    def __init__(self, pasa: Callable[[str], None], sola: bool = False) -> None:
        super().__init__()
        self.pasa, self.sola, self.queda = pasa, sola, ""

    def write(self, s: str) -> int:
        n = super().write(s)
        self.queda += s
        if self.sola:
            self.flush()
        return n

    def flush(self) -> None:
        s, self.queda = self.queda, ""
        self.pasa(s)


class _Tubo:
    """De un programa de Python al otro. Los dos comparten el cerrojo: así se ve si están esperando a la vez."""

    def __init__(self, cerrojo: threading.Condition) -> None:
        self.cerrojo, self.texto, self.van, self.cerrado, self.esperan = cerrojo, "", 0, False, False
        self.otro: "_Tubo" = self
        self.callados = False

    def escribe(self, s: str) -> None:
        with self.cerrojo:
            self.texto += s
            if "\n" in s:
                self.esperan = False
                self.cerrojo.notify_all()

    def cierra(self) -> None:
        with self.cerrojo:
            self.cerrado, self.esperan = True, False
            self.cerrojo.notify_all()

    def linea(self) -> str:
        with self.cerrojo:
            while True:
                i = self.texto.find("\n", self.van)
                if i >= 0 or self.cerrado:
                    i = i + 1 or len(self.texto)
                    s, self.van = self.texto[self.van:i], i
                    return s
                if self.otro.esperan:                        # nadie va a decir nada
                    self.callados = self.otro.callados = self.cerrado = self.otro.cerrado = True
                    self.otro.esperan = False
                    self.cerrojo.notify_all()
                    continue
                self.esperan = True
                self.cerrojo.wait()


class Charla:
    """Una vez que se ejecuta un programa con su juez."""

    def __init__(self, juez: str, entrada: str, limite: float) -> None:
        self.juez, self.dato, self.limite = juez.replace("\r\n", "\n"), entrada, limite
        self.dice: List[List[Any]] = []                      # [cuánto llevaba escrito el programa, lo que le contesta]
        self.mal: Optional[str] = None                       # qué dice el juez que está mal
        self.callados = False                                # se han quedado esperando los dos
        self.oido, self.leido = "", 0                        # lo último que ha leído el juez, y cuánto lleva
        self.silencio = SILENCIO
        self.hilo: Optional[threading.Thread] = None
        self.sin_sitio = False                               # no ha habido memoria ni para poner en marcha al juez
        try:
            compile(self.juez, "<juez>", "exec")
        except SyntaxError as e:
            raise JuezMal(f"El juez no se puede ejecutar. Línea {e.lineno}: {e.msg}") from None

    # ── el juez ───────────────────────────────────────────────────────────────
    def _juzga(self, linea: Callable[[], str], contesta: Callable[[str], None], cuanto: Callable[[], int], acaba: Callable[[], None]) -> None:
        from instrumentor import CodeInstrumentor
        from tracker import StateTracker
        a_medias = [""]

        def oye() -> str:
            s = linea()
            self.oido, self.leido = s.strip() or self.oido, self.leido + len(s)
            return s

        def dice(s: str) -> None:
            *enteras, a_medias[0] = (a_medias[0] + s).split("\n")
            if enteras:
                texto = "\n".join(enteras) + "\n"
                self.dice.append([cuanto(), texto])
                contesta(texto)
        try:                                                 # Un poco más que el programa: si no acaba ninguno de los dos, el que tarda es él.
            r = CodeInstrumentor(StateTracker(), timeout_seconds=self.limite + .5).run_plain(self.juez, streams=(_Entrada(oye), _Salida(dice, sola=True)), names={"entrada": self.dato})
            self.mal = self._que_le_parece(r["error"])
        except MemoryError:
            self.sin_sitio = True
        finally:                                             # pase lo que pase, que el programa no se quede esperando
            acaba()

    def _que_le_parece(self, e: Optional[dict]) -> Optional[str]:
        if not e or self.callados:
            return None
        if e["type"] == "AssertionError":
            return e["msg"] or "no está bien"
        if e["type"] == "EOFError":
            return ACABADO
        if e["type"] == "TimeoutError":
            return "el juez tarda demasiado"
        return f"no entiende «{self.oido[:60]}» (línea {e['line']} del juez, {e['type']}: {e['msg']})"

    def apunta(self, t: Dict[str, Any], lenguaje: str) -> Dict[str, Any]:
        """Deja en t["juez"] lo que se han dicho y qué le ha parecido, y en t["error"] solo lo que es cosa del programa."""
        self.acaba()
        if self.sin_sitio:
            raise MemoryError
        bruto, e, mal = t["salida"].encode(), t["error"], self.mal
        self.dice = [[len(bruto[:n].decode(errors="ignore")) if lenguaje == "cpp" else n, s] for n, s in self.dice]
        if mal in (None, ACABADO) and (self.callados or e and e["tipo"] == "espera"):
            mal, e = None, {"tipo": "espera", "linea": (e or {}).get("linea", 0), "mensaje": "El programa espera una respuesta y el juez espera otra pregunta" if len(t["salida"]) <= self.leido else
                            "Al juez no le ha llegado lo último: después de escribir hay que vaciar la salida, con " + ("endl o cout.flush()" if lenguaje == "cpp" else "print(…, flush=True)")}
        elif mal == ACABADO:
            mal = None if e else mal                         # si se ha roto, es por eso
        elif mal:                                            # hasta donde ha llegado el juez: lo demás lo ha hecho ya sin nadie que le conteste
            e, corte = None, next((k for k, p in enumerate(t.get("pasos", [])) if p["salida"] > self.leido), 0)
            t["salida"] = t["salida"][:self.leido]
            if corte:
                t["pasos"][corte:] = [{"linea": t["pasos"][corte - 1]["linea"], "salida": self.leido, "fin": True}]
        elif not e and t["salida"][self.leido:].strip():
            mal = f"ya había acabado, y el programa sigue: «{' '.join(t['salida'][self.leido:].split())[:60]}»"
        t["error"], t["juez"] = e, {"dice": self.dice, "mal": mal}
        if t.get("pasos"):
            fin = t["pasos"][-1]
            fin.pop("error", None)
            fin.update({"error": e["mensaje"], "linea": e["linea"]} if e else {})
        return t

    def otra_vez(self, silencio: float = SILENCIO) -> None:
        """Desde el principio: el programa se va a volver a ejecutar."""
        self.acaba()
        self.__init__(self.juez, self.dato, self.limite)      # type: ignore[misc]
        self.silencio = silencio

    def _empieza(self, *como: Any) -> None:
        self.hilo = threading.Thread(target=self._juzga, args=como, daemon=True)
        self.hilo.start()

    # ── el programa ───────────────────────────────────────────────────────────
    def con_python(self) -> Any:
        """Lo que hace de entrada y de salida de un programa de Python. Al acabar él, hay que llamar a acaba()."""
        cerrojo = threading.Condition()
        a, b = self.tubos = _Tubo(cerrojo), _Tubo(cerrojo)   # a: del programa al juez; b: del juez al programa
        a.otro, b.otro = b, a
        self.sale = _Salida(a.escribe)
        self._empieza(a.linea, b.escribe, self.sale.tell, b.cierra)

        def linea() -> str:
            s = b.linea()
            if b.callados and not s:
                raise Silencio
            return s
        return _Entrada(linea), self.sale

    def acaba(self) -> None:
        if hasattr(self, "tubos"):
            self.callados = self.callados or self.tubos[0].callados
            if not self.callados:
                self.sale.flush()                            # al acabar se vacía sola
            self.tubos[0].cierra()
        if self.hilo:
            self.hilo.join(self.limite + 1)

    def con_proceso(self, p: subprocess.Popen, sale: Path, despierta: Callable[[], None]) -> None:
        """Un programa de C++, que ya está en marcha y va escribiendo en el archivo `sale`. `despierta` le pide que lo deje y diga dónde está."""
        f, queda = open(sale, "rb"), [b""]

        def linea() -> str:
            t0 = time.monotonic()
            while True:
                vive = p.poll() is None                      # antes de leer: lo último puede escribirlo justo al acabar
                if p.returncode == PARADO:                   # y lo que tuviera a medias, no cuenta
                    return ""
                queda[0] += f.read()
                i = queda[0].find(b"\n") + 1
                if i or not vive:
                    s, queda[0] = queda[0][:i or None], queda[0][i:] if i else b""
                    return s.decode(errors="replace")
                quieto = time.monotonic() - t0
                if quieto > min(self.silencio, self.limite):
                    despierta()                              # que lo deje y diga dónde se ha quedado, y si es que espera algo
                    try:
                        p.wait(1)
                        return ""
                    except subprocess.TimeoutExpired:        # no le habían dejado trabajar, y sigue: ver suena, en viz.cpp
                        t0 = time.monotonic()
                        continue
                if quieto > .0005:
                    time.sleep(.0003)

        def contesta(s: str) -> None:
            try:
                p.stdin.write(s.encode())
                p.stdin.flush()
            except (OSError, ValueError):                    # ya ha acabado
                pass

        def acaba() -> None:
            f.close()
            try:
                p.stdin.close()
            except OSError:
                pass
            if self.mal and p.poll() is None:                # ya no hay nada que hacer
                despierta()
        self._empieza(linea, contesta, lambda: os.stat(sale).st_size, acaba)
