"""Las imágenes del README, sacadas de la propia aplicación: python3 docs/imagenes.py [en-vivo] [dibujos] [fallo] [captura]

Solo hace falta si cambia su aspecto. Necesita Playwright y Pillow (pip install playwright pillow) y, para la animación, ffmpeg y gifsicle.
"""
from __future__ import annotations

import base64
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any, List, Tuple

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import app  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

ESTILO = """<meta charset="utf-8"><style>*{box-sizing:border-box;min-width:0}body{margin:0;background:#121212;font:15px Inter,system-ui,sans-serif;color:#e6e6e6}
.g{display:grid;gap:12px;padding:12px;width:1160px}.c{background:#1a1a1a;border-radius:8px;padding:12px 14px}b{display:block;color:#00ff88;font-weight:600;font-size:16px;margin-bottom:6px}
code{font:13px ui-monospace,Menlo,'DejaVu Sans Mono',monospace;color:#9a9a9a}img{display:block;max-width:100%}.d{height:186px;display:grid;place-items:center}.d img{max-height:176px}</style>"""
CPP = "#include <bits/stdc++.h>\nusing namespace std;\n\n"


class Foto:
    """Una ventana de la aplicación, recién abierta."""

    def __init__(self, nav: Any, url: str, ancho: int, alto: int, escala: float = 2) -> None:
        self.p = nav.new_page(viewport={"width": ancho, "height": alto}, device_scale_factor=escala)
        self.p.goto(url)
        self.p.wait_for_timeout(1000)

    def espera(self, texto: str, mas: int = 300) -> None:
        for _ in range(600):
            if texto in self.p.text_content("#estado"):
                return self.p.wait_for_timeout(mas)
            self.p.wait_for_timeout(50)
        raise SystemExit(f"esperaba «{texto}» y dice «{self.p.text_content('#estado')}»")

    def pon(self, codigo: str, entrada: str, salida: str = "") -> None:
        self.p.evaluate("""([c, e, s]) => { document.querySelector('.CodeMirror').CodeMirror.setValue(c);
            for (const [k, v] of [['entrada', e], ['esperada', s]]) { const t = document.getElementById(k); t.value = v; t.dispatchEvent(new Event('input', {bubbles: true})); } }""", [codigo, entrada, salida])
        self.p.wait_for_timeout(1500)

    def ejercicio(self, cual: str) -> None:
        self.p.click("#b-ejemplos")
        self.p.fill("#busca", cual)
        self.p.click("#lista button")
        self.espera("coincide")

    def paso(self, donde: float) -> None:
        """Una parte del camino: .5 es la mitad."""
        self.p.evaluate("k => Visor.ir(Math.min(Visor.pasos().length - 1, Math.round(k * Visor.pasos().length)))", donde)
        self.p.wait_for_timeout(700)

    def boton(self, texto: str) -> None:
        next(b for b in self.p.query_selector_all("button") if b.is_visible() and texto in (b.text_content() or "")).click()


def _dentro(f: Path) -> str:
    return f'<img src="data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()}">'


def _monta(nav: Any, columnas: str, cartas: str, sale: Path) -> None:
    p = nav.new_page(viewport={"width": 1160, "height": 800}, device_scale_factor=2)
    p.set_content(f'{ESTILO}<div class="g" style="grid-template-columns:{columnas}">{cartas}</div>')
    p.wait_for_timeout(400)
    p.query_selector(".g").screenshot(path=sale)
    _encoge(sale)


def _encoge(f: Path) -> None:
    Image.open(f).convert("RGB").save(f, optimize=True)      # sin transparencia, y mejor comprimida


def _recorta(de: Path, caja: Tuple[int, int, int, int]) -> Path:
    im = Image.open(de).convert("RGB")
    a = de.with_name(f"{de.stem}-{caja[1]}.png")
    im.crop((caja[0], caja[1], im.width - caja[2], caja[3] or im.height)).save(a)
    return a


# (ejercicio, variable, en qué momento, cómo se llama, la línea por la que se sabe, otra entrada)
DIBUJOS = [
    ("Árbol de segmentos recursivo", "t", .76, "Árbol de segmentos", "t[v] = t[2 * v] + t[2 * v + 1]", ""),
    ("Dijkstra, y por", "adj", .65, "Grafo con pesos", "adj[a].push_back({b, w})", ""),
    ("Labyrinth", "dist", .7, "Laberinto", "dist[nx][ny] = dist[x][y] + 1", ""),
    ("DSU en una lista", "padre", 1.0, "DSU", "padre[x] = padre[padre[x]]", "9 7\n1 1 2\n1 3 4\n1 2 4\n1 5 6\n1 7 8\n1 6 8\n1 4 8\n"),
    ("Chessboard and Queens", "__llamadas", .62, "Vuelta atrás", "pon(f + 1)", ""),
    ("Trie en una matriz", "sig", .8, "Trie", "sig[u][c] = nodos++", ""),
    ("Fenwick: sumas", "f.bit", .6, "Fenwick", "i += i &amp; -i", ""),
    ("envolvente convexa", "casco", .8, "Geometría", "cruz(…, q) &lt; 0", ""),
    ("Edit Distance", "dp", .72, "Tabla de dp", "dp[i][j] = min({…})", ""),
]


