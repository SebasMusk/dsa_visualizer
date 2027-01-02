/* busca.js — «Buscar un fallo»: el programa, con muchas entradas pequeñas al azar.
 *
 * Cómo es una entrada lo dice un programa de Python: sale del ejemplo y se puede cambiar. Si hay con qué comparar (la solución del ejercicio
 * u otro programa, aunque sea lento) se miran las salidas; si no, solo que no se rompa. No sabe nada del resto del editor: editor.js le pasa
 * lo que hay abierto, y se queda con el fallo.
 */
const Busca = (() => {
'use strict';
const $ = id => document.getElementById(id), TANDAS = 4;
// Lo que más cuesta escribir de memoria.
const IMPORTA = 'from random import *\n\n', TROZOS = {
  'un árbol': 'n = randint(2, 8)\nprint(n)\norden = sample(range(1, n + 1), n)\nfor i in range(1, n):\n    print(orden[i], orden[randint(0, i - 1)])\n',
  'un grafo conexo': 'n = randint(2, 8)\naristas = {(randint(1, v - 1), v) for v in range(2, n + 1)}                          # un árbol\naristas |= {tuple(sorted(sample(range(1, n + 1), 2))) for _ in range(randint(0, 4))}      # y alguna más\nprint(n, len(aristas))\nfor u, v in aristas:\n    print(u, v)\n',
  'un grafo sin ciclos': 'n = randint(2, 8)\ntodas = [(u, v) for v in range(1, n + 1) for u in range(1, v)]                       # siempre de menor a mayor\naristas = sample(todas, randint(1, min(8, len(todas))))\nprint(n, len(aristas))\nfor u, v in aristas:\n    print(u, v)\n',
  'números distintos': 'n = randint(1, 8)\nprint(n)\nprint(*sample(range(1, 21), n))\n',
  'una permutación': 'n = randint(1, 8)\nprint(n)\nprint(*sample(range(1, n + 1), n))\n',
  'un laberinto': 'n, m = randint(1, 6), randint(2, 6)\nprint(n, m)\nmapa = [[choice("..#") for _ in range(m)] for _ in range(n)]\nfor letra, i in zip("AB", sample(range(n * m), 2)):\n    mapa[i // m][i % m] = letra\nfor fila in mapa:\n    print("".join(fila))\n',
  'varios casos': 't = randint(1, 3)\nprint(t)\nfor _ in range(t):\n    n = randint(1, 8)\n    print(n)\n    print(*[randint(1, 10) for _ in range(n)])\n',
};
const MUDO = {fallo: 'El visualizador no responde. ¿Sigue abierto en la terminal?'};
let de, genera, otro, lenguaje = 'cpp', sacado = '', muestras = [], vez = 0, reloj = 0, turno = 0, mirada = 0, buscando = false, poniendo = false, parecen = [];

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

/** Un trozo hecho: en lugar de lo que hay, si él no lo ha tocado; si no, donde tenga el cursor, o al final. */
function coloca(trozo) {
  const hay = genera.getValue();
  if (hay === sacado || !hay.trim() || Object.values(TROZOS).some(t => hay === IMPORTA + t)) genera.setValue(IMPORTA + trozo);
  else { if (!genera.getCursor().line) genera.setCursor(genera.lineCount(), 0); genera.replaceSelection(trozo); }
}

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

/** Con qué se compara: con la solución del ejercicio, si se sabe cuál es; si no, con el programa que ponga él. */
function pintaCon(d) {
  $('b-otro').hidden = $('b-cual').hidden = !!(d.juez || d.conSolucion); $('b-solucion').hidden = !$('b-otro').hidden; $('b-noes').hidden = !d.puesto || !d.conSolucion;
  $('b-solucion').textContent = d.juez ? 'Con nada: es el juez quien dice si está bien.' : d.puesto ? 'Con lo que escribe la solución de «' + d.ejercicio.titulo + '».' : 'Con lo que escribe la solución de este ejercicio.';
}
/** Un programa suelto no dice qué resuelve. Se mira si sus casos son los de algún ejercicio; si no, que lo diga él. */
async function quienEs(d) {
  const mio = ++mirada;
  parecen = []; $('b-parece').hidden = true; $('b-es').value = '';
  if (d.juez || d.conSolucion) return;
  const {fichas = [], por, todas = []} = await de.parece().catch(() => ({}));
  if (mio !== mirada) return;
  $('b-nombres').replaceChildren(...todas.map(([nombre]) => Object.assign(document.createElement('option'), {value: nombre})));
  parecen = fichas;
  if (!fichas.length) return;
  $('b-parece').replaceChildren(por === 'enlace' ? 'Por el enlace que hay en el código, es ' : (por === 'salida' ? 'Por tus casos, parece ' : 'Por tu entrada, podría ser '), ...fichas.flatMap((f, i) => {
    const b = Object.assign(document.createElement('button'), {type: 'button', className: 'b', textContent: f.titulo, title: f.original || ''});
    b.onclick = () => es(f);
    return i ? [' ', b] : [b];
  }), ' Púlsalo para comparar con su solución.');
  $('b-parece').hidden = false;
}
function es(f) { mirada++; de.es(f); pintaCon(de.actual()); busca(); }

async function abre() {
  const d = de.actual();
  pintaCon(d); quienEs(d);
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
  sacado = (await de.pide('/api/deducir', {entrada: d.entrada, codigo: d.juez || d.codigo}).catch(() => ({}))).genera || '';
  if (!suyo.genera) pon(genera, sacado);
  $('b-vuelve').hidden = genera.getValue() === sacado;
  genera.refresh(); otro.refresh();
  muestra(); genera.focus();
}
/** Tanda a tanda, hasta que falle con alguna o se acaben. */
async function busca() {
  if (buscando) { buscando = false; return; }
  const d = de.actual(), con = d.juez ? null : d.conSolucion ? {archivo: d.conSolucion} : otro.getValue().trim() ? {lenguaje, codigo: otro.getValue()} : null;
  let probadas = 0;
  buscando = true; $('b-busca').textContent = 'Parar'; di('Buscando…');
  for (let i = 1; i <= TANDAS && buscando; i++) {
    const r = await de.pide('/api/buscar', {lenguaje: d.lenguaje, codigo: d.codigo, ejercicio: d.ejercicio, genera: genera.getValue(), juez: d.juez, otro: con, semilla: 'tanda ' + i + ' ' + ++vez}).catch(() => MUDO);
    if (!buscando) break;
    if (r.falla || r.no_compila || r.falta || r.fallo) { acaba(''); $('d-busca').close(); return de.falla(r); }
    if (r.mal) return acaba(r.de === 'genera' ? 'Para hacer las entradas. ' + r.mal : (d.conSolucion ? 'La solución falla con todas estas entradas: ¿son como dice el enunciado? ' : 'El otro programa también falla. ') + r.mal, 'mal');
    probadas += r.probadas;
    di(probadas + ' entradas, bien…');
  }
  if (!probadas) return acaba('');
  if (con || d.juez) return acaba(probadas + ' entradas, y no ha fallado con ninguna', 'bien');
  acaba(probadas + ' entradas, y no se rompe con ninguna. Si lo que escribe está bien, no lo sé: no hay con qué compararlo.' + (parecen.length ? ' ¿Es «' + parecen[0].titulo + '»? Púlsalo ahí arriba.' : '') + (d.mal ? ' Con tu caso ya sale mal: ' + d.mal[0].toLowerCase() + d.mal.slice(1) + '.' : ''), 'ojo');
}
function acaba(texto, clase) { buscando = false; $('b-busca').textContent = 'Buscar'; di(texto, clase); }

/** `con`: {pide(ruta, datos), actual() → {lenguaje, codigo, entrada, ejercicio, conSolucion: archivo o nada, puesto: ¿ha dicho aquí cuál es?, busca, juez}, guarda(busca),
 * falla(respuesta), parece() → {fichas: las que podrían ser, por, todas: [[nombre, ficha], …]}, es(ficha o null)} */
function montar(con) {
  de = con;
  $('caso-busca').onclick = abre; $('b-busca').onclick = busca;
  $('b-otra').onclick = () => { if (muestras.length) ensena(); else muestra(); };
  $('b-vuelve').onclick = () => { genera.setValue(sacado); genera.focus(); };
  for (const [nombre, codigo] of Object.entries(TROZOS)) {
    const b = $('b-trozos').appendChild(document.createElement('button'));
    b.type = 'button'; b.className = 'enlace'; b.textContent = nombre;
    b.onclick = () => { coloca(codigo); genera.focus(); };
  }
  for (const l of ['cpp', 'python']) $('b-' + l).onclick = () => { elige(l); apunta(); otro.focus(); };
  $('b-es').oninput = async () => {
    const dice = $('b-es').value, {todas = []} = dice.length > 5 ? await de.parece(true) : {}, suya = todas.find(([nombre]) => nombre === dice);
    if (suya) es(suya[1]);
  };
  $('b-noes').onclick = () => { de.es(null); const d = de.actual(); pintaCon(d); quienEs(d); di(''); };
  $('d-busca').onclose = () => { buscando = false; turno++; $('b-busca').textContent = 'Buscar'; };
}
return {montar};
})();
