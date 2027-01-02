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
let doc = {id: null, base: '', ejercicio: null, busca: null, juez: ''};    // lo que hay abierto (ver abre)
let elegidas = {}, avisa = '', enVuelo = false, pendiente = null, reloj = 0, ajeno = null, cargando = false, poniendo = false, lineaPaso = null, lineaSigue = null, lineaMal = null, lineaCursor = null;

const cm = CodeMirror.fromTextArea($('codigo'), {
  lineNumbers: true, indentUnit: 4, tabSize: 4, matchBrackets: true, autoCloseBrackets: true, theme: 'caus', lineWrapping: false,
  extraKeys: {
    'Ctrl-Enter': ejecuta, 'Cmd-Enter': ejecuta, 'Ctrl-/': 'toggleComment', 'Cmd-/': 'toggleComment',
    Tab: c => c.somethingSelected() ? c.execCommand('indentMore') : c.replaceSelection(' '.repeat(4 - c.getCursor().ch % 4)), 'Shift-Tab': 'indentLess',
  },
});

/** Lo que se copia de una web o de un PDF trae a veces espacios que no lo son. No se ven, y con ellos el programa no compila: al pegarlo, que sean de los normales. */
const sinRaros = s => s.replace(/[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]/g, ' ').replace(/[\u200b\u2060\ufeff]/g, '');
const alPegar = (_, c) => { const limpio = c.origin === 'paste' && c.text.map(sinRaros); if (limpio && limpio.some((x, i) => x !== c.text[i])) c.update(null, null, limpio); };
cm.on('beforeChange', alPegar);

async function pide(ruta, datos) {
  const r = await fetch(ruta, {method: datos ? 'POST' : 'GET', headers: {'X-Llave': LLAVE, ...(datos ? {'Content-Type': 'application/json'} : {})}, body: datos && JSON.stringify(datos)});
  if (r.status === 403) return seHaVueltoAAbrir();
  return r.json();
}
/** Esta página es de cuando el visualizador estaba abierto antes: ya no vale su llave. Se vuelve a cargar sola; lo escrito está guardado. */
function seHaVueltoAAbrir() {
  let hace = Infinity;
  try { hace = Date.now() - (sessionStorage.getItem('viz.recarga') || 0); sessionStorage.setItem('viz.recarga', Date.now()); } catch (e) { hace = 0; }
  if (hace > 10000 && !document.querySelector('dialog[open]')) location.reload();
  return {fallo: 'El visualizador se ha cerrado y vuelto a abrir: recarga esta página. Lo que has escrito está guardado'};
}
const punto = (...frases) => frases.filter(Boolean).map((f, i, v) => i + 1 < v.length && !/[?!.]$/.test(f) ? f + '.' : f).join(' ');      // una detrás de otra
/** El mensaje de arriba. Donde pone «línea 7» o «paso 12», se puede pulsar para ir. Si es la línea que ha fallado, también al paso en el que ha sido. */
function di(texto, clase) {
  const e = $('estado'), dentro = document.createElement('span');
  dentro.append(...texto.split(/(l[ií]nea \d+|paso \d+)/i).map((t, i) => i % 2 ? Object.assign(document.createElement('button'), {type: 'button', textContent: t}) : t));
  e.replaceChildren(dentro); e.className = clase || ''; e.title = texto;
}
$('estado').onclick = ev => {
  const dice = ev.target.matches('button') ? ev.target.textContent : '', n = dice ? +dice.match(/\d+/)[0] : 0, vale = ultima && !$('app').classList.contains('viejo'), {origen, error} = vale ? ultima : {};
  if (/^paso/i.test(dice)) { if (vale) { Visor.parar(); Visor.ir(n - 1); } return; }
  const l = n;
  if (!l || l > cm.lineCount()) return;
  if (error && l === ahora(error.linea)) Visor.ir(ultima.pasos.length - 1);
  else if (origen && origen.linea && l === ahora(origen.linea)) { Visor.parar(); Visor.ir(origen.paso); }
  alaLinea(l);
};
function alaLinea(l) { cm.focus(); cm.setCursor(l - 1, cm.getLine(l - 1).search(/\S|$/)); cm.scrollIntoView(null, 80); }

// ── Las líneas del programa que se ve ─────────────────────────────────────────
// Mientras se escribe, lo dibujado es de hace un momento: puede haber líneas de más, de menos o cambiadas de sitio.
let asas = [];
const lineas = () => { const a = []; cm.eachLine(h => { a.push(h); }); return a; };
/** La línea `l` de ese programa → en cuál está ahora. 0 si se ha borrado. */
function ahora(l, de = asas) { const n = l && de[l - 1] ? cm.getLineNumber(de[l - 1]) : null; return n === null ? 0 : n + 1; }