def dibujos(nav: Any, url: str, tmp: Path) -> None:
    cartas = ""
    for k, (cual, variable, donde, nombre, linea, entrada) in enumerate(DIBUJOS):
        f = Foto(nav, url, 1000, 900)
        f.ejercicio(cual)
        if entrada:
            f.p.evaluate("e => { const t = document.getElementById('entrada'); t.value = e; t.dispatchEvent(new Event('input', {bubbles: true})); }", entrada)
            f.p.wait_for_timeout(2500)
        f.paso(donde)
        sale = tmp / f"d{k}.png"
        paneles = {w.get_attribute("data-panel"): w for w in f.p.query_selector_all("#right .vwrap")}
        if variable not in paneles:
            raise SystemExit(f"{cual}: no está {variable}, solo {', '.join(paneles)}")
        paneles[variable].query_selector("svg.vsvg").screenshot(path=sale)
        f.p.close()
        cartas += f'<div class="c"><b>{nombre}</b><code>{linea}</code><div class="d">{_dentro(sale)}</div></div>'
    _monta(nav, "repeat(3,1fr)", cartas, AQUI / "dibujos.png")


# ── en vivo ───────────────────────────────────────────────────────────────────
GRAFO = "7 8\n1 2\n1 3\n2 4\n3 4\n3 5\n4 6\n5 7\n6 7"
# Lo que se teclea: el editor sangra y cierra las llaves solo. «↓» es bajar a la línea de la llave que cierra.
TECLEA = ["int n, m;\n", "cin >> n >> m;\n", "vector<vector<int>> adj(n + 1);\n", "while (m--) {\nint a, b;\ncin >> a >> b;\n", "adj[a].push_back(b);\n", "adj[b].push_back(a);", "↓\n",
          "vector<int> dist(n + 1, -1);\n", "queue<int> q;\n", "dist[1] = 0;\n", "q.push(1);\n",
          "while (!q.empty()) {\nint u = q.front();\nq.pop();\nfor (int v : adj[u]) {\nif (dist[v] == -1) {\n", "dist[v] = dist[u] + 1;\n", "q.push(v);", "↓↓↓\n", "cout << dist[n] << endl;"]


def en_vivo(nav: Any, url: str, tmp: Path) -> None:
    f, cuadros = Foto(nav, url, 1120, 720, 1.5), []      # type: Foto, List[Tuple[Path, int]]

    def foto(ms: int) -> None:
        cuadros.append((tmp / f"{len(cuadros):04}.png", ms))
        f.p.screenshot(path=cuadros[-1][0])
    f.pon(CPP + "int main() {\n    \n}\n", GRAFO)
    f.p.click("#caso-pliega")
    f.p.evaluate("() => { const m = document.querySelector('.CodeMirror').CodeMirror; m.focus(); m.setCursor(4, 4); }")
    foto(600)
    for trozo in TECLEA:
        for k, c in enumerate(trozo, 1):
            for tecla in {"\n": ["Enter"], "↓": ["ArrowDown", "End"]}.get(c, []):
                f.p.keyboard.press(tecla)
            if c not in "\n↓":
                f.p.keyboard.type(c)
            if k % 5 == 0 or k == len(trozo):
                foto(45)
        f.p.wait_for_timeout(100)
        f.espera("Listo")
        foto(300)
    foto(600)
    f.p.click("#b-ejecuta")
    f.p.wait_for_timeout(1500)
    n, k = f.p.evaluate("[Visor.pasos().length, Visor.pasos().findIndex(p => p.linea === 20)]")      # lo de leer el grafo ya se ha visto
    for i in range(k, n):
        f.p.evaluate("i => Visor.ir(i)", i)
        f.p.wait_for_timeout(260)
        foto(160 if i < n - 1 else 2200)
    cuadros.insert(0, (cuadros[-1][0], 700))             # si no se mueve sola, se ve el programa entero
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{c}'\nduration {ms / 1000}\n" for c, ms in cuadros) + f"file '{cuadros[-1][0]}'\n")
    colores = "split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-vf", colores, "-fps_mode", "vfr", tmp / "a.gif"], check=True)
    subprocess.run(["gifsicle", "-O3", tmp / "a.gif", "-o", AQUI / "en-vivo.gif"], check=True)


