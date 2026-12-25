/* busca.js — «Buscar un fallo»: el programa, con muchas entradas pequeñas al azar.
 *
 * Cómo es una entrada lo dice un programa de Python: sale del ejemplo y se puede cambiar. Si hay con qué comparar (la solución del ejercicio
 * u otro programa, aunque sea lento) se miran las salidas; si no, solo que no se rompa. No sabe nada del resto del editor: editor.js le pasa
 * lo que hay abierto, y se queda con el fallo.
 */
const Busca = (() => {
'use strict';
const $ = id => document.getElementById(id), TANDAS = 4;
const MUDO = {fallo: 'El visualizador no responde. ¿Sigue abierto en la terminal?'};
let de, genera, otro, lenguaje = 'cpp', sacado = '', muestras = [], vez = 0, reloj = 0, turno = 0, buscando = false, poniendo = false;

function di(texto, clase) { $('b-estado').textContent = texto; $('b-estado').className = clase || ''; }
function pon(cm, texto) { poniendo = true; cm.setValue(texto); poniendo = false; }
/** Lo que hay que recordar con el programa: solo lo que ha escrito él. */
function apunta() {
  if (poniendo) return;
  const g = genera.getValue(), o = otro.getValue();
  $('b-vuelve').hidden = g === sacado; if (!buscando) di('');
  de.guarda(g !== sacado || o.trim() ? {...(g !== sacado ? {genera: g} : {}), ...(o.trim() ? {otro: o, lenguaje} : {})} : null);
}
function elige(l) { lenguaje = l; for (const x of ['cpp', 'python']) $('b-' + x).setAttribute('aria-pressed', x === l); otro.setOption('mode', l === 'cpp' ? 'text/x-c++src' : 'python'); }

/** Una entrada de las que salen, para ver si son como tienen que ser. */
async function muestra() {
  const mio = ++turno, r = await de.pide('/api/generar', {genera: genera.getValue(), semilla: 'muestra ' + ++vez}).catch(() => MUDO);
  if (mio !== turno) return;
  muestras = r.entradas || [];
  $('b-otra').disabled = !muestras.length;
  if (muestras.length) return ensena();
  $('b-muestra').textContent = r.mal || r.fallo; $('b-muestra').className = 'mal';
}
function ensena() { $('b-muestra').className = ''; $('b-muestra').textContent = muestras.shift(); }

async function abre() {
  const d = de.actual();
  $('b-otro').hidden = d.conSolucion; $('b-solucion').hidden = !d.conSolucion;
  $('d-busca').showModal();
  if (!genera) {
    const como = {tabSize: 4, indentUnit: 4, matchBrackets: true, autoCloseBrackets: true, theme: 'caus', extraKeys: {'Ctrl-Enter': busca, 'Cmd-Enter': busca, Tab: c => c.somethingSelected() ? c.execCommand('indentMore') : c.replaceSelection('    ')}};
    genera = CodeMirror($('b-genera'), {...como, mode: 'python'}); otro = CodeMirror($('b-codigo'), {...como, lineNumbers: true});
    genera.on('change', () => { apunta(); clearTimeout(reloj); if (!poniendo) reloj = setTimeout(muestra, 400); });
    otro.on('change', apunta);
  }
  const suyo = d.busca || {};
  elige(suyo.lenguaje || d.lenguaje); pon(otro, suyo.otro || '');
  pon(genera, suyo.genera || ''); $('b-muestra').textContent = ''; di('');
  sacado = (await de.pide('/api/deducir', {entrada: d.entrada, codigo: d.codigo}).catch(() => ({}))).genera || '';
  if (!suyo.genera) pon(genera, sacado);
  $('b-vuelve').hidden = genera.getValue() === sacado;
  genera.refresh(); otro.refresh();
  muestra(); genera.focus();
}
/** Tanda a tanda, hasta que falle con alguna o se acaben. */
async function busca() {
  if (buscando) { buscando = false; return; }
  const d = de.actual(), con = d.conSolucion ? {archivo: d.conSolucion} : otro.getValue().trim() ? {lenguaje, codigo: otro.getValue()} : null;
  let probadas = 0;
  buscando = true; $('b-busca').textContent = 'Parar'; di('Buscando…');
  for (let i = 1; i <= TANDAS && buscando; i++) {
    const r = await de.pide('/api/buscar', {lenguaje: d.lenguaje, codigo: d.codigo, ejercicio: d.ejercicio, genera: genera.getValue(), otro: con, semilla: 'tanda ' + i + ' ' + ++vez}).catch(() => MUDO);
    if (!buscando) break;
    if (r.falla || r.no_compila || r.falta || r.fallo) { acaba(''); $('d-busca').close(); return de.falla(r); }
    if (r.mal) return acaba(r.de === 'genera' ? 'Para hacer las entradas. ' + r.mal : (d.conSolucion ? 'La solución falla con todas estas entradas: ¿son como dice el enunciado? ' : 'El otro programa también falla. ') + r.mal, 'mal');
    probadas += r.probadas;
    di(probadas + ' entradas, bien…');
  }
  acaba(probadas ? probadas + ' entradas, y ' + (con ? 'no ha fallado con ninguna' : 'no se ha roto con ninguna') : '', probadas ? 'bien' : '');
}
function acaba(texto, clase) { buscando = false; $('b-busca').textContent = 'Buscar'; di(texto, clase); }

/** `con`: {pide(ruta, datos), actual() → {lenguaje, codigo, entrada, ejercicio, conSolucion: archivo o nada, busca}, guarda(busca), falla(respuesta)} */
function montar(con) {
  de = con;
  $('caso-busca').onclick = abre; $('b-busca').onclick = busca;
  $('b-otra').onclick = () => { if (muestras.length) ensena(); else muestra(); };
  $('b-vuelve').onclick = () => { genera.setValue(sacado); genera.focus(); };
  for (const l of ['cpp', 'python']) $('b-' + l).onclick = () => { elige(l); apunta(); otro.focus(); };
  $('d-busca').onclose = () => { buscando = false; turno++; $('b-busca').textContent = 'Buscar'; };
}
return {montar};
})();
