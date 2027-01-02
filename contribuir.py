"""contribuir.py — las soluciones del club, una por archivo, en corpus/.

Cada archivo es el programa tal cual, con una ficha en un comentario al principio:

    /* ---
    titulo: Grupos de amigos
    problema: https://codeforces.com/problemset/problem/1167/C
    original: News Distribution
    tema: conexion
    nivel: 1
    autor: SebasMusk
    vistas:
      uf.e: bosque     # clase:UF 1d comprime list raiz_negativa salta
    entrada: |
      7 5
      …
    salida: |
      4 4 1 4 4 2 2
    --- */

`original` es cómo se llama el problema en su página, si el título es otro: también se busca por ahí.
Si es interactivo lleva también `juez: |`, el programa de Python que le contesta (ver charla.py), y `entrada` es lo que solo sabe él.
`vistas` es lo que enseña al visualizador: qué dibujo tiene cada variable (lo revisa quien
contribuye) y, detrás de la almohadilla, las señales que había en el código (lo escribe la app).

    python3 contribuir.py                    comprueba todo el corpus
    python3 contribuir.py corpus/x.cpp       comprueba un archivo
    python3 contribuir.py --arregla x.cpp    le escribe la salida, las vistas que falten y las señales
    python3 contribuir.py --animaciones=ver.html corpus/x.cpp    y deja ahí cómo se ven, para abrirlo en un navegador
"""
from __future__ import annotations

import json
import re
import sys
import textwrap
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
from urllib.parse import quote

import arranque
from charla import JuezMal
from js_renderer import html_de_trazas
from traza import LENGUAJES, FaltaEntrada, NoCompila, primer_fallo, trazar
from vistas.aprender import Consejero, Ejemplo
from vistas.reglas import DIBUJOS

REPO = "SebasMusk/dsa_visualizer"
CORPUS = Path(__file__).resolve().parent / "corpus"
RUTA = Path(__file__).resolve().parent / "docs" / "ruta.md"
CASOS = Path(__file__).resolve().parent / "casos"
MARCAS = {"cpp": ("/* ---", "--- */"), "python": ('"""---', '---"""')}
CLAVES = ("titulo", "problema", "original", "tema", "nivel", "autor", "vistas", "juez", "entrada", "salida")
# El temario, en el orden en que se suele aprender. Es el del libro de CSES, con algunos capítulos juntos.
TEMAS = {"pasos": "Primeros pasos", "ordenar": "Ordenar y buscar", "estructuras": "Estructuras de datos", "completa": "Búsqueda completa y vuelta atrás", "voraces": "Voraces",
         "dp": "Programación dinámica", "rangos": "Consultas por rangos", "bits": "Bits", "grafos": "Recorrer grafos", "caminos": "Caminos mínimos",
         "dirigidos": "Grafos dirigidos", "conexion": "Conectividad y árboles de expansión", "flujos": "Circuitos, flujos y emparejamientos", "arboles": "Árboles",
         "numeros": "Teoría de números", "combinatoria": "Combinatoria, probabilidad y juegos", "cadenas": "Cadenas", "geometria": "Geometría"}
NIVELES = {1: "Para empezar", 2: "Intermedio", 3: "Avanzado"}
MAX_CODIGO, MAX_ENTRADA, MAX_URL = 30_000, 5_000, 7_500
ENLACES = [(r"codeforces\.com/(?:problemset/problem|contest|gym)/(\d+)/(?:problem/)?(\w+)", "cf-{0}{1}"), (r"cses\.fi/problemset/\w+/(\d+)", "cses-{0}"),
          (r"atcoder\.jp/contests/\w+/tasks/(\w+)", "at-{0}"), (r"kattis\.com/(?:\w+/)*problems/(\w+)", "kattis-{0}"), (r"leetcode\.com/problems/([\w-]+)", "lc-{0}"),
          (r"aceptaelreto\.com/.*id=(\d+)", "aer-{0}"), (r"spoj\.com/problems/(\w+)", "spoj-{0}"), (r"usaco\.org/.*cpid=(\d+)", "usaco-{0}")]


class FichaMal(ValueError):
    """El archivo no tiene una ficha que se pueda leer."""