# ── cuando algo va mal ────────────────────────────────────────────────────────
SALAS = CPP + """int n, m, salas = 0;
vector<string> g;
bool visto[1000][1000];

void entra(int i, int j) {
    if (i < 0 || j < 0 || i == n || j == m) return;
    if (g[i][j] == '#' || visto[i][j]) return;
    visto[i][j] = true;
    entra(i + 1, j);
    entra(i - 1, j);
    entra(i, j + 1);
    entra(i, j - 1);
}

int main() {
    cin >> n >> m;
    g.resize(n);
    for (string &fila : g) cin >> fila;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) {
            if (visto[i][j]) continue;
            salas++;
            entra(i, j);
        }
    }
    cout << salas << endl;
}
"""
INSERCION = CPP + """int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int &x : a) cin >> x;
    for (int i = 1; i < n; i++)
        for (int j = i; j > 0 && a[j] < a[j - 1]; j--)
            swap(a[j], a[j - 1]);
    for (int x : a) cout << x << " ";
}
"""


def fallo(nav: Any, url: str, tmp: Path) -> None:
    f = Foto(nav, url, 1120, 820)
    f.pon(SALAS, "5 8\n########\n#..#...#\n####.#.#\n#..#...#\n########\n", "3\n")
    f.espera("no es la esperada")
    f.p.query_selector("#estado").screenshot(path=tmp / "dice.png")
    f.p.click("#estado button, #estado a")                # «línea 25»: se va a ese momento
    f.p.click("#caso-pliega")
    f.p.wait_for_timeout(700)
    x, y, ancho, abajo = f.p.evaluate("""() => { const c = document.querySelector('.CodeMirror'), m = c.CodeMirror, r = c.getBoundingClientRect(); m.scrollTo(0, 1e5);
        return [r.x, r.y, r.width, m.charCoords({line: 28, ch: 0}, 'page').bottom]; }""")
    f.p.wait_for_timeout(500)
    arriba = f.p.evaluate("document.querySelector('.CodeMirror').CodeMirror.charCoords({line: 17, ch: 0}, 'page').top")
    f.p.screenshot(path=tmp / "codigo.png", clip={"x": x, "y": arriba, "width": ancho, "height": abajo - arriba})
    f.boton("En qué línea")
    f.p.wait_for_selector("#l-sirven button:has-text('Ver el cambio')", timeout=60000)
    f.boton("Ver el cambio")
    f.p.wait_for_timeout(500)
    f.p.query_selector("#d-linea").screenshot(path=tmp / "linea.png")
    f.p.close()
    f = Foto(nav, url, 1120, 820)
    f.pon(INSERCION, "6\n5 2 8 1 9 3\n")
    f.espera("Listo")
    f.p.click("#caso-mide")
    f.p.wait_for_selector("#m-formas tr:nth-child(3)", timeout=60000)
    f.p.wait_for_timeout(1500)
    f.p.query_selector("#d-mide").screenshot(path=tmp / "tarda.png")
    encuentra, titulo, barras = (_dentro(_recorta(tmp / a, c)) for a, c in (("linea.png", (34, 140, 34, 330)), ("tarda.png", (34, 134, 34, 240)), ("tarda.png", (150, 596, 34, 792))))
    _monta(nav, "524px 1fr", f'<div class="c" style="grid-row:span 2"><b>Dice de dónde sale el dato que está mal</b>{_dentro(tmp / "dice.png")}<div style="height:8px"></div>{_dentro(tmp / "codigo.png")}</div>'
           f'<div class="c"><b>Encuentra la línea, probando cambios pequeños</b>{encuentra}</div>'
           f'<div class="c"><b>Mide si entra en tiempo</b><div style="width:78%">{titulo}</div><div style="width:74%">{barras}</div></div>', AQUI / "fallo.png")


def captura(nav: Any, url: str, tmp: Path) -> None:
    f = Foto(nav, url, 1280, 760)
    f.ejercicio("Dijkstra, y por")
    f.paso(.65)
    f.p.screenshot(path=AQUI / "captura.png")
    _encoge(AQUI / "captura.png")


TODAS = {"en-vivo": en_vivo, "dibujos": dibujos, "fallo": fallo, "captura": captura}

if __name__ == "__main__":
    servidor = app.servidor(18990)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as d:
        navegador = pw.chromium.launch()
        for cual in sys.argv[1:] or TODAS:
            carpeta = Path(d) / cual
            carpeta.mkdir()
            TODAS[cual](navegador, f"http://127.0.0.1:{servidor.server_port}", carpeta)
            print(cual)
        navegador.close()
    for o in app.OBREROS.values():
        o.para()
