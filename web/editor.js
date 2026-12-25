/* editor.js — escribir a la izquierda, ver a la derecha. Habla con app.py; dibujar, dibuja visor.js. */
(() => {
'use strict';
const $ = id => document.getElementById(id), {esc} = Visor.util;
const LLAVE = document.querySelector('meta[name=llave]').content;
const INICIO = {
  cpp: '#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    int n;\n    cin >> n;\n    vector<int> a(n);\n    for (int i = 0; i < n; i++) cin >> a[i];\n    \n}\n',
  python: 'n = int(input())\na = list(map(int, input().split()))\n',
};
const VACIO = {cpp: '#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    \n}\n', python: ''};
const CASOS = [{entrada: '6\n5 2 8 1 9 3\n', esperada: ''}];

// Lo escrito se recuerda en este navegador; si no se puede guardar, no pasa nada.
const guarda = (k, v) => { try { localStorage.setItem('viz.' + k, v); } catch (e) { /* modo privado */ } };
const recuerda = (k, d) => { try { return localStorage.getItem('viz.' + k) ?? d; } catch (e) { return d; } };

let lenguaje = recuerda('lenguaje', 'cpp') === 'python' ? 'python' : 'cpp';
let elegidas = {}, enVuelo = false, pendiente = null, reloj = 0, ajeno = null, cargando = false, poniendo = false, lineaPaso = null, lineaSigue = null, lineaMal = null, lineaCursor = null;

const cm = CodeMirror.fromTextArea($('codigo'), {
  lineNumbers: true, indentUnit: 4, tabSize: 4, matchBrackets: true, autoCloseBrackets: true, theme: 'caus', lineWrapping: false,
  extraKeys: {
    'Ctrl-Enter': ejecuta, 'Cmd-Enter': ejecuta, 'Ctrl-/': 'toggleComment', 'Cmd-/': 'toggleComment',
    Tab: c => c.somethingSelected() ? c.execCommand('indentMore') : c.replaceSelection(' '.repeat(4 - c.getCursor().ch % 4)), 'Shift-Tab': 'indentLess',
  },
});

async function pide(ruta, datos) {
  const r = await fetch(ruta, {method: datos ? 'POST' : 'GET', headers: {'X-Llave': LLAVE, ...(datos ? {'Content-Type': 'application/json'} : {})}, body: datos && JSON.stringify(datos)});
  return r.json();
}
function di(texto, clase) { const e = $('estado'); e.textContent = texto; e.className = clase || ''; e.title = texto; }

// ── Valores junto a cada línea ────────────────────────────────────────────────
// Van en marcas al final de la línea: se mueven con el texto mientras se escribe y no se copian con él.
const notas = new Map();                     // línea de CodeMirror → {marca, el, html}
const POCO = 14;
function sitio(l) {                          // letras que caben a la derecha de esa línea
  const letra = cm.defaultCharWidth(), codigo = cm.getLine(l - 1) || '', w = cm.getScrollInfo().clientWidth - cm.getGutterElement().offsetWidth - CodeMirror.countColumn(codigo, codigo.length, 4) * letra;
  return Math.floor((w - 36) / (letra * .926));                                   // los valores van en letra algo más pequeña
}
const hueco = l => Math.max(POCO, sitio(l));
function anota(mapa) {
  cm.operation(() => {
    const vistas = new Set();
    for (const [l, html] of mapa) {
      const h = cm.getLineHandle(l - 1);
      if (!h) continue;
      vistas.add(h);
      let z = notas.get(h);
      const donde = z && z.marca.find();
      if (z && (!donde || donde.line !== l - 1 || donde.ch !== h.text.length)) { z.marca.clear(); z = null; }      // la línea se ha partido o borrado
      if (!z) {
        const el = document.createElement('span');
        notas.set(h, z = {el, html: '', marca: cm.setBookmark({line: l - 1, ch: h.text.length}, {widget: el, insertLeft: true, handleMouseEvents: true})});
      }
      if (z.html !== html) { z.el.innerHTML = html; z.html = html; }
      z.el.className = sitio(l) < POCO ? 'valores encima' : 'valores';
    }
    for (const [h, z] of notas) if (!vistas.has(h)) { z.marca.clear(); notas.delete(h); }
  });
}

// ── Ejecutar ──────────────────────────────────────────────────────────────────
function marca(l, clase, antes) {
  if (antes !== null) cm.removeLineClass(antes, 'wrap', clase);
  if (!l || l > cm.lineCount()) return null;
  return cm.addLineClass(l - 1, 'wrap', clase);
}
function ejecuta() { ajeno = null; lanza(false); }

// Una petición cada vez: si se escribe mientras se calcula, al acabar se lanza la última versión.
async function lanza(vivo) {
  if (enVuelo) { pendiente = vivo; return; }
  enVuelo = true;
  const tarda = setTimeout(() => di('Calculando…'), 700), codigo = cm.getValue();
  let r;
  try { r = await pide('/api/trazar', {lenguaje, codigo, entrada: Casos.entrada(), casos: Casos.otras(), vivo}); }
  catch (e) { r = {fallo: 'El visualizador no responde. ¿Sigue abierto en la terminal?'}; }
  clearTimeout(tarda);
  enVuelo = false;
  if (pendiente !== null) { const v = pendiente; pendiente = null; return lanza(v); }
  recibe(r, vivo);
}
function recibe(r, vivo) {
  lineaMal = marca(0, 'linea-mal', lineaMal);
  const viejo = si => { for (const e of [$('right'), cm.getWrapperElement()]) e.classList.toggle('viejo', si); };
  if (r.fallo) { viejo(true); return di(r.fallo, 'mal'); }
  if (r.no_compila) {
    const {linea, mensaje, original} = r.no_compila, aMedias = vivo && cm.hasFocus() && Math.abs(linea - 1 - cm.getCursor().line) <= 1;
    viejo(true);
    if (aMedias) return di('Línea ' + linea + ' a medias');                    // aún la está escribiendo: sin alarmas
    lineaMal = marca(linea, 'linea-mal', lineaMal);
    di('No compila. Línea ' + linea + ': ' + mensaje, 'mal');
    $('estado').title = original;
    return;
  }
  const t = r.traza;
  viejo(false);
  corregidas(t);
  cargando = true;
  Visor.cargar(t, vivo ? 'final' : 'inicio', elegidas);
  cargando = false;
  const cuenta = Casos.recibe({salida: t.salida, error: t.error}, r.casos), van = cuenta.bien + cuenta.mal;
  if (t.error) {
    lineaMal = marca(t.error.linea, 'linea-mal', lineaMal);
    di('Línea ' + t.error.linea + ': ' + t.error.mensaje, t.error.tipo === 'timeout' || t.error.tipo === 'TimeoutError' ? 'ojo' : 'mal');
  } else if (t.truncada) di('Se ven los ' + t.pasos.length + ' primeros pasos: prueba con una entrada más pequeña', 'ojo');
  else if (cuenta.mal) di(van === 1 ? 'La salida no es la esperada' : cuenta.bien + ' de ' + van + ' casos bien', 'mal');
  else di('Listo en ' + t.ms + ' ms' + (van > 1 ? '. Los ' + van + ' casos, bien' : van ? '. La salida coincide' : ''));
}
// Un dibujo cambiado a mano se recuerda para la próxima vez que una variable se llame igual y se use de la misma manera.
let huellas = {};
const huella = (n, d) => [n, d.clase || '', ...(d.senales || [])].join(' ');
const correcciones = () => { try { return JSON.parse(recuerda('dibujos', '{}')) || {}; } catch (e) { return {}; } };
function corregidas(t) {
  const c = correcciones();
  huellas = Object.fromEntries(Object.entries(t.variables).map(([n, d]) => [n, huella(n, d)]));
  for (const n in huellas) if (!(n in elegidas) && Object.hasOwn(c, huellas[n])) elegidas[n] = c[huellas[n]];
}
function aprende(n, id) {
  const c = correcciones();
  if (!(n in huellas)) return;
  if (n in elegidas) c[huellas[n]] = id; else delete c[huellas[n]];             // ha vuelto al que se proponía
  guarda('dibujos', JSON.stringify(Object.fromEntries(Object.entries(c).slice(-300))));
}
function cambia() {
  clearTimeout(reloj);
  guarda(lenguaje + '.codigo', cm.getValue()); guarda(lenguaje + '.casos', JSON.stringify(Casos.todos()));
  if ($('vivo').checked && !ajeno && !poniendo) reloj = setTimeout(() => lanza(true), 350);
}
function empieza() { if ($('vivo').checked) lanza(true); else di('Pulsa Ejecutar'); }

// ── Lenguaje, ejemplos y tamaño ───────────────────────────────────────────────
/** Los casos que se guardaron para ese lenguaje o, si no hay, los del principio. */
function casosDe(len) { try { return JSON.parse(recuerda(len + '.casos', '')) || CASOS; } catch (e) { return CASOS; } }
function pon(len, codigo, casos) {
  lenguaje = len; guarda('lenguaje', len); elegidas = {};
  for (const l of ['cpp', 'python']) $('l-' + l).setAttribute('aria-pressed', l === len);
  cm.setOption('mode', len === 'cpp' ? 'text/x-c++src' : 'python');
  Casos.pon(casos);
  poniendo = true; anota(new Map()); cm.setValue(codigo); poniendo = false;
  cm.clearHistory();
  if (codigo === INICIO.cpp) cm.setCursor(8, 4);
}
for (const l of ['cpp', 'python']) $('l-' + l).onclick = () => { if (l !== lenguaje) { ajeno = null; pon(l, recuerda(l + '.codigo', INICIO[l]), casosDe(l)); empieza(); } };

// Los ejercicios, por temas. Al buscar se mira en todos.
const NOMBRE = Object.fromEntries(Visor.dibujos().map(d => [d.id, d.nombre]));
const sinTildes = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), PUNTOS = {1: 'Para empezar', 2: 'Intermedio', 3: 'Avanzado'};
let fichas = [], temas = [], tema = recuerda('tema', 'pasos');

// Lo que se estaba escribiendo antes de abrir un ejercicio, para poder volver.
let prestado = recuerda('prestado', '') === 'si';                              // ¿lo que hay en el editor es un ejercicio?
function aparta(ahora) {
  const codigo = cm.getValue();
  if (!prestado && codigo.trim() && codigo !== INICIO[lenguaje] && codigo !== VACIO[lenguaje]) guarda('mio', JSON.stringify({lenguaje, codigo, casos: Casos.todos()}));
  prestado = ahora; guarda('prestado', ahora ? 'si' : 'no');
  $('b-mio').hidden = !recuerda('mio', '');
}
$('b-mio').onclick = () => {
  let m = null;
  try { m = JSON.parse(recuerda('mio', '')); } catch (e) { /* no hay nada que se pueda leer */ }
  guarda('mio', '');
  $('b-mio').hidden = true;
  if (!m) return;
  prestado = false; guarda('prestado', 'no'); ajeno = null;
  pon(m.lenguaje === 'python' ? 'python' : 'cpp', String(m.codigo), m.casos); empieza(); cm.focus();
};
function pintaLista() {
  const palabras = sinTildes($('busca').value).split(/\s+/).filter(Boolean), nombreTema = Object.fromEntries(temas);
  const texto = f => sinTildes([f.titulo, f.autor, f.archivo, nombreTema[f.tema] || '', f.lenguaje === 'cpp' ? 'c++ cpp' : 'python', ...Object.values(f.vistas).map(v => NOMBRE[v] || '')].join(' '));
  const van = fichas.filter(f => palabras.length ? palabras.every(p => texto(f).includes(p)) : f.tema === tema);
  $('temas').innerHTML = temas.map(([id, nombre]) => { const n = fichas.filter(f => f.tema === id).length; return n ? '<button type="button" data-t="' + id + '" aria-pressed="' + (!palabras.length && id === tema) + '">' + esc(nombre) + '<i>' + n + '</i></button>' : ''; }).join('');
  $('lista').innerHTML = van.map(f => '<li><button type="button" data-a="' + esc(f.archivo) + '"><b>' + esc(f.titulo) + '</b><span class="len">' + (f.lenguaje === 'cpp' ? 'C++' : 'Python') + '</span><small>' +
    (palabras.length ? esc(nombreTema[f.tema] || '') + '. ' : '') + '<i class="nivel n' + f.nivel + '">' + PUNTOS[f.nivel] + '</i>' + (f.autor === 'ejemplo' ? '' : ', de ' + esc(f.autor)) + '</small></button></li>').join('') || '<p>Nada con ese nombre.</p>';
}
$('b-ejemplos').onclick = async () => {
  $('busca').value = '';
  $('d-ejemplos').showModal();
  ({fichas = [], temas = []} = await pide('/api/corpus'));
  if (!fichas.some(f => f.tema === tema)) tema = (fichas[0] || {}).tema;
  pintaLista();
};
$('busca').oninput = pintaLista;
$('temas').onclick = e => { const b = e.target.closest('button'); if (b) { tema = b.dataset.t; guarda('tema', tema); $('busca').value = ''; pintaLista(); $('lista').scrollTop = 0; } };
$('b-blanco').onclick = () => { $('d-ejemplos').close(); aparta(false); ajeno = null; pon(lenguaje, INICIO[lenguaje], CASOS); empieza(); cm.focus(); };
$('lista').onclick = e => {
  const b = e.target.closest('button'), f = b && fichas.find(x => x.archivo === b.dataset.a);
  if (!f) return;
  $('d-ejemplos').close();
  aparta(true);
  ajeno = f.autor === 'ejemplo' ? null : f.autor;                              // el código de otra persona no se ejecuta solo
  pon(f.lenguaje, f.codigo, [{entrada: f.entrada, esperada: f.salida}]);
  if (!ajeno) return lanza(false);
  di('Sin ejecutar');
  $('right').classList.remove('viejo');
  $('right').innerHTML = '<div class="aviso"><h2>Este código es de ' + esc(ajeno) + '</h2><p>Se va a ejecutar en tu ordenador, con tus permisos. Léelo antes y, si te convence, adelante.</p><button type="button" class="b fuerte">Ejecutar</button></div>';
  $('right').querySelector('button').onclick = ejecuta;
};

// ── Problemas que llegan de la extensión Competitive Companion ────────────────
// Se pregunta siempre: lo que llega solo cambia los casos (y el código, si se pide), y nunca se ejecuta nada ajeno.
let llegado = null;
async function escucha() {
  for (;;) {
    try {
      const {problema, otra, fallo} = await pide('/api/problema');
      if (fallo) return;
      if (otra) await new Promise(ok => addEventListener('focus', ok, {once: true}));      // hay otra pestaña abierta: se le hace caso a la última que se mire
      if (problema) {
        llegado = problema;
        $('llega-titulo').textContent = llegado.titulo;
        $('llega-juez').textContent = ' ' + [llegado.juez, llegado.casos.length === 1 ? '1 ejemplo' : llegado.casos.length + ' ejemplos'].filter(Boolean).join(', ');
        $('llega').hidden = false;
      }
    } catch (e) { await new Promise(ok => setTimeout(ok, 5000)); }              // el visualizador se ha cerrado: quizá vuelva
  }
}
function acepta(deCero) {
  const p = llegado;
  $('llega').hidden = true;
  if (!p) return;
  $('f-titulo').value = p.titulo; $('f-problema').value = p.url;
  if (deCero) { aparta(false); ajeno = null; pon(lenguaje, VACIO[lenguaje], p.casos); if (lenguaje === 'cpp') cm.setCursor(4, 4); cm.focus(); }
  else Casos.pon(p.casos);
  cambia();
}
$('llega-nuevo').onclick = () => acepta(true);
$('llega-casos').onclick = () => acepta(false);
$('llega-no').onclick = () => { $('llega').hidden = true; llegado = null; };

const ancho = p => { $('main').style.setProperty('--izq', Math.max(20, Math.min(70, p)) + '%'); guarda('ancho', p); };
$('sep').onpointerdown = e => {
  const m = $('main').getBoundingClientRect(), mueve = x => ancho((x.clientX - m.left) / m.width * 100);
  $('sep').setPointerCapture(e.pointerId);
  $('sep').onpointermove = mueve;
  $('sep').onpointerup = () => { $('sep').onpointermove = null; cm.refresh(); Visor.ir(Visor.paso()); };
};
$('sep').onkeydown = e => { const d = {ArrowLeft: -3, ArrowRight: 3}[e.key]; if (d) { e.preventDefault(); e.stopPropagation(); ancho(parseFloat(getComputedStyle($('main')).getPropertyValue('--izq') || 45) + d); Visor.ir(Visor.paso()); } };

// ── Contribuir ────────────────────────────────────────────────────────────────
let preparada = null;
function datos() {
  return {lenguaje, codigo: cm.getValue(), entrada: Casos.entrada(), titulo: $('f-titulo').value, problema: $('f-problema').value.trim(), tema: $('f-tema').value, nivel: $('f-nivel').value, autor: $('f-autor').value.trim(),
    vistas: Object.fromEntries([...$('f-vistas').querySelectorAll('select')].map(s => [s.dataset.v, s.value]))};
}
$('b-contribuye').onclick = () => {
  if (!Visor.pasos().length) return di('Primero, que funcione: escribe la solución y ejecútala', 'ojo');
  const v = Visor.vistas();
  $('f-vistas').innerHTML = Object.keys(v).map(n => '<label class="vfila"><code>' + esc(n) + '</code><select data-v="' + esc(n) + '">' +
    Visor.opciones(n).map(o => '<option value="' + o + '"' + (o === v[n] ? ' selected' : '') + '>' + esc(NOMBRE[o] || 'No mostrar') + '</option>').join('') + '</select></label>').join('') || '<p>Esta solución no usa estructuras que se puedan elegir.</p>';
  $('f-autor').value = recuerda('autor', '');
  $('f-mal').textContent = ''; $('ficha').hidden = false; $('f-hecha').hidden = true;
  $('d-contribuye').showModal();
};
$('f-vistas').onchange = e => { elegidas[e.target.dataset.v] = e.target.value; Visor.cargarElegidas(elegidas); };
$('ficha').onsubmit = async e => {
  e.preventDefault();
  $('f-prepara').disabled = true; $('f-mal').textContent = '';
  const r = await pide('/api/ficha', datos()).catch(() => ({mal: ['El visualizador no responde.']}));
  $('f-prepara').disabled = false;
  if (r.mal) { $('f-mal').textContent = r.mal.join('\n'); return; }
  guarda('autor', $('f-autor').value.trim());
  preparada = r;
  $('f-archivo').textContent = r.archivo; $('f-texto').textContent = r.texto; $('f-enlace').href = r.enlace;
  $('f-nota').textContent = r.cabe ? 'GitHub abrirá el archivo ya escrito. Pulsa «Propose new file» y luego «Create pull request».'
    : 'Es largo y no cabe en el enlace: copia el archivo y pégalo en la página de GitHub que se abre.';
  $('ficha').hidden = true; $('f-hecha').hidden = false;
};
$('f-atras').onclick = () => { $('ficha').hidden = false; $('f-hecha').hidden = true; };
$('f-copia').onclick = async () => { try { await navigator.clipboard.writeText(preparada.texto); $('f-nota').textContent = 'Copiado.'; } catch (e) { getSelection().selectAllChildren($('f-texto')); $('f-nota').textContent = 'Cópialo desde aquí abajo: ya está seleccionado.'; } };
$('f-guarda').onclick = async () => { const r = await pide('/api/guardar', datos()); $('f-nota').textContent = r.guardado ? 'Guardado en ' + r.guardado + '. Súbelo con git add, commit y push.' : (r.mal || [r.fallo]).join(' '); };

// ── En marcha ─────────────────────────────────────────────────────────────────
Visor.montar({
  vacio: 'Todavía no hay nada que dibujar: sigue escribiendo.',
  hueco, alValorar: anota,
  alPintar(p) {
    lineaPaso = marca(p.aqui, 'linea-paso', lineaPaso);
    lineaSigue = marca(p.fin || p.linea === p.aqui ? 0 : p.linea, 'linea-sigue', lineaSigue);
    if (!cargando && p.aqui) cm.scrollIntoView({line: p.aqui - 1, ch: 0}, 60);      // al recargar en vivo no se mueve el texto
  },
  alElegir(n, id) { elegidas = Visor.elegidas(); aprende(n, id); },
});
$('vivo').checked = recuerda('vivo', 'si') === 'si';
$('vivo').onchange = () => { guarda('vivo', $('vivo').checked ? 'si' : 'no'); cambia(); };
$('b-ejecuta').onclick = ejecuta;
Casos.montar(ejecutar => { if (ejecutar) cambia(); else guarda(lenguaje + '.casos', JSON.stringify(Casos.todos())); });
$('caja-entrada').onkeydown = e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); ejecuta(); } };
cm.on('change', cambia);
cm.on('cursorActivity', () => { lineaCursor = marca(cm.getCursor().line + 1, 'linea-cursor', lineaCursor); });
cm.on('gutterClick', (c, l) => {             // pulsar un número de línea lleva a la siguiente vez que corre
  if (!Visor.pasos().length) return;
  const i = Visor.pasoEn(l + 1);
  if (i < 0) return di('La línea ' + (l + 1) + ' no hace nada que se vea en esta ejecución', 'ojo');
  Visor.parar(); Visor.ir(i);
});
if (recuerda('ancho', '')) ancho(parseFloat(recuerda('ancho', '45')));
new MutationObserver(() => cm.refresh()).observe($('left'), {attributes: true, attributeFilter: ['hidden']});
pon(lenguaje, recuerda(lenguaje + '.codigo', INICIO[lenguaje]), casosDe(lenguaje));
$('b-mio').hidden = !recuerda('mio', '');
empieza();
cm.focus();
escucha();
})();