@dataclass
class Vista:
    dibujo: str
    senales: Tuple[str, ...] = ()
    clase: str = ""


@dataclass
class Ficha:
    lenguaje: str
    codigo: str
    titulo: str = ""
    problema: str = ""
    autor: str = ""
    entrada: str = ""
    salida: str = ""
    vistas: Dict[str, Vista] = field(default_factory=dict)
    archivo: str = ""
    tema: str = ""
    nivel: int = 2
    original: str = ""               # cómo se llama el problema donde está, si no es como el título
    juez: str = ""                   # el que contesta al programa, si es interactivo

    @property
    def orden(self) -> Tuple[int, int, str]:
        """El del temario: por tema, y dentro, de lo más fácil a lo más difícil."""
        return (list(TEMAS).index(self.tema) if self.tema in TEMAS else len(TEMAS), self.nivel, _llano(self.titulo))

    @property
    def base(self) -> str:
        """Cómo se llama el problema: juez y número si se reconoce el enlace, y si no, el título."""
        return next((f.format(*(g.lower() for g in m.groups())) for p, f in ENLACES for m in [re.search(p, self.problema)] if m), "") or _llano(self.titulo) or "solucion"

    @property
    def nombre(self) -> str:
        """El del archivo."""
        return f"{self.base}-{_llano(self.autor) or 'anonimo'}{LENGUAJES[self.lenguaje]}"

    @property
    def grupo(self) -> str:
        """El ejercicio: el mismo problema, resuelto por la misma persona de la misma manera. Puede estar en los dos lenguajes."""
        return "/".join((self.base, _llano(self.titulo), _llano(self.autor)))

    @property
    def idea(self) -> str:
        """Cómo se resuelve: lo que dice el comentario con el que empieza el programa."""
        m = re.match(r"\s*(/\*.*?\*/|(?:[ \t]*//.*\n)+)" if self.lenguaje == "cpp" else r"\s*((?:[ \t]*#.*\n)+)", self.codigo, re.S if self.codigo.lstrip().startswith("/*") else 0)
        return " ".join(" ".join(re.sub(r"^\s*(//+|#+|/?\*+/?)|\*/$", "", x) for x in m.group(1).split("\n")).split()) if m else ""


def _llano(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]


def ruta() -> Dict[str, Dict[str, Any]]:
    """docs/ruta.md, por temas: lo que hay que saber, los capítulos del libro y por qué ejercicios empezar, cada uno con lo que enseña."""
    clave, res = {nombre: tema for tema, nombre in TEMAS.items()}, {}
    for trozo in RUTA.read_text(encoding="utf-8").split("\n## ")[1:] if RUTA.exists() else []:
        nombre, _, resto = trozo.partition("\n")
        texto, _, pasos = resto.partition("\nEn el libro: ")
        if nombre.strip() in clave:
            res[clave[nombre.strip()]] = {"texto": [" ".join(p.split()) for p in texto.split("\n\n") if p.strip()], "libro": pasos.split("\n")[0].rstrip("."),
                                          "ejercicios": re.findall(r"^\d+\. \[[^\]]*\]\(\.\./corpus/([^)]+)\)\. (.+)$", pasos, re.M)}
    return res


# ── Leer y escribir ───────────────────────────────────────────────────────────
def escribe(f: Ficha) -> str:
    ini, fin = MARCAS[f.lenguaje]
    bloque = lambda t: "".join(f"  {x}".rstrip() + "\n" for x in t.rstrip("\n").split("\n"))      # noqa: E731
    s = f"{ini}\ntitulo: {f.titulo}\n"
    if f.problema:
        s += f"problema: {f.problema}\n"
    if f.original:
        s += f"original: {f.original}\n"
    s += f"tema: {f.tema}\nnivel: {f.nivel}\nautor: {f.autor}\nvistas:\n"
    for n, v in f.vistas.items():
        nota = " ".join(([f"clase:{v.clase}"] if v.clase else []) + list(v.senales))
        s += f"  {n}: {v.dibujo}" + (f"  # {nota}" if nota else "") + "\n"
    if f.juez.strip():
        s += f"juez: |\n{bloque(f.juez)}"
    s += f"entrada: |\n{bloque(f.entrada)}salida: |\n{bloque(f.salida)}{fin}\n"
    return s + f.codigo.strip("\n") + "\n"


