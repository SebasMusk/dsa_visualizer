/* archivo.js — el programa se está escribiendo en otro editor: python3 app.py mia.cpp (ver archivo.py). Cada vez que se guarda, llega aquí. */
const Archivo = (() => {
'use strict';
/** `llega`: con lo que lleva escrito, {ruta, nombre, lenguaje, codigo}. `no`: con por qué no se puede leer. */
async function sigue({pide, llega, no}) {
  let marca = '';
  for (;;) {
    const r = await pide('/api/archivo?desde=' + encodeURIComponent(marca)).catch(() => null);
    if (!r) { await new Promise(ok => setTimeout(ok, 3000)); continue; }       // el visualizador se ha cerrado: quizá vuelva
    if (!r.marca && !r.nombre) return;                                         // se ha abierto sin decirle ninguno
    if (r.marca === marca) continue;
    marca = r.marca;
    if (r.codigo === undefined) no(r.fallo || r.nombre + ' ya no está en su carpeta'); else llega(r);
  }
}
return {sigue};
})();
