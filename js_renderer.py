"""
js_renderer.py - una traza (o una lista de Snapshot) → un HTML que se abre solo.

El dibujo vive en web/: visor.js (pasos, paneles, resaltados), colocar.js (geometría)
y un archivo por familia de estructuras en web/dibujos/. Aquí solo se juntan las piezas.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from tracker import Snapshot
from traza import desde_snapshots

WEB = Path(__file__).resolve().parent / "web"

# Height of the iframe that hosts the visualization.
VIZ_IFRAME_HEIGHT = 860


def archivos_js() -> List[Path]:
    """El orden importa: los dibujos se apuntan en Visor, que tiene que existir antes."""
    return [WEB / "colocar.js", WEB / "cuentas.js", WEB / "lupa.js", WEB / "preguntas.js", WEB / "valores.js", WEB / "visor.js", WEB / "marcas.js", *sorted((WEB / "dibujos").glob("*.js"))]


def js_json(obj: Any) -> str:
    """JSON que se puede meter en un <script>: el código de alguien puede contener '</script>'."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace("<!--", "<\\!--")


def html_de_traza(traza: Dict[str, Any], titulo: str = "Traza") -> str:
    """Página completa, sin nada externo: se puede mandar por correo o abrir sin conexión."""
    css = (WEB / "visor.css").read_text(encoding="utf-8")
    js = "\n".join(f.read_text(encoding="utf-8") for f in archivos_js())
    seguro = titulo.replace("&", "&amp;").replace("<", "&lt;")
    return ('<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f"<title>{seguro}</title>\n<style>\n{css}</style>\n</head>\n<body>\n"
            f"{(WEB / 'visor.html').read_text(encoding='utf-8')}<script>\n{js}\n"
            f"Visor.montar();\nVisor.cargar({js_json(traza)});\n</script>\n</body>\n</html>\n")


def build_viz_html(
    snapshots: List[Snapshot],
    source_lines: Optional[List[str]] = None,
    hotspot_lines: Optional[list] = None,
    verdict: Optional[str] = None,
    output: str = "",
) -> str:
    """Igual que siempre, para quien usa StateTracker a mano: Snapshots → HTML."""
    traza = desde_snapshots(snapshots, codigo=source_lines or [], salida=output or "")
    traza["marcadas"] = list(hotspot_lines or [])
    return html_de_traza(traza)