def lee(texto: str, archivo: str = "") -> Ficha:
    lenguaje = next((k for k, ext in LENGUAJES.items() if archivo.endswith(ext)), None) or ("cpp" if texto.lstrip().startswith("/*") else "python")
    ini, fin = MARCAS[lenguaje]
    lineas = texto.replace("\r\n", "\n").split("\n")
    if lineas[0].strip() != ini or fin not in (x.strip() for x in lineas):
        raise FichaMal(f"falta la ficha: el archivo tiene que empezar por «{ini}» y cerrarla con «{fin}»")
    corte = next(i for i, x in enumerate(lineas) if x.strip() == fin)
    f = Ficha(lenguaje, "\n".join(lineas[corte + 1:]).strip("\n") + "\n", archivo=archivo)
    i = 1
    while i < corte:
        m = re.fullmatch(r"(\w+):\s*(.*)", lineas[i])
        if not lineas[i].strip():
            i += 1
            continue
        if not m or m.group(1) not in CLAVES:
            raise FichaMal(f"línea {i + 1} de la ficha: «{lineas[i].strip()[:40]}». Solo puede haber: {', '.join(CLAVES)}")
        clave, valor = m.groups()
        i += 1
        dentro: List[str] = []
        while i < corte and (lineas[i].startswith("  ") or not lineas[i].strip()) and (clave == "vistas" or valor == "|"):
            dentro.append(lineas[i][2:])
            i += 1
        if clave == "vistas":
            for x in filter(str.strip, dentro):
                v = re.fullmatch(r"([^:\s]+):\s*(\w+)\s*(?:#\s*(.*))?", x.strip())
                if not v:
                    raise FichaMal(f"vista mal escrita: «{x.strip()}». Es «variable: dibujo»")
                nota = (v.group(3) or "").split()
                f.vistas[v.group(1)] = Vista(v.group(2), tuple(s for s in nota if not s.startswith("clase:")), next((s[6:] for s in nota if s.startswith("clase:")), ""))
        elif clave in ("entrada", "salida", "juez"):
            setattr(f, clave, "\n".join(dentro).rstrip("\n") + "\n" if valor == "|" else valor + "\n")
        elif clave == "nivel":
            f.nivel = int(valor) if valor.strip().isdigit() else 0
        else:
            setattr(f, clave, valor.strip())
    return f


# ── Comprobar ─────────────────────────────────────────────────────────────────
def repasa(f: Ficha) -> List[str]:
    """Lo que se ve sin ejecutar nada."""
    mal = []
    if not f.titulo:
        mal.append("falta el título")
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}", f.autor):
        mal.append("falta tu usuario de GitHub en «autor»")
    if f.tema not in TEMAS:
        mal.append(f"el tema tiene que ser uno de estos: {', '.join(TEMAS)}" if f.tema else "falta elegir el tema")
    if f.nivel not in NIVELES:
        mal.append("el nivel tiene que ser 1, 2 o 3")
    if f.problema and not re.fullmatch(r"https://[\w.-]+/[^\s\"'<>]*", f.problema):
        mal.append("el enlace del problema tiene que empezar por https://")
    if len(f.codigo) > MAX_CODIGO:
        mal.append(f"el código pasa de {MAX_CODIGO // 1000} KB")
    if len(f.entrada) > MAX_ENTRADA:
        mal.append(f"la entrada pasa de {MAX_ENTRADA // 1000} KB: pon un caso pequeño, que se vea bien")
    fin = MARCAS[f.lenguaje][1].strip("- ")
    if any(fin in x for x in (f.titulo, f.original, f.juez, f.entrada, f.salida)):
        mal.append(f"el título, el juez, la entrada y la salida no pueden contener {fin}")
    for n, v in f.vistas.items():
        if v.dibujo not in DIBUJOS:
            mal.append(f"no hay ningún dibujo que se llame «{v.dibujo}» ({n})")
    return mal


def ejecuta(f: Ficha, consejero: Optional[Consejero] = None) -> Dict[str, Any]:
    return trazar(f.lenguaje, f.codigo, f.entrada, juez=f.juez, consejero=consejero)


