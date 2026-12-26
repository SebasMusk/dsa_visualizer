"""galeria.py — la galería del club: todas las soluciones de corpus/, ya dibujadas, en una web estática.

    python3 galeria.py             la deja en _sitio/   (GitHub Actions la publica en cada cambio)

En la página no se ejecuta ningún programa: solo se enseñan las trazas, que ya están hechas.
"""
from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List

import arranque
import contribuir
from charla import JuezMal
from js_renderer import WEB, archivos_js
from traza import FaltaEntrada, NoCompila

SITIO = Path(__file__).resolve().parent / "_sitio"
NOMBRES = {"lista": "Lista", "barras": "Barras", "texto": "Texto", "cola": "Cola", "pila": "Pila", "prioridad": "Cola de prioridad", "mapa": "Mapa", "tabla": "Tabla",
           "rejilla": "Rejilla", "grafo": "Grafo", "arbol": "Árbol binario", "bosque": "DSU", "fenwick": "Fenwick", "segmentos": "Árbol de segmentos",
           "monticulo": "Montículo", "trie": "Trie", "aristas": "Lista de aristas", "matriz": "Matriz de adyacencia", "bipartito": "Emparejamiento",
           "funcional": "Grafo funcional", "cubetas": "Tabla hash", "puntos": "Geometría", "intervalos": "Intervalos", "rectas": "Rectas", "nodos": "Punteros"}


def etiquetas(t: Dict[str, Any], f: contribuir.Ficha) -> List[str]:
    """Por qué se puede filtrar. Una lista a secas no dice nada, salvo que no haya otra cosa."""
    e = [v.dibujo for v in f.vistas.values() if v.dibujo != "oculta"]
    if any(p.get("nodos") for p in t["pasos"]):
        e.insert(0, "nodos")
    if any(all(t["variables"].get(x, {}).get("tipo") == "list" for x in par) and any("salta" in t["variables"][x].get("senales", ()) for x in par)
           for par in (("izq", "der"), ("left", "right"), ("lc", "rc"), ("l", "r"))):
        e.insert(0, "arbol")                                 # el visor junta las dos listas en un árbol binario
    propias = [x for x in dict.fromkeys(e) if x not in ("lista", "texto")]
    return propias or list(dict.fromkeys(e))[:1]


def construye(destino: Path = SITIO, artefacto: bool = False) -> int:
    """Crea la web y devuelve cuántos ejercicios tiene: uno por tarjeta, aunque esté en los dos lenguajes. Los que fallan se saltan y se avisa."""
    if destino.exists():
        shutil.rmtree(destino)
    (destino / "datos").mkdir(parents=True)
    indice, trazas, consejero, ruta = [], {}, contribuir.consejero(), contribuir.ruta()
    fichas = contribuir.todas()
    grupo = {f.archivo: f.grupo for f in fichas}
    primeros = {grupo.get(archivo): i for i, archivo in enumerate(a for t in ruta.values() for a, _ in t["ejercicios"])}
    for f in sorted(fichas, key=lambda f: (f.orden[0], primeros.get(f.grupo, len(primeros)), f.orden, f.lenguaje)):       # los de docs/ruta.md, delante
        try:
            t = contribuir.ejecuta(f, consejero)
        except (NoCompila, FaltaEntrada, JuezMal) as e:
            print(f"  se salta {f.archivo}: {e}", file=sys.stderr)
            continue
        for n, v in f.vistas.items():                        # en la galería manda lo que dijo quien la envió
            t["variables"].setdefault(n, {})["vista"] = v.dibujo
        clave = f.archivo.replace(".", "-")
        trazas.setdefault(f"{f.tema}-{f.lenguaje}", {})[clave] = t
        indice.append({"id": clave, "archivo": f.archivo, "grupo": f.grupo, "titulo": f.titulo, "original": f.original, "autor": f.autor, "problema": f.problema, "tema": f.tema, "nivel": f.nivel, "lenguaje": f.lenguaje, "idea": f.idea,
                       "pasos": len(t["pasos"]), "etiquetas": etiquetas(t, f)})
    datos = {"repo": contribuir.REPO, "nombres": NOMBRES, "temas": list(contribuir.TEMAS.items()), "niveles": contribuir.NIVELES, "saber": {t: r["texto"] for t, r in ruta.items()}, "soluciones": indice}
    for cual, suyas in trazas.items():                       # un archivo por tema y lenguaje: al ir bajando por la página no hace falta pedir cada miniatura
        (destino / "datos" / f"{cual}.json").write_text(json.dumps(suyas, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (destino / "datos" / "indice.json").write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for f in (*archivos_js(), WEB / "visor.css", WEB / "galeria.css", WEB / "galeria.js", WEB / "logo.svg"):
        shutil.copy(f, destino / f.name)
    pagina = (WEB / "galeria.html").read_text(encoding="utf-8").replace("{{REPO}}", html.escape(contribuir.REPO))
    pagina = pagina.replace("{{GUIONES}}", "".join(f'<script src="{f.name}"></script>\n' for f in archivos_js()))
    if artefacto:                                            # solo el contenido: quien la aloja pone el resto
        cabeza, cuerpo = pagina.split("<!--cabeza-->")[1], pagina.split("<!--cuerpo-->")[1]
        pagina = cabeza + cuerpo
    (destino / "index.html").write_text(pagina, encoding="utf-8")
    (destino / ".nojekyll").write_text("")
    return len({s["grupo"] for s in indice})


if __name__ == "__main__":
    arranque.prepara()
    print(f"{construye(artefacto='--artefacto' in sys.argv)} ejercicios en {SITIO}")
