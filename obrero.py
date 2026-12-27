"""obrero.py — un proceso aparte que traza programas. Lo arranca app.py, uno por lenguaje.

Si el programa que se dibuja se cuelga, llena la memoria o tumba el proceso, solo cae este
obrero: el editor lo cambia por otro. Habla por líneas: un trabajo en JSON por la entrada,
su resultado en JSON por la salida.

    {"codigo": …, "entrada": …, "limite": 0.3, "vivo": true}  →  {"traza": {…}} | {"no_compila": {…}} | {"fallo": "…"}

Con "casos": ["…", …], otras entradas, la respuesta lleva también "casos": [{"salida": …, "error": …}, …].
Con "prueba": [["entrada", "salida que se espera"], …] no se dibuja nada: {"falla": el primero que va mal, o null}. "problema" dice cuál es, por
si admite varias respuestas.
Con "salidas": ["entrada", …], tampoco: {"salidas": [{"salida": …, "error": …}, …]}, aunque pueden no estar todas (ver traza.salidas). "semilla"
es la de los números al azar: con la misma salen los mismos.
Con "juez": "código", el programa es interactivo y ese le contesta (ver charla.py). Si no se puede ejecutar: {"juez_mal": "…"}.
Con "corre": "entrada", lo que escribe un programa de Python sin mirar lo que hace, que es mucho más rápido. Y con "mide": "entrada", solo cuánto tarda.
Con "retoca": [["entrada", "salida que se espera"], …], en qué línea está el fallo, probando cambios pequeños: {"linea": …} (ver retoques/). Va por
tandas: para seguir, otra vez con "desde".
Con "reconoce": [["entrada", "salida que se espera"], …] no hay programa: dice a qué ejercicios les van bien esos casos (ver reconoce.py).
"""
from __future__ import annotations

import signal

signal.signal(signal.SIGINT, lambda *_: None)                # Ctrl+C llega a todos los procesos de la terminal, y a este lo para app.py. Lo primero: los demás import tardan

import json
import os
import random
import sys
import traceback
import warnings


def main(lenguaje: str) -> None:
    sale = os.fdopen(os.dup(1), "w", encoding="utf-8")       # lo que imprima cualquier otro va al error estándar
    os.dup2(2, 1)
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    except (ImportError, ValueError, OSError):               # macOS no lo admite: queda el límite de tiempo
        pass
    warnings.simplefilter("ignore")                          # «invalid escape sequence…»: son del programa que se dibuja, y en la terminal solo asustan
    from instrumentor import _Timeout
    protesta = sys.unraisablehook
    sys.unraisablehook = lambda u: None if u.exc_type is _Timeout else protesta(u)      # si se le para justo cuando estaba acabando, no hay nada que contar en la terminal
    from charla import JuezMal
    from contribuir import CORPUS, consejero
    from leetcode import FaltaEntrada
    from reconoce import por_casos
    from traza import NoCompila, corre, mide, primer_fallo, prueba, salidas, trazar

    def version() -> float:
        return max((p.stat().st_mtime for p in [CORPUS, *CORPUS.glob("*")] if p.exists()), default=0.0)

    def di(d: dict) -> None:
        sale.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
        sale.flush()

    visto, consejos = version(), consejero()
    if lenguaje == "cpp":
        try:                                                 # calienta: cabeceras precompiladas y analizador
            trazar("cpp", "#include <bits/stdc++.h>\nusing namespace std;\nint main() { vector<int> v(1); }\n")
        except ImportError:                                  # el resto de la app, Python incluido, no necesita instalar nada
            di({"fallo": "Para C++ falta un paquete: pip install -r requirements.txt"})
            return
        except Exception as e:
            di({"fallo": str(e)})
            return
    di({"listo": lenguaje})
    for linea in sys.stdin:
        t = json.loads(linea)
        try:
            if version() != visto:                           # alguien ha contribuido: se vuelve a aprender
                visto, consejos = version(), consejero()
            limite, casos, juez = t.get("limite", 3.0), t.get("casos") or [], t.get("juez") or ""
            if "prueba" in t:
                di({"falla": primer_fallo(lenguaje, t["codigo"], t["prueba"], limite, t.get("problema", ""), juez)})
                continue
            if "mide" in t:
                di({"mide": mide(lenguaje, t["codigo"], t["mide"], limite)})
                continue
            if "retoca" in t:
                from retoques import busca
                di({"linea": busca(lenguaje, t["codigo"], t["retoca"], t.get("problema", ""), t.get("desde", 0), 2.0 if t.get("desde") else 1.0, t.get("uno", False))})      # la primera tanda, más corta: que se vea que va
                continue
            if "reconoce" in t:
                di(por_casos(t["reconoce"]))
                continue
            if "corre" in t:
                random.seed(t.get("semilla", 0))
                di({"salidas": [corre(t["codigo"], t["corre"], limite)]})
                continue
            if "salidas" in t:
                random.seed(t.get("semilla", 0))
                di({"salidas": salidas(lenguaje, t["codigo"], t["salidas"], limite, fallos=t.get("fallos", 0), juez=juez)})
                continue
            r: dict = {"traza": trazar(lenguaje, t["codigo"], t.get("entrada", ""), limite=limite, a_medias=bool(t.get("vivo")), juez=juez, consejero=consejos)}
            if casos:
                r["casos"] = prueba(lenguaje, t["codigo"], casos, limite, juez)
            di(r)
        except NoCompila as e:
            di({"no_compila": {"linea": e.linea, "mensaje": e.mensaje, "original": e.original}})
        except FaltaEntrada as e:
            di({"falta": str(e)})
        except JuezMal as e:
            di({"juez_mal": str(e)})
        except MemoryError:                                  # puede que lo tenga ocupado algo de antes: que lo haga otro, recién arrancado
            di({"lleno": True})
        except Exception:
            di({"fallo": traceback.format_exc()[-1500:]})


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except BrokenPipeError:                                  # el visualizador se ha cerrado mientras tanto
        os._exit(0)