def comprueba(f: Ficha, traza: Optional[Dict[str, Any]] = None, casos: Sequence[Sequence[str]] = ()) -> List[str]:
    """Todo: la ficha está bien, el programa compila, acaba sin errores, da la salida que dice y acierta los `casos` que haya de ese problema."""
    mal = repasa(f)
    if mal:
        return mal
    try:
        t = traza or ejecuta(f)
    except NoCompila as e:
        return [f"no compila: {e}"]
    except (FaltaEntrada, JuezMal) as e:
        return [str(e)]
    if t["error"]:
        return [f"falla al ejecutarse, línea {t['error']['linea']}: {t['error']['mensaje']}"]
    if t["truncada"]:
        mal.append("da demasiados pasos: pon una entrada más pequeña")
    if t.get("juez", {}).get("mal"):
        mal.append(f"al juez no le vale: {t['juez']['mal']}")
    if t["salida"].split() != f.salida.split():
        mal.append(f"la salida no coincide: la ficha dice «{' '.join(f.salida.split())[:60]}» y el programa da «{' '.join(t['salida'].split())[:60]}»")
    vistas = {n: d for n, d in t["variables"].items() if d.get("senales") and not (_aparte(d) and n not in f.vistas)}
    for n in f.vistas:
        if n not in vistas:
            mal.append(f"el programa no tiene ninguna estructura que se llame «{n}»")
    for n, d in vistas.items():
        if n not in f.vistas:
            mal.append(f"falta decir cómo se ve «{n}»")
        elif sorted(f.vistas[n].senales) != d["senales"] or f.vistas[n].clase != d.get("clase", ""):
            mal.append(f"las señales de «{n}» no están al día")
    if any(x.startswith(("falta decir", "las señales")) for x in mal):
        mal.append(f"se arregla solo con: python3 contribuir.py --arregla {f.archivo or 'archivo'}")
    falla = primer_fallo(f.lenguaje, f.codigo, casos, 3.0, f.base, f.juez) if casos else None
    return [*mal, *([cuenta_fallo(falla)] if falla else [])]


def cuenta_fallo(r: Dict[str, Any]) -> str:
    corto = lambda s: " ".join(s.split())[:80] or "nada"      # noqa: E731
    if r.get("juez") and not r["error"]:
        return f"con la entrada «{corto(r['entrada'])}», el juez dice: {r['juez']['mal']}"
    return f"con la entrada «{corto(r['entrada'])}» " + (f"falla: {r['error']['mensaje']}" if r["error"] else f"da «{corto(r['salida'])}», " + (f"y no vale: {r['pega']}" if r.get("pega") else f"y se espera «{corto(r['esperada'])}»"))


def _aparte(d: Dict[str, Any]) -> bool:
    """No se dibuja porque ya se ve en otro sitio, como la izq y la der de un árbol: no es que alguien haya decidido esconderla."""
    return d.get("vista") == "oculta" and d.get("por") in ("junta", "sin usar")


def rellena(f: Ficha, traza: Dict[str, Any]) -> None:
    """Pone la salida real, las señales de cada variable y un dibujo a las que no lo tengan."""
    from vistas.aprender import con_reglas
    f.salida = traza["salida"]
    nuevas = {}
    for n, d in traza["variables"].items():
        if d.get("senales"):
            ya = f.vistas.get(n)
            if _aparte(d) and (not ya or ya.dibujo == "oculta"):
                continue
            nuevas[n] = Vista(ya.dibujo if ya else d.get("vista") or con_reglas(n, d["senales"]), tuple(d["senales"]), d.get("clase", ""))
    f.vistas = nuevas


# ── El corpus entero ──────────────────────────────────────────────────────────
def archivos() -> List[Path]:
    return sorted(p for ext in LENGUAJES.values() for p in CORPUS.glob(f"*{ext}"))


def todas() -> List[Ficha]:
    res = []
    for p in archivos():
        try:
            res.append(lee(p.read_text(encoding="utf-8"), p.name))
        except FichaMal:
            pass                                     # lo cuenta la comprobación; la app sigue con el resto
    return res