// ── Valores junto a cada línea ────────────────────────────────────────────────
// Van en marcas al final de la línea: se mueven con el texto mientras se escribe y no se copian con él.
const notas = new Map();                     // línea de CodeMirror → {marca, el, html}
const POCO = 14;
function sitio(l) {                          // letras que caben a la derecha de esa línea
  const letra = cm.defaultCharWidth(), codigo = cm.getLine(ahora(l) - 1) || '', w = cm.getScrollInfo().clientWidth - cm.getGutterElement().offsetWidth - CodeMirror.countColumn(codigo, codigo.length, 4) * letra;
  return Math.floor((w - 36) / (letra * .926));                                   // los valores van en letra algo más pequeña
}
const hueco = l => Math.max(POCO, sitio(l));
function anota(mapa) {
  cm.operation(() => {
    const vistas = new Set();
    for (const [l, html] of mapa) {
      const line = ahora(l) - 1, h = asas[l - 1];
      if (line < 0) continue;
      vistas.add(h);
      let z = notas.get(h);
      const donde = z && z.marca.find();
      if (z && (!donde || donde.line !== line || donde.ch !== h.text.length)) { z.marca.clear(); z = null; }      // la línea se ha partido o borrado
      if (!z) {
        const el = document.createElement('span');
        notas.set(h, z = {el, html: '', marca: cm.setBookmark({line, ch: h.text.length}, {widget: el, insertLeft: true, handleMouseEvents: true})});
      }
      if (z.html !== html) { z.el.innerHTML = html; z.html = html; z.largo = Valores.texto(html).length; }
      z.el.className = sitio(l) < Math.max(POCO, z.largo - 1) ? 'valores encima' : 'valores';      // un nombre largo puede no caber ni con un solo valor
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
// Los despistes que no dan error (ver avisos/): se marcan sus líneas y se dice el primero. El de la línea que aún se está escribiendo se calla.
let ojo = [];                                // [{linea, mensaje, asa}]
function marcaOjo(avisos, vivo) {
  for (const a of ojo) cm.removeLineClass(a.asa, 'wrap', 'linea-ojo');
  const escribe = vivo && cm.hasFocus() ? cm.getCursor().line + 1 : 0;
  ojo = avisos.map(a => ({linea: ahora(a.linea), mensaje: a.mensaje})).filter(a => a.linea && a.linea !== escribe).map(a => ({...a, asa: cm.addLineClass(a.linea - 1, 'wrap', 'linea-ojo')}));
}
function conOjo(dicho, menos = []) {         // `menos`: las líneas de las que habla el error, que ya se cuentan
  const [a, ...otros] = ojo.filter(x => !menos.includes(x.linea));
  return !a ? dicho : punto(dicho, 'Ojo, línea ' + a.linea + ': ' + a.mensaje, otros.length && 'Mira también la ' + otros.map(x => x.linea).join(' y la '));
}

// Una petición cada vez: si se escribe mientras se calcula, al acabar se lanza la última versión.
async function lanza(vivo) {
  clearTimeout(reloj);                         // si había otra esperando a que se dejase de escribir, ya está en esta
  if (enVuelo) { pendiente = vivo; return; }
  enVuelo = true;
  const tarda = setTimeout(() => di('Calculando…'), 700), codigo = cm.getValue(), suyas = lineas(), e = doc.ejercicio;
  let r;
  try { r = await pide('/api/trazar', {lenguaje, codigo, entrada: Casos.entrada(), esperada: Casos.actual().esperada, casos: Casos.otras(), vivo, juez: doc.juez, ...(e ? {ejercicio: {titulo: e.titulo, problema: e.problema}, esperadas: Casos.esperadas()} : {})}); }
  catch (e) { r = {fallo: 'El visualizador no responde. ¿Sigue abierto en la terminal?'}; }
  clearTimeout(tarda);
  enVuelo = false;
  if (pendiente !== null) { const v = pendiente; pendiente = null; return lanza(v); }
  recibe(r, vivo, suyas);
}
function recibe(r, vivo, suyas) {            // `suyas`: las líneas del programa que se mandó
  lineaMal = marca(0, 'linea-mal', lineaMal); $('entrada').classList.remove('pide'); marcaOjo([]);
  const viejo = si => $('app').classList.toggle('viejo', si);                  // lo que se ve es de la última versión que corrió
  if (r.fallo) { viejo(true); return di(r.fallo, 'mal'); }
  if (r.falta) { viejo(true); $('entrada').classList.add('pide'); Casos.pliega(false); return di(r.falta, 'ojo'); }      // una clase de LeetCode sin nada que darle
  if (r.juez_mal) { viejo(true); return di(r.juez_mal, 'mal'); }
  if (r.no_compila) {
    const {mensaje, original} = r.no_compila, linea = ahora(r.no_compila.linea, suyas), aMedias = vivo && cm.hasFocus() && Math.abs(linea - 1 - cm.getCursor().line) <= 1;
    viejo(true);
    if (aMedias) return di('Línea ' + linea + ' a medias');                    // aún la está escribiendo: sin alarmas
    lineaMal = marca(linea, 'linea-mal', lineaMal);
    di(linea ? 'No compila. Línea ' + linea + ': ' + mensaje : 'No compila: ' + mensaje, 'mal');
    $('estado').title = original;
    return;
  }
  const t = r.traza, dice = avisa;
  avisa = '';
  viejo(false);
  corregidas(t); asas = suyas;
  cargando = true;
  Visor.cargar(t, vivo ? 'final' : 'inicio', elegidas);
  cargando = false;
  ultima = t; marcaOjo(t.avisos || [], vivo);
  dictamina(Casos.recibe({salida: t.salida, error: t.error, juez: t.juez, lectura: t.lectura, callado: !!t.origen && !t.salida.trim()}, r.casos, r.pegas), dice, true);
}
let ultima = null;                           // la última traza que ha llegado del programa abierto
let resuelto = {};                           // {codigo, e, dice}: el último programa que ha pasado todos los casos
/** Cómo ha ido, en una línea. `cuenta`: cuántos casos salen bien y cuántos mal. `dice`: lo que hay que decir si va mal. `recien`: se acaba de ejecutar. */
function dictamina(cuenta, dice, recien) {
  $('caso-linea').hidden = !cuenta.mal || !!doc.juez || !Casos.esperadas().some(x => x.trim());      // hay que saber qué tiene que salir
  const t = ultima, van = cuenta.bien + cuenta.mal, entrada = t.lectura || {}, noLee = Casos.noLee(t.lectura), frase = s => s[0].toUpperCase() + s.slice(1);
  if (t.error) {
    lineaMal = marca(ahora(t.error.linea), 'linea-mal', lineaMal);
    const yaLoDice = t.error.linea === entrada.falta && !entrada.pone && !entrada.grande;
    di(conOjo((t.error.linea ? 'Línea ' + t.error.linea + ': ' : '') + punto(t.error.mensaje, noLee && !yaLoDice && frase(noLee)), [t.error.linea, ...[...t.error.mensaje.matchAll(/línea (\d+)/gi)].map(m => +m[1])].map(l => ahora(l))), ['timeout', 'TimeoutError', 'entrada'].includes(t.error.tipo) ? 'ojo' : 'mal');
    if (t.error.original) $('estado').title += '\n' + t.error.original;
  } else if (t.truncada) di(conOjo(punto(noLee && frase(noLee), 'Se ven los ' + t.pasos.length + ' primeros pasos: prueba con una entrada más pequeña')), 'ojo');
  else if (t.origen && !t.salida.trim()) di(conOjo(noLee ? frase(noLee) : t.origen.mensaje), 'ojo');      // no ha escrito nada, y se sabe por qué
  else if (cuenta.mal) {
    const porque = !Casos.falla() ? '' : noLee ? ': ' + noLee : entrada.sobra && !(t.origen && t.origen.lee) ? ', y queda entrada sin leer' : t.origen ? '. ' + t.origen.mensaje : t.juez ? '' : '. Prueba con «¿En qué línea está?»';      // si es el caso que se ve
    di(conOjo((dice || (van === 1 ? (t.juez ? 'Al juez no le vale: ' + t.juez.mal : 'La salida no es la esperada') : cuenta.bien + ' de ' + van + ' casos bien')) + porque), 'mal');
  } else if (recien && doc.ejercicio && doc.ejercicio.intento && doc.ejercicio.archivo && van) {
    if (!$('e-prueba').hidden && resuelto.codigo === cm.getValue() && resuelto.e === doc.ejercicio) return di(resuelto.dice, 'bien');      // sigue siendo la misma: ya está dicho
    if (!$('e-prueba').hidden) return di((van > 1 ? 'Los ' + van + ' casos, bien' : t.juez ? 'El juez lo da por bueno' : 'La salida coincide') + '. Pulsa «Comprobar» para probarla con más', 'bien');
    haSalido(doc.ejercicio); di(van > 1 ? 'Resuelto: los ' + van + ' casos, bien' : t.juez ? 'Resuelto: el juez lo da por bueno' : 'Resuelto: la salida coincide', 'bien');
  }
  else if (noLee && !van) di(conOjo(frase(noLee)), 'ojo');
  else if (t.a_ciegas) di('Listo, pero sin los pasos de ' + t.a_ciegas.map(f => f + '()').join(', ') + ': no los puedo seguir', 'ojo');
  else di(conOjo('Listo en ' + t.ms + ' ms' + (van > 1 ? '. Los ' + van + ' casos, bien' : !van ? '' : t.juez ? '. El juez lo da por bueno' : '. La salida coincide')), ojo.length ? 'ojo' : '');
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
  if (!poniendo) { apunta(); pintaCalcula(); }
  if ($('vivo').checked && !ajeno && !poniendo) reloj = setTimeout(() => lanza(true), 350);
}
function empieza() { if ($('vivo').checked) lanza(true); else di('Pulsa Ejecutar'); }

// ── Lenguaje, ejemplos y tamaño ───────────────────────────────────────────────
/** Abre un programa en el editor: {lenguaje, codigo, casos, ejercicio, id si es uno de los guardados, base: cómo venía, busca: lo que ha escrito
 * para buscar un fallo (ver busca.js), juez: el que le contesta, si es interactivo}. */
function abre(d) {
  lenguaje = d.lenguaje === 'python' ? 'python' : 'cpp'; guarda('lenguaje', lenguaje); elegidas = d.ejercicio && !d.ejercicio.intento ? {...d.ejercicio.vistas} : {}; ajeno = null;
  const codigo = String(d.codigo);
  ultima = null;
  doc = {id: d.id || null, base: typeof d.base === 'string' ? d.base : codigo, ejercicio: d.ejercicio || null, busca: d.busca || null, juez: typeof d.juez === 'string' ? d.juez : '', archivo: siguiendo && d.archivo || null, nombre: typeof d.nombre === 'string' ? d.nombre : ''};
  for (const l of ['cpp', 'python']) $('l-' + l).setAttribute('aria-pressed', l === lenguaje);
  cm.setOption('mode', lenguaje === 'cpp' ? 'text/x-c++src' : 'python');
  Casos.pon(d.casos);
  poniendo = true; anota(new Map()); cm.setValue(codigo); poniendo = false;
  cm.clearHistory();
  const hueco = d.id ? -1 : codigo.split('\n').findIndex(l => /^ +$/.test(l));      // donde hay que escribir
  if (hueco >= 0) cm.setCursor(hueco, 99);
  pintaJuez(); apunta(); pintaEjercicio();
}
/** Lo último que se tuvo abierto en un lenguaje o, si no hay nada, lo del principio. */
function ultimo(len) {
  let d = null;
  try { d = JSON.parse(recuerda(len + '.doc', 'null')); } catch (e) { /* no hay nada que se pueda leer */ }
  return {...(d && typeof d.codigo === 'string' ? d : {codigo: INICIO[len], casos: CASOS}), lenguaje: len};
}
/** Pone a salvo lo que hay en el editor. Un ejercicio abierto no es de uno hasta que se cambia. */
function apunta() {
  const codigo = cm.getValue(), casos = Casos.todos();
  if (codigo.trim() && codigo !== doc.base) {
    doc.id = doc.id || Mios.nuevo();
    Mios.guarda({id: doc.id, lenguaje, codigo, casos, ejercicio: doc.ejercicio, busca: doc.busca, juez: doc.juez, nombre: doc.nombre});
  }
  guarda(lenguaje + '.doc', JSON.stringify({...doc, codigo, casos}));
  if (doc.archivo) guarda('archivos', JSON.stringify(Object.fromEntries([...Object.entries(deArchivos()).filter(([r]) => r !== doc.archivo.ruta).slice(-30), [doc.archivo.ruta, casos]])));
}
// ── Un programa que se está escribiendo en otro editor (ver archivo.js) ───────
// Llega cada vez que se guarda. En su archivo no se escribe nunca: lo que se cambie aquí se queda en «Mis programas».
const siguiendo = location.hash === '#archivo';
const deArchivos = () => { try { return JSON.parse(recuerda('archivos', '{}')) || {}; } catch (e) { return {}; } };      // con qué casos se estaba probando cada uno
function llegaArchivo({ruta, nombre, lenguaje: l, codigo}) {
  if (doc.archivo && doc.archivo.ruta === ruta && l === lenguaje) {
    const {left, top} = cm.getScrollInfo(), aqui = cm.getCursor();
    $('a-dice').textContent = doc.id ? 'Se ha guardado. Lo que habías cambiado aquí está en Mis programas' : 'Se vuelve a dibujar cada vez que lo guardas';
    Object.assign(doc, {id: null, base: codigo});
    poniendo = true; cm.setValue(codigo); poniendo = false;
    cm.setCursor(aqui); cm.scrollTo(left, top);
    apunta();
  } else abre({lenguaje: l, codigo, casos: deArchivos()[ruta] || [{entrada: '', esperada: ''}], archivo: {ruta, nombre}, nombre});
  if ($('vivo').checked) lanza(true); else ejecuta();
}
/** El otro lenguaje. Con un ejercicio abierto, ese mismo en el otro: la solución, o la de uno por donde la dejara. Si no, lo último que se tuvo abierto. */
for (const l of ['cpp', 'python']) $('l-' + l).onclick = async () => {
  if (l === lenguaje) return;
  const e = doc.ejercicio, d = ultimo(l), casos = Casos.todos();
  if (e && e.archivo && !fichas.length) await traeFichas().catch(() => {});
  if (!e || d.ejercicio && !!d.ejercicio.intento === !!e.intento && cual(d.ejercicio) === cual(e)) { abre(d); return empieza(); }
  const f = ficha(e), otra = f && en(f, l), juez = doc.juez;
  if (!e.intento) {
    if (otra && otra.lenguaje === l) return abreFicha(otra, casos);
    abre(d); return empieza();
  }
  const mia = intentado(e, l);
  if (mia) { abre(mia); return empieza(); }
  apunta(); lenguaje = l;
  if (otra) return intenta(otra, casos);
  abre({lenguaje: l, codigo: VACIO[l], casos, ejercicio: e, juez}); empieza();
};

// ── El ejercicio que se tiene abierto ─────────────────────────────────────────
// {archivo del corpus, titulo, problema: su enlace, idea: lo que explica el principio de la solución, intento: ¿lo está resolviendo él?}
const deEjemplo = f => [{entrada: f.entrada, esperada: f.juez ? '' : f.salida}];      // si es interactivo no se espera una salida: vale cualquier conversación que le guste al juez
const deFicha = f => ({archivo: f.archivo, titulo: f.titulo, problema: f.problema, original: f.original, tema: f.tema, nivel: f.nivel, idea: f.idea, vistas: f.elegidas});      // vistas: las que se eligieron a mano al escribirlo
/** El que uno ha escrito para resolverlo: en el lenguaje `l` o, si da igual, mejor en el que se está usando. */
function intentado(e, l) {
  const suyos = Mios.todos().filter(m => m.ejercicio && m.ejercicio.intento && cual(m.ejercicio) === cual(e) && m.id !== doc.id);
  return suyos.find(m => m.lenguaje === (l || lenguaje)) || (l ? undefined : suyos[0]);
}
function pintaEjercicio() {
  const e = doc.ejercicio;
  $('archivo').hidden = !doc.archivo; $('a-nombre').textContent = doc.archivo ? doc.archivo.nombre : '';
  $('ejercicio').hidden = !e; $('e-prueba').hidden = true;
  pintaCalcula();
  if (!e) return;
  const enlace = String(e.problema || '');
  $('e-titulo').textContent = e.titulo;
  $('e-enunciado').hidden = !enlace.startsWith('https://'); $('e-enunciado').href = enlace.startsWith('https://') ? enlace : '#'; $('e-enunciado').title = e.original || '';
  const ver = !!e.idea && !e.intento && recuerda('idea', 'si') === 'si';              // con la solución delante se explica; si lo está resolviendo, es una pista
  $('e-pista').hidden = !e.idea; $('e-pista').textContent = e.intento ? 'Pista' : 'Idea'; $('e-idea').textContent = e.idea || ''; $('e-idea').hidden = !ver; $('e-pista').setAttribute('aria-expanded', String(ver));
  pintaSigue();
  $('e-cambia').hidden = !e.archivo; $('e-cambia').textContent = e.intento ? 'Solución' : intentado(e) ? 'Seguir con la mía' : 'Resolverlo yo';
}
$('e-pista').onclick = () => { const ver = $('e-idea').hidden; $('e-idea').hidden = !ver; $('e-pista').setAttribute('aria-expanded', String(ver)); if (!doc.ejercicio.intento) guarda('idea', ver ? 'si' : 'no'); cm.refresh(); };
$('e-cambia').onclick = async () => {
  const e = doc.ejercicio;
  if (!fichas.length) await traeFichas();
  const f = en(ficha(e));
  if (!f) return di('Ese ejercicio ya no está', 'ojo');
  if (e.intento) abreFicha(f); else intenta(f);
};
/** Por dónde se empieza: un main vacío o, si lo que se entrega es una clase, la clase con el primer método por hacer. */
function enBlanco(f) {
  const m = f.lenguaje !== lenguaje ? null : (lenguaje === 'cpp' ? /^class Solution\s*\{\s*public:\n[^{}]*\{/m : /^class Solution\b.*:\n\s+def .*:\n/m).exec(f.codigo);
  return !m ? VACIO[lenguaje] : m[0] + (lenguaje === 'cpp' ? '\n        \n    }\n};\n' : '        ');
}
/** Para resolverlo uno: por donde lo dejó o, si no lo ha empezado, en blanco y con sus casos. */
function intenta(f, casos) {                 // `casos`: viene del otro lenguaje, con los que tenía, y en este no lo ha empezado
  const mia = casos ? null : intentado(f), codigo = enBlanco(f);
  abre(mia || {lenguaje, codigo, casos: casos || deEjemplo(f), juez: f.juez, ejercicio: {...deFicha(f), intento: true}});
  if (mia || codigo === VACIO[lenguaje]) empieza();
  else {                                       // un método sin hacer no devuelve nada: todavía no hay qué ejecutar
    Visor.cargar({formato: 1, lenguaje, codigo: codigo.split('\n'), entrada: '', salida: '', variables: {}, pasos: [{linea: 0, salida: 0, fin: true}], error: null});
    $('badge').textContent = '—'; di('Escribe el método');
  }
  cm.focus();
}
/** Como entregarla en el juez, pero si falla con algo se ve con qué: el más pequeño de los casos que no salen. */
$('e-prueba').onclick = async () => {
  const e = doc.ejercicio, codigo = cm.getValue();
  $('e-prueba').disabled = true; di('Probándola con más casos…');
  const r = await pide('/api/probar', {lenguaje, codigo, archivo: e.archivo}).catch(() => ({fallo: 'El visualizador no responde. ¿Sigue abierto en la terminal?'}));
  $('e-prueba').disabled = false;
  if (doc.ejercicio !== e || cm.getValue() !== codigo) return;                  // ha seguido escribiendo, o ha abierto otra cosa
  if (r.fallo || r.no_compila || r.falta || r.juez_mal) return recibe(r, false, lineas());
  if (!r.falla) { haSalido(e); resuelto = {codigo, e, dice: 'Resuelto: ' + r.probados + ' casos, todos bien'}; return di(resuelto.dice, 'bien'); }
  Casos.mete(r.falla); apunta();
  avisa = 'Con este caso no sale';
  lanza(true);
};
const conLoAbierto = {
  pide,
  actual() {
    const e = doc.ejercicio, f = e && en(ficha(e)), modelo = f && !f.juez ? f.entrada : Casos.todos().map(c => c.entrada).reduce((a, b) => b.length > a.length ? b : a, '');      // cómo es una entrada se ve en el ejemplo, o en la más larga: la que falla suele ser muy pequeña
    return {lenguaje, codigo: cm.getValue(), entrada: modelo, ejercicio: e && {titulo: e.titulo, problema: e.problema}, conSolucion: f && f.autor === 'ejemplo' ? f.archivo : null, puesto: !!(e && e.puesto), busca: doc.busca, juez: doc.juez, mal: Casos.falla()};
  },
  /** Qué ejercicios podrían ser lo que hay escrito. `soloNombres`: los que hay para elegir, sin preguntar nada. */
  async parece(soloNombres) {
    if (!fichas.length) await traeFichas();
    const nombre = f => f.titulo + '. ' + [f.original, (/^https:\/\/cses\.fi\/problemset\/task\/(\d+)/.exec(f.problema) || [])[1]].filter(Boolean).join(', ');
    const todas = ejercicios().filter(f => f.autor === 'ejemplo' && !f.juez).map(f => [nombre(f), f]);
    if (soloNombres) return {todas};
    const r = await pide('/api/cual', {codigo: cm.getValue(), casos: Casos.todos().map(c => [c.entrada, c.esperada])});
    return {fichas: (r.fichas || []).map(a => en(ficha({archivo: a}))).filter(Boolean), por: r.por, todas};
  },
  /** Ya se sabe qué ejercicio es el programa suelto que hay abierto. Con null, no era ese. */
  es(f) { doc.ejercicio = f ? {...deFicha(f), vistas: {}, intento: true, puesto: true} : null; pintaEjercicio(); apunta(); },
  guarda(busca) { doc.busca = busca; apunta(); },
  falla(r) {
    if (!r.falla) return recibe(r, false, lineas());
    Casos.mete({entrada: r.falla.entrada, esperada: r.falla.esperada || ''}); apunta();
    avisa = 'Con esta entrada falla';
    lanza(true);
  },
};
Busca.montar(conLoAbierto); Mide.montar(conLoAbierto);
Retoques.montar({...conLoAbierto, casos: () => Casos.todos().map(c => [c.entrada, c.esperada]), archivo: () => doc.ejercicio && doc.ejercicio.intento && doc.ejercicio.archivo || '', ve: alaLinea});

// ── Problemas interactivos ────────────────────────────────────────────────────
// El juez es otro programa, de Python: ver charla.py. Aquí solo se escribe, y se manda con el código.
const JUEZ = '# Lee con input() lo que escribe tu programa. Lo que pone con print() es lo que él lee.\nescondido = int(entrada.split()[0])\nfor _ in range(35):\n    que, x = input().split()\n    if que == "!":\n        assert int(x) == escondido, "no era ese número"\n        break\n    print("YES" if escondido > int(x) else "NO")\nelse:\n    assert False, "demasiadas preguntas"\n';
let cmJuez = null;
function pintaJuez() {
  const si = !!doc.juez;
  $('caja-espera').hidden = $('caso-mide').hidden = si; $('caja-juez').hidden = !si;
  $('r-entrada').textContent = si ? 'Lo que solo sabe el juez' : 'Entrada';
  $('entrada').placeholder = si ? 'El número escondido, por ejemplo' : 'Pega aquí el ejemplo del enunciado, entero si quieres';
  if (!si) return;
  if (!cmJuez) {
    cmJuez = CodeMirror($('juez'), {mode: 'python', theme: 'caus', indentUnit: 4, matchBrackets: true, autoCloseBrackets: true, extraKeys: cm.getOption('extraKeys')});
    cmJuez.on('beforeChange', alPegar);
    cmJuez.on('change', (_, c) => { if (c.origin !== 'setValue') { doc.juez = cmJuez.getValue() || ' '; cambia(); } });
  }
  if (cmJuez.getValue() !== doc.juez) cmJuez.setValue(doc.juez);
  cmJuez.refresh();
}
$('juez-pon').onclick = ev => { ev.preventDefault(); doc.juez = JUEZ; pintaJuez(); cambia(); };
$('juez-quita').onclick = () => { doc.juez = ''; pintaJuez(); cambia(); };
/** Con la solución delante, se puede saber qué debería salir con cualquier entrada. */
function pintaCalcula() {
  const e = doc.ejercicio, c = Casos.actual();
  $('e-calcula').hidden = !(e && e.archivo && !doc.juez && c.entrada.trim() && !c.esperada.trim()); $('juez-pon').hidden = !!(e && e.archivo);
}
$('e-calcula').onclick = async ev => {
  ev.preventDefault();
  const caso = Casos.actual(), entrada = caso.entrada;
  $('e-calcula').disabled = true;
  try {
    if (!fichas.length) await traeFichas();
    const f = en(ficha(doc.ejercicio));
    if (!f || f.autor !== 'ejemplo') return di('La solución es de otra persona: ábrela y ejecútala tú', 'ojo');
    const {traza: t} = await pide('/api/trazar', {lenguaje: f.lenguaje, codigo: f.codigo, entrada, vivo: false});
    if (!t || t.error) return di('La solución falla con esa entrada: ¿tiene la forma que pide el enunciado?', 'ojo');
    if (Casos.actual() === caso && caso.entrada === entrada) Casos.espera(t.salida);
  } finally { $('e-calcula').disabled = false; }
};

// Los ejercicios, por temas. Al buscar se mira en todos.
const NOMBRE = Object.fromEntries(Visor.dibujos().map(d => [d.id, d.nombre]));
const sinTildes = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), PUNTOS = {1: 'Para empezar', 2: 'Intermedio', 3: 'Avanzado'};
let fichas = [], grupos = new Map(), temas = [], ruta = {}, tema = recuerda('tema', 'pasos');
async function traeFichas() {
  ({fichas = [], temas = [], ruta = {}} = await pide('/api/corpus'));
  grupos = new Map();
  for (const f of fichas) grupos.set(f.grupo, {...grupos.get(f.grupo), [f.lenguaje]: f});
}
// Un ejercicio puede tener dos fichas, una por lenguaje: es uno solo, y se enseña en el que se está usando.
const ficha = e => e && e.archivo ? fichas.find(f => f.archivo === e.archivo) : undefined;
const en = (f, l = lenguaje) => f && ((grupos.get(f.grupo) || {})[l] || f);
/** Qué ejercicio es, dé igual el lenguaje: el del corpus o, si llegó de fuera, su enlace. */
const cual = e => (ficha(e) || {}).grupo || e.archivo || e.problema || e.titulo;
const ejercicios = () => fichas.filter(f => en(f) === f), lenguajes = f => ['cpp', 'python'].filter(l => (grupos.get(f.grupo) || {})[l]);
/** Los de un tema, en orden: primero los de docs/ruta.md y luego los demás. `nota`: qué se aprende con cada uno de los primeros. */
function deTema(t) {
  const nota = new Map(((ruta[t] || {}).ejercicios || []).map(([archivo, dice]) => [cual({archivo}), dice])), suyos = ejercicios().filter(f => f.tema === t);
  return {camino: [...nota.keys()].map(g => suyos.find(f => f.grupo === g)).filter(Boolean), resto: suyos.filter(f => !nota.has(f.grupo)), nota};
}
/** El que toca después: el siguiente del camino, aunque sea ya de otro tema o, si no es de los del camino, el siguiente de los demás. */
function siguiente(e) {
  const {resto} = deTema(e.tema), camino = temas.flatMap(([t]) => deTema(t).camino), i = camino.findIndex(f => f.grupo === cual(e)), j = resto.findIndex(f => f.grupo === cual(e));
  return i >= 0 ? camino[i + 1] : j >= 0 ? resto[j + 1] : undefined;
}
async function pintaSigue() {
  const e = doc.ejercicio;
  $('e-sigue').hidden = true;
  if (!e || !e.archivo) return;
  if (!fichas.length) await traeFichas().catch(() => {});
  if (doc.ejercicio !== e) return;
  const f = siguiente(e), suya = ficha(e);
  if (!e.intento) $('e-cambia').textContent = intentado(e) ? 'Seguir con la mía' : 'Resolverlo yo';      // ya se sabe cuáles son el mismo ejercicio
  if (f) { $('e-sigue').hidden = false; $('e-sigue').title = f.titulo; }
  $('e-prueba').hidden = !(e.intento && suya && suya.casos);
}
$('e-sigue').onclick = () => { const e = doc.ejercicio, f = e && siguiente(e); if (f) e.intento ? intenta(f) : abreFicha(f); };

// Los que ya le han salido, para que vea por dónde va.
const hecho = (f, r) => lenguajes(f).some(l => r.has(en(f, l).archivo));
const resueltos = () => { try { return new Set(JSON.parse(recuerda('resueltos', '[]'))); } catch (e) { return new Set(); } };
function haSalido(e) { const r = resueltos(); if (!r.has(e.archivo)) guarda('resueltos', JSON.stringify([...r, e.archivo])); }

const cuando = t => { const d = new Date(t), hoy = d.toDateString() === new Date().toDateString(); return hoy ? 'hoy, ' + d.toLocaleTimeString('es', {hour: '2-digit', minute: '2-digit'}) : d.toLocaleDateString('es', {day: 'numeric', month: 'long'}); };
const borrados = new Map();
function pintaLista() {
  const palabras = sinTildes($('busca').value).split(/\s+/).filter(Boolean), nombreTema = Object.fromEntries(temas), hechos = resueltos(), mios = Mios.todos(), cumple = t => palabras.every(p => sinTildes(t).includes(p)), len = l => l === 'cpp' ? 'C++' : 'Python';
  if (!borrados.size && (tema === 'mios' ? !mios.length : !fichas.some(f => f.tema === tema))) tema = (fichas[0] || {}).tema;
  const texto = f => [f.titulo, f.original, f.autor, f.archivo, nombreTema[f.tema] || '', ...lenguajes(f).flatMap(l => [len(l), l]), ...Object.values(f.vistas).map(v => NOMBRE[v] || '')].join(' ');
  const boton = (id, nombre, n, van) => '<button type="button" data-t="' + id + '" aria-pressed="' + (!palabras.length && id === tema) + '">' + esc(nombre) + '<i>' + (van ? van + ' de ' : '') + n + '</i></button>';
  $('temas').innerHTML = (mios.length || borrados.size ? boton('mios', 'Mis programas', mios.length) : '') +
    temas.map(([id, nombre]) => { const suyas = ejercicios().filter(f => f.tema === id); return suyas.length ? boton(id, nombre, suyas.length, suyas.filter(f => hecho(f, hechos)).length) : ''; }).join('');
  const suyos = (palabras.length ? mios.filter(m => cumple('mis programas ' + Mios.titulo(m) + ' ' + len(m.lenguaje))) : tema === 'mios' ? mios : []).map(m =>
    '<li class="mio"><button type="button" data-m="' + esc(m.id) + '"><b>' + esc(Mios.titulo(m) || 'Sin título') + '</b><span class="len">' + len(m.lenguaje) + '</span><small>' + cuando(m.cuando) + (Mios.titulo(m) ? '' : ' <code>' + esc(Mios.muestra(m)) + '</code>') + '</small></button><button type="button" class="quita" data-q="' + esc(m.id) + '" title="Borrar" aria-label="Borrar ' + esc(Mios.titulo(m) || 'este programa') + '">✕</button></li>');
  const idos = palabras.length || tema !== 'mios' ? [] : [...borrados.values()].map(m => '<li class="ido">Borrado: ' + esc(Mios.titulo(m) || 'un programa sin título') + '<button type="button" class="b" data-v="' + esc(m.id) + '">Deshacer</button></li>');
  const frase = palabras.join(' '), entera = f => sinTildes(f.titulo + '\n' + f.original).includes(frase);      // el que se llama justo así, delante
  const encontrados = () => { const v = ejercicios().filter(f => cumple(texto(f))); return [...v.filter(entera), ...v.filter(f => !entera(f))]; };
  const {camino, resto, nota} = palabras.length ? {camino: [], resto: encontrados(), nota: new Map()} : deTema(tema), r = ruta[tema];
  const fila = f => '<li><button type="button" data-a="' + esc(f.archivo) + '"><b>' + esc(f.titulo) + (hecho(f, hechos) ? '<i class="hecho" title="Ya te ha salido"> ✓</i>' : '') + (f.original ? ' <span class="orig" lang="en">' + esc(f.original) + '</span>' : '') + '</b><span class="len">' + lenguajes(f).map(len).join(', ') + '</span><small>' +
    (palabras.length ? esc(nombreTema[f.tema] || '') + '. ' : '') + '<i class="nivel n' + f.nivel + '" title="' + PUNTOS[f.nivel] + '">' + (nota.has(f.grupo) ? '' : PUNTOS[f.nivel]) + '</i>' + (nota.has(f.grupo) ? conCodigo(nota.get(f.grupo)) : '') + (f.autor === 'ejemplo' ? '' : ', de ' + esc(f.autor)) + '</small></button></li>';
  $('lista').innerHTML = [...(camino.length ? ['<li class="saber">' + r.texto.map(p => '<p>' + conCodigo(p) + '</p>').join('') + '<p>Para leer más, ' + esc(r.libro) + ' del <a href="https://cses.fi/book/" target="_blank" rel="noopener">libro de CSES</a>.</p></li>', '<li class="grupo">Para aprenderlo, en este orden</li>'] : []),
    ...camino.map(fila), ...(camino.length && resto.length ? ['<li class="grupo">Para practicar</li>'] : []), ...idos, ...suyos, ...resto.map(fila)].join('') || '<p>Nada con ese nombre.</p>';
}
const conCodigo = t => esc(t).replace(/`([^`]+)`/g, '<code>$1</code>');
$('b-ejemplos').onclick = async () => {
  $('busca').value = ''; borrados.clear();
  $('d-ejemplos').showModal();
  await traeFichas();
  pintaLista();
};
$('busca').oninput = pintaLista;
$('temas').onclick = e => { const b = e.target.closest('button'); if (b) { tema = b.dataset.t; guarda('tema', tema); $('busca').value = ''; pintaLista(); $('lista').scrollTop = 0; } };
$('b-blanco').onclick = () => { $('d-ejemplos').close(); abre({lenguaje, codigo: INICIO[lenguaje], casos: CASOS}); empieza(); cm.focus(); };
$('lista').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  const {a, m, q, v} = b.dataset;
  if (a) { const f = fichas.find(x => x.archivo === a); $('d-ejemplos').close(); return f && abreFicha(f); }
  if (m) { const d = Mios.todos().find(x => x.id === m); $('d-ejemplos').close(); if (d) { abre({...d, base: ''}); empieza(); cm.focus(); } return; }
  if (q) { borrados.set(q, Mios.borra(q)); if (doc.id === q) { doc.id = null; doc.base = cm.getValue(); } }
  if (v) { Mios.guarda(borrados.get(v)); borrados.delete(v); }
  pintaLista();
};
function abreFicha(f, casos) {
  abre({lenguaje: f.lenguaje, codigo: f.codigo, casos: casos || deEjemplo(f), juez: f.juez, ejercicio: deFicha(f)});
  ajeno = f.autor === 'ejemplo' ? null : f.autor;                              // el código de otra persona no se ejecuta solo
  if (!ajeno) return lanza(false);
  di('Sin ejecutar');
  $('app').classList.remove('viejo');
  $('right').innerHTML = '<div class="aviso"><h2>Este código es de ' + esc(ajeno) + '</h2><p>Se va a ejecutar en tu ordenador, con tus permisos. Léelo antes y, si te convence, adelante.</p><button type="button" class="b fuerte">Ejecutar</button></div>';
  $('right').querySelector('button').onclick = ejecuta;
}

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
        await traeFichas();                                                    // por si está hecho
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
  const f = p.url && en(fichas.find(x => x.problema === p.url)), ejercicio = {...(f ? deFicha(f) : {}), titulo: p.titulo, problema: p.url, intento: true};
  const juez = !p.interactivo ? '' : (f && f.juez) || JUEZ, casos = juez && f && f.juez ? deEjemplo(f) : p.casos;
  if (deCero) { abre({lenguaje, codigo: VACIO[lenguaje], casos, juez, ejercicio}); cm.focus(); }
  else { doc.ejercicio = ejercicio; doc.juez = juez; Casos.pon(casos); pintaJuez(); pintaEjercicio(); }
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
/** Lo que dice el comentario con el que empieza el programa, si empieza con uno. */
function primerComentario() {
  const m = /^\s*(?:\/\*([^]*?)\*\/|((?:[ \t]*(?:\/\/|#(?! *(?:include|define|pragma|ifn?def|!))).*\n)+))/.exec(cm.getValue() + '\n');
  return m ? (m[1] || m[2]).split('\n').map(x => x.replace(/^\s*(?:\/\/+|#+|\*+)?/, '').trim()).filter(Boolean).join(' ') : '';
}
function datos() {
  return {lenguaje, codigo: cm.getValue(), juez: doc.juez, entrada: Casos.entrada(), titulo: $('f-titulo').value, problema: $('f-problema').value.trim(), idea: $('f-idea').value, tema: $('f-tema').value, nivel: $('f-nivel').value, autor: $('f-autor').value.trim(),
    vistas: Object.fromEntries([...$('f-vistas').querySelectorAll('select')].map(s => [s.dataset.v, s.value]))};
}
$('b-contribuye').onclick = () => {
  if (!Visor.pasos().length) return di('Primero, que funcione: escribe la solución y ejecútala', 'ojo');
  const v = Visor.vistas();
  $('f-vistas').innerHTML = Object.keys(v).map(n => '<label class="vfila"><code>' + esc(n) + '</code><select data-v="' + esc(n) + '">' +
    Visor.opciones(n).map(o => '<option value="' + o + '"' + (o === v[n] ? ' selected' : '') + '>' + esc(NOMBRE[o] || 'No mostrar') + '</option>').join('') + '</select></label>').join('') || '<p>Esta solución no usa estructuras que se puedan elegir.</p>';
  $('f-autor').value = recuerda('autor', ''); $('f-idea').value = primerComentario() || $('f-idea').value;
  if (doc.ejercicio) for (const [id, k] of [['f-titulo', 'titulo'], ['f-problema', 'problema'], ['f-tema', 'tema'], ['f-nivel', 'nivel']]) if (doc.ejercicio[k]) $(id).value = doc.ejercicio[k];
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
  $('f-nota').textContent = (r.cabe ? 'GitHub se abre con el archivo ya escrito.' : 'Es largo y no cabe en el enlace: al pulsar se copia, y lo pegas en la página de GitHub que se abre.') +
    ' Si es la primera vez, pulsa «Fork this repository». Después, «Commit changes…», «Propose changes» y «Create pull request».';
  $('ficha').hidden = true; $('f-hecha').hidden = false;
};
$('f-atras').onclick = () => { $('ficha').hidden = false; $('f-hecha').hidden = true; };
$('f-enlace').onclick = () => { if (preparada && !preparada.cabe) navigator.clipboard.writeText(preparada.texto).catch(() => $('f-copia').click()); };
$('f-copia').onclick = async () => { try { await navigator.clipboard.writeText(preparada.texto); $('f-nota').textContent = 'Copiado.'; } catch (e) { getSelection().selectAllChildren($('f-texto')); $('f-nota').textContent = 'Cópialo desde aquí abajo: ya está seleccionado.'; } };
$('f-guarda').onclick = async () => { const r = await pide('/api/guardar', datos()); $('f-nota').textContent = r.guardado ? 'Guardado en ' + r.guardado + '. Ahora, con git, súbelo a tu fork: en CONTRIBUTING.md está paso a paso.' : (r.mal || [r.fallo]).join(' '); };

// ── Llevarse la animación ─────────────────────────────────────────────────────
$('b-baja').onclick = async () => {
  if (!Visor.pasos().length) return di('Primero, que funcione: escribe el programa y ejecútalo', 'ojo');
  const titulo = doc.ejercicio ? doc.ejercicio.titulo : Mios.titulo({codigo: cm.getValue()}) || 'Mi programa';
  $('b-baja').disabled = true;
  const r = await pide('/api/pagina', {lenguaje, codigo: cm.getValue(), juez: doc.juez, entrada: Casos.entrada(), titulo, vistas: Visor.elegidas()}).catch(() => ({fallo: 'El visualizador no responde. ¿Sigue abierto en la terminal?'}));
  $('b-baja').disabled = false;
  if (!r.html) return di(r.fallo, 'mal');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([r.html], {type: 'text/html'}));
  a.download = (sinTildes(titulo).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'programa') + '.html';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  di('Descargada: ' + a.download, 'bien');
};

$('b-ayuda').onclick = () => $('d-ayuda').showModal();

// ── En marcha ─────────────────────────────────────────────────────────────────
Visor.montar({
  vacio: 'Todavía no hay nada que dibujar: sigue escribiendo.',
  hueco, alValorar: anota,
  alPintar(p) {
    const l = ahora(p.aqui);
    lineaPaso = marca(l, 'linea-paso', lineaPaso);
    lineaSigue = marca(p.fin || p.linea === p.aqui ? 0 : ahora(p.linea), 'linea-sigue', lineaSigue);
    if (!cargando && l) cm.scrollIntoView({line: l - 1, ch: 0}, 60);      // al recargar en vivo no se mueve el texto
  },
  alElegir(n, id) { elegidas = Visor.elegidas(); aprende(n, id); },
});
$('vivo').checked = recuerda('vivo', 'si') === 'si';
$('vivo').onchange = () => { guarda('vivo', $('vivo').checked ? 'si' : 'no'); cambia(); };
$('b-ejecuta').onclick = ejecuta;
Casos.montar(ejecutar => {
  if (ejecutar) return cambia();
  apunta(); pintaCalcula();
  if (!ultima || enVuelo || $('app').classList.contains('viejo')) return;
  delete ultima.origen; dictamina(Casos.cuenta());                              // solo ha cambiado lo que se espera…
  if (Casos.falla()) cambia();                                                  // …y si no es lo que sale, hay que mirar por qué
}, CASOS[0].entrada, recuerda('casos', 'si') === 'no', plegado => { guarda('casos', plegado ? 'no' : 'si'); cm.refresh(); if (cmJuez) cmJuez.refresh(); });
$('caja-entrada').onkeydown = e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); ejecuta(); } };
cm.on('change', cambia);
cm.getWrapperElement().addEventListener('mouseover', e => {      // al pasar por una de esas líneas, por qué está marcada
  const l = e.target.closest('.linea-ojo'), a = l && ojo.find(x => cm.getLineNumber(x.asa) === cm.lineAtHeight(e.clientY, 'client'));
  if (l) l.title = a ? a.mensaje[0].toUpperCase() + a.mensaje.slice(1) : '';
});
cm.on('cursorActivity', () => { lineaCursor = marca(cm.getCursor().line + 1, 'linea-cursor', lineaCursor); });
cm.on('gutterClick', (c, l) => {             // pulsar un número de línea lleva a la siguiente vez que corre
  if (!Visor.pasos().length) return;
  const i = Visor.pasoEn(asas.indexOf(cm.getLineHandle(l)) + 1);
  if (i < 0) return di('La línea ' + (l + 1) + ' no hace nada que se vea en esta ejecución', 'ojo');
  Visor.parar(); Visor.ir(i);
});
if (recuerda('ancho', '')) ancho(parseFloat(recuerda('ancho', '45')));
new MutationObserver(() => cm.refresh()).observe($('left'), {attributes: true, attributeFilter: ['hidden']});
abre(ultimo(lenguaje));
empieza();
cm.focus();
escucha();
if (siguiendo) Archivo.sigue({pide, llega: llegaArchivo, no: porque => di(porque, 'ojo')});
})();