def casos(fichas: Optional[Iterable[Ficha]] = None) -> Dict[str, List[List[str]]]:
    """Con qué se prueba una solución: [[entrada, salida que se espera], …], de la entrada más corta a la más larga. Se buscan por el archivo
    del corpus o por el enlace del problema: los de un problema valen para todas las soluciones que haya de él."""
    res: Dict[str, List[List[str]]] = {}
    for p in sorted(CASOS.glob("*.json")):
        res.update(json.loads(p.read_text(encoding="utf-8")))
    fichas = list(todas() if fichas is None else fichas)
    res.update({f.problema: res[f.archivo] for f in fichas if f.problema and f.archivo in res})
    suyos = {f.problema or f.base: res.get(f.problema) or res[f.archivo] for f in fichas if f.problema in res or f.archivo in res}
    suyos.update({f.grupo: res[f.archivo] for f in fichas if f.archivo in res})          # antes que los del problema, los de su pareja en el otro lenguaje
    res.update({f.archivo: cs for f in fichas if f.archivo not in res for cs in [suyos.get(f.grupo) or suyos.get(f.problema or f.base)] if cs})
    return res


def ejemplos(fichas: Optional[Iterable[Ficha]] = None) -> List[Ejemplo]:
    """De qué aprende el visualizador: una variable revisada por alguien, con sus señales."""
    return [Ejemplo(f.archivo, n, v.clase, v.senales, v.dibujo) for f in (todas() if fichas is None else fichas) for n, v in f.vistas.items() if v.senales]


def consejero() -> Consejero:
    return Consejero(ejemplos())


def con_idea(f: Ficha, idea: str) -> None:
    """La pone al principio del programa, en un comentario, si no está ya."""
    idea = " ".join(idea.split())
    if idea and idea != f.idea:
        raya = "// " if f.lenguaje == "cpp" else "# "
        lineas = [raya + x.rstrip("\\") for x in textwrap.wrap(idea, 110)]      # una barra al final se comería la línea siguiente
        f.codigo = "\n".join(lineas) + "\n" + "\n" * bool(f.idea) + f.codigo


def enlace(f: Ficha) -> Tuple[str, bool]:
    """Página de GitHub con el archivo ya escrito. GitHub hace el fork y la petición de cambios
    por ti. Si el código no cabe en la dirección, el segundo valor es False y hay que pegarlo."""
    base = f"https://github.com/{REPO}/new/main?filename={quote('corpus/' + f.nombre, safe='')}"
    larga = f"{base}&value={quote(escribe(f), safe='')}"
    return (larga, True) if len(larga) <= MAX_URL else (base, False)


def main(args: List[str]) -> int:
    arregla, deja, animaciones = "--arregla" in args, next((a.partition("=")[2] for a in args if a.startswith("--animaciones=")), ""), []
    rutas = [Path(a) for a in args if not a.startswith("--")] or archivos()
    c, banco, fallos = consejero(), casos(), 0
    for p in rutas:
        try:
            f = lee(p.read_text(encoding="utf-8"), p.name)
            t = ejecuta(f, c) if not repasa(f) else None
            if arregla and t is not None:
                rellena(f, t)
                p.write_text(escribe(f), encoding="utf-8")
            mal = comprueba(f, t, banco.get(p.name) or banco.get(f.problema or "-", ()))
            if deja and t is not None:
                for n, v in f.vistas.items():
                    t["variables"].setdefault(n, {})["vista"] = v.dibujo
                animaciones.append((f"{f.titulo} ({p.name})", t))
            mal += [f"línea {a['linea']}: {a['mensaje']} Si no es un despiste, es que avisos/ avisa de más" for a in (t or {}).get("avisos", [])]
        except FichaMal as e:
            mal = [str(e)]
        except NoCompila as e:
            mal = [f"no compila: {e}"]
        except FaltaEntrada as e:
            mal = [str(e)]
        fallos += bool(mal)
        print(f"{'MAL' if mal else 'bien'}  {p.name}" + "".join(f"\n       {m}" for m in mal))
    if animaciones:
        Path(deja).write_text(html_de_trazas(animaciones), encoding="utf-8")
    print(f"\n{len(rutas) - fallos} de {len(rutas)} bien")
    return 1 if fallos else 0


if __name__ == "__main__":
    arranque.prepara()
    raise SystemExit(main(sys.argv[1:]))
