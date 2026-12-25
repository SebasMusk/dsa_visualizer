/* Nodos unidos por punteros (listas enlazadas, árboles, treaps, tries) y tries guardados en una matriz. */
{
const {RC, BASE, ARISTA, igual, texto, corta, activos, evalua} = Visor.util;
const VUELTA = /^(p|pa|par|parent|padre|father|up|prev|ant|anterior|link|fail|suf|suffix|sufl|enlace|back)$/i;     // no marcan la forma del dibujo
const IZQ = /^(l|lc|left|izq|izquierda|hi)$/i, DER = /^(r|rc|right|der|derecha|hd)$/i;
const DATO = ['val', 'value', 'valor', 'key', 'clave', 'x', 'v', 'data', 'dato', 'info', 'ch', 'c', 'name', 'nombre', 'id', 'num'];
const deDict = n => n.t === 'dict';                      // trie hecho con diccionarios: cada clave es una letra
const esRef = x => x !== null && typeof x === 'object' && !Array.isArray(x) && '@' in x;

function campos(n) {                          // separa los datos de los punteros de un nodo
  const datos = [], hijos = [], vuelta = [];
  for (const [k, v] of Object.entries(n.c)) {            // hijo: [rótulo, nodo, ¿es un campo suelto (l, r, next)?]
    if (esRef(v) && deDict(n)) hijos.push([k, String(v['@']), false]);
    else if (esRef(v)) (VUELTA.test(k) ? vuelta : hijos).push([k, String(v['@']), true]);
    else if (v === null) { if (!VUELTA.test(k)) hijos.push([k, null, true]); }
    else if (Array.isArray(v) && v.some(x => esRef(x) || x === null) && v.every(x => esRef(x) || x === null)) v.forEach((x, i) => { if (x) hijos.push([v.length === 26 ? String.fromCharCode(97 + i) : v.length === 2 ? String(i) : k + i, String(x['@'])]); });
    else if (typeof v === 'object' && !Array.isArray(v) && Object.values(v).length && Object.values(v).every(esRef)) for (const [i, x] of Object.entries(v)) hijos.push([i, String(x['@'])]);
    else if (typeof v !== 'object' || Array.isArray(v) && v.length && v.length <= 6 && v.every(x => typeof x !== 'object')) datos.push([k, v]);
  }
  datos.sort((a, b) => (DATO.indexOf(a[0]) + 1 || 99) - (DATO.indexOf(b[0]) + 1 || 99));
  return {datos, hijos, vuelta};
}

// Una lista de cabezas: cada casilla lleva a una lista enlazada, como en una tabla hash con cadenas o en los vecinos de
// cada vértice. Se dibuja la tabla de arriba abajo, y cada cadena hacia la derecha.
const objeto = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const cabeza = x => esRef(x) ? String(x['@']) : objeto(x) ? cabeza(Object.values(x).find(esRef)) : null;
const cabe = x => x === null || esRef(x) || objeto(x) && Object.values(x).filter(y => y === null || esRef(y)).length === 1;      // Node* t[N], o struct {Node* cabeza;} t[N]
const FILAS = 12;
function conTabla(nodos, vars, hijosDe, ids, W, w, h, solo) {          // `solo`: de una tabla grande, solo las casillas con algo
  const hay = Object.entries(vars).filter(([, v]) => Array.isArray(v) && v.length > 1 && v.every(cabe) && v.some(x => nodos[cabeza(x)]));
  if (hay.length !== 1) return null;
  const [nombre, v] = hay[0], visto = new Set(), pos = new Map(), filas = [], ancho = Math.max(30, 14 + 8 * String(v.length - 1).length), cuantas = solo ? v.filter(x => cabeza(x) !== null).length : v.length;
  const paso = h + (44 + (cuantas + 1) * (h + 20) <= 520 ? 20 : 10);  // con sitio para los nombres que van encima
  let larga = 0;
  for (let i = 0; i < v.length; i++) {
    const lleva = cabeza(v[i]), y = 30 + h / 2 + filas.length * paso;
    if (lleva === null && solo) continue;
    if (visto.has(lleva)) return null;                                 // dos casillas llevan a la misma cadena: no es esto
    let n = 0;
    for (let k = lleva; k && nodos[k] && !visto.has(k); k = hijosDe(k)[0]) { visto.add(k); pos.set(k, {x: 74 + ancho + w / 2 + n++ * (w + 34), y}); }
    larga = Math.max(larga, n);
    filas.push({i, lleva, x: 44 + ancho / 2, y});
  }
  const caben = Math.floor((W - 74 - ancho) / (w + 34)), otros = ids.filter(i => !visto.has(i));
  otros.forEach((k, j) => pos.set(k, {x: 74 + ancho + w / 2 + j % caben * (w + 34), y: 44 + h / 2 + (filas.length + Math.floor(j / caben)) * paso}));      // los que aún no cuelgan de ninguna
  const alto = 44 + (filas.length + (otros.length ? Math.ceil(otros.length / caben) : 0)) * paso;
  if (larga > caben) return null;
  return v.length <= FILAS && alto <= 520 || solo && alto <= 520 ? {nombre, filas, ancho, E: {pos, alto}} : solo ? null : conTabla(nodos, vars, hijosDe, ids, W, w, h, true);
}

/** Las variables, con las que son la posición de un nodo guardado en unas listas (la p de izq[p]) vueltas punteros a él. */
function apuntan({vars, infoDe, paso}, nodos) {
  if (!infoDe || !Object.keys(vars).some(n => infoDe(n).nodo)) return vars;
  const ref = x => Number.isInteger(x) && nodos[x] ? {'@': x} : null;
  return Object.fromEntries(Object.entries(vars).map(([n, v]) => [n, !infoDe(n).nodo ? v : !activos({n: infoDe(n).nodo}, paso).length ? null : Array.isArray(v) ? v.map(ref) : ref(v)]));
}
function disposicion(nodos, vars, W) {
  const ids = Object.keys(nodos).sort((a, b) => a - b), C = Object.fromEntries(ids.map(i => [i, campos(nodos[i])]));
  const ref = {}, entrantes = new Set(), simples = new Set(), binario = new Set();
  let multiple = false;
  for (const i of ids) {
    for (const [k, h, campo] of C[i].hijos) {
      if (h !== null && h !== i) entrantes.add(h);
      if (!campo) multiple = true;                       // hijos en un map o en un array: es un trie o similar
      else if (IZQ.test(k) || DER.test(k)) binario.add(k); else simples.add(k);
    }
    if (C[i].hijos.filter(h => h[1] !== null).length > 1) multiple = true;
  }
  const senala = (x, n) => { if (esRef(x) && nodos[x['@']]) (ref[x['@']] = ref[x['@']] || []).push(n); };
  for (const [n, v] of Object.entries(vars)) if (Array.isArray(v) && v.length <= 40) v.forEach((x, i) => senala(x, n + '[' + i + ']')); else senala(v, n);
  const enlazada = !multiple && !binario.size && simples.size <= 1;
  const cajas = {};
  let w = 34, filas = 1;
  for (const i of ids) {
    const [p, ...o] = C[i].datos, L = [p ? (typeof p[1] === 'boolean' ? p[1] ? '✓' : '·' : corta(texto(p[1]), 8)) : '·', ...o.slice(0, 3).map(([k, v]) => corta(k, 5) + ' ' + corta(texto(v), 6))];
    cajas[i] = L; filas = Math.max(filas, L.length); w = Math.max(w, ...L.map((t, j) => 14 + t.length * (j ? 6.8 : 8)));
  }
  const h = 14 * filas + 14, hijosDe = i => C[i].hijos.map(x => x[1]).filter(x => x !== null && nodos[x]);
  const tabla = enlazada && simples.size ? conTabla(nodos, vars, hijosDe, ids, W, w, h) : null;
  if (tabla) return {ids, C, ref, cajas, w, h, E: tabla.E, enlazada, binario: false, tabla};
  const largo = i => { const v = new Set(); for (let k = i; k && !v.has(k); k = hijosDe(k)[0]) v.add(k); return v.size; };
  let raices = ids.filter(i => !entrantes.has(i));
  if (enlazada) raices.sort((a, b) => !!nodos[a].fuera - !!nodos[b].fuera || !ref[a] - !ref[b] || largo(b) - largo(a));      // primero, las cadenas que alguien tiene cogidas
  const bloques = [], visto = new Set();
  const pon = i => {
    const b = binario.size ? Colocar.binario(i, k => (C[k].hijos.find(x => IZQ.test(x[0])) || [])[1], k => (C[k].hijos.find(x => DER.test(x[0])) || [])[1]) : Colocar.arbol(i, hijosDe);
    const nuevos = [...b.pos.keys()].filter(k => !visto.has(k)).sort((p, q) => b.pos.get(p).y - b.pos.get(q).y);
    if (!nuevos.length) return;
    if (enlazada) { const m = Math.max(2, Math.floor((W - 20) / (w + 34))); nuevos.forEach((k, j) => b.pos.set(k, {x: j % m, y: Math.floor(j / m)})); b.w = Math.min(m, nuevos.length) - 1; b.h = Math.floor((nuevos.length - 1) / m); }
    for (const k of [...b.pos.keys()]) if (visto.has(k)) b.pos.delete(k); else visto.add(k);
    bloques.push(b);
  };
  raices.forEach(pon);
  for (const i of ids) if (!visto.has(i)) pon(i);
  const E = Colocar.encajar(bloques, W, {dx: enlazada ? w + 34 : binario.size ? w * .62 + 12 : w + 14, dy: h + (enlazada ? 34 : 30), r: w / 2, maxH: 460, arriba: 22, abajo: h / 2 - w / 2 + 14, hueco: enlazada ? 46 : 20, minimo: .5});
  return {ids, C, ref, cajas, w, h, E, enlazada, binario: binario.size > 0};
}

Visor.dibujo({id: 'nodos', nombre: 'Nodos', entero: true, interno: true, vale: () => false,
  alto(v, W, inf, ctx) { return Object.keys(v).length > 90 ? 90 : Math.max(96, disposicion(v, apuntan(ctx, v), W).E.alto); },
  pinta(L, v, ctx) {
    const {prev, paso, infoDe} = ctx, vars = apuntan(ctx, v);
    if (Object.keys(v).length > 90) return L.aviso('Son ' + Object.keys(v).length + ' nodos: demasiados para dibujarlos.');
    const {ids, C, ref, cajas, w, h, E, enlazada, binario, tabla} = disposicion(v, vars, L.W), aristas = [], ida = new Set(), celdas = [];
    if (tabla) {
      const indices = (infoDe && infoDe(tabla.nombre) || {}).indices, quien = {};
      for (const n of activos(indices, paso)) { const k = evalua(n, paso); if (Number.isInteger(k)) (quien[k] = quien[k] || []).push(n); }
      L.texto('tabla', 44 + tabla.ancho / 2, 18, tabla.nombre, RC.frontier, {'font-size': 12, 'font-weight': 700});
      for (const {i, lleva, x, y} of tabla.filas) {
        celdas.push({id: 'c' + i, x, y, w: tabla.ancho, h: Math.min(h, 28), texto: i, relleno: '#24242e', borde: quien[i] ? '#fff' : '#4a4a63', etiqueta: (quien[i] || []).join(','), sitio: 'i'});
        if (lleva !== null && v[lleva]) aristas.push({id: 'c' + i, a: 'c' + i, b: lleva, flecha: true});
      }
      for (const k in ref) if (!(ref[k] = ref[k].filter(n => !n.startsWith(tabla.nombre + '['))).length) delete ref[k];
    }
    for (const i of ids) for (const [k, x, campo] of C[i].hijos) if (x !== null && v[x]) { ida.add(x + '>' + i); aristas.push({id: i + k + x, a: i, b: x, flecha: true, texto: campo && (enlazada || binario) ? '' : k}); }
    for (const i of ids) for (const [k, x] of C[i].vuelta) if (v[x] && !ida.has(i + '>' + x)) aristas.push({id: i + k + x, a: i, b: x, flecha: true, tenue: true, curva: 26});
    L.red(celdas.concat(ids.map(i => {
      const a = prev && prev.nodos[i], cambia = prev && (!a || a !== v[i] && !igual(a, v[i]));
      return {id: i, ...E.pos.get(i), w, h, lineas: cajas[i], relleno: cambia ? RC.updated : v[i].fuera ? '#24242e' : BASE, borde: ref[i] ? RC.frontier : undefined, etiqueta: (ref[i] || []).join(', '), lado: true};
    })), aristas);
  }});

// ── Trie en una lista: t[nodo][letra] = siguiente nodo ────────────────────────
// Cada nodo puede ser una fila de una matriz, un struct con una lista dentro, o un diccionario {letra: nodo}.
const FIN = /^(fin|es_?fin|fin_?palabra|end|is_?end|ends?|term|terminal|is_?word|word|palabra|stop|hoja|leaf|marca|cnt|cuenta|cantidad|out|output|id)$/i, ENLACE = /^(link|fail|suf|suffix|suflink|suffix_?link|sl|enlace|fallo|pi)$/i;
const listaDe = f => Array.isArray(f) ? f : Object.values(f).find(x => Array.isArray(x) && x.length > 1 && x.every(Number.isInteger));
const deLetra = (c, n, inf) => typeof c === 'string' ? c : inf.letra ? String.fromCharCode(inf.letra.charCodeAt(0) + c) : n === 26 ? String.fromCharCode(97 + c) : n === 52 ? String.fromCharCode(c < 26 ? 97 + c : 39 + c) : n > 64 ? String.fromCharCode(c) : String(c);
function flechas(f, n, inf) {                 // [[letra, nodo], …] de un nodo
  const l = listaDe(f), sale = l ? l.map((x, c) => [deLetra(c, l.length, inf), x]) : Object.entries(f);
  return sale.filter(([, x]) => Number.isInteger(x) && x > 0 && x < n);
}
let familias = new Map();
/** Quién creó a cada nodo: el primero que lo señaló. Con Aho-Corasick la matriz acaba llena de atajos que no son del árbol. */
function familia(ctx) {
  if (familias.has(ctx.nombre)) return familias.get(ctx.nombre);
  const padre = new Map();
  let ultimo = null;
  for (const p of ctx.pasos) {
    const v = p.vars[ctx.nombre];
    if (!Array.isArray(v) || v === ultimo) continue;
    v.forEach((f, i) => { if (f && typeof f === 'object' && !(ultimo && ultimo[i] === f)) for (const [c, x] of flechas(f, Infinity, ctx.info)) if (!padre.has(x) && x !== i) padre.set(x, [i, c]); });
    ultimo = v;
  }
  familias.set(ctx.nombre, padre);
  return padre;
}
function trie(v, ctx) {
  const padre = familia(ctx), hijos = new Map(), hay = new Set();
  v.forEach((f, i) => { for (const [c, x] of flechas(f, Infinity, ctx.info)) { const q = padre.get(x); if (q && q[0] === i && q[1] === c) { if (!hijos.has(i)) hijos.set(i, []); hijos.get(i).push([c, x]); hay.add(x); } } });
  const raiz = hijos.has(0) || !hijos.size ? 0 : Math.min(...[...hijos.keys()].filter(i => !hay.has(i))), b = Colocar.arbol(raiz, i => (hijos.get(i) || []).map(x => x[1]));
  return {hijos, bloque: b, ids: [...b.pos.keys()]};
}
/** Lo que el programa guarda aparte de cada nodo: si acaba una palabra, cuántas, y su enlace de fallo. */
function extras(v, ctx, ids) {
  const pref = ctx.nombre.slice(0, ctx.nombre.lastIndexOf('.') + 1), de = {};
  const mira = (re, vale) => {
    if (v.every(f => f && !Array.isArray(f))) for (const k of Object.keys(v[0] || {})) if (re.test(k.replace(/_+$/, '')) && !Array.isArray(v[0][k]) && v.some(f => vale(f[k]))) return i => v[i] && v[i][k];
    for (const [k, x] of Object.entries(ctx.vars)) if (k.startsWith(pref) && re.test(k.slice(pref.length).replace(/_*(\[\])?$/, '')) && Array.isArray(x) && x.length > 1 && x.some(vale)) return i => x[i];
    return null;
  };
  const util = y => y === true || Number.isInteger(y) && y > 0;
  de.fin = mira(FIN, util); de.enlace = mira(ENLACE, Number.isInteger);
  return de;
}
const encajaTrie = (t, W) => Colocar.encajar([t.bloque], W, {dx: 44, dy: 56, r: 14});
Visor.dibujo({id: 'trie', nombre: 'Trie', entero: true, indices: true,
  alCargar() { familias = new Map(); },
  vale: v => Array.isArray(v) && v.length > 0 && (v.every(f => Array.isArray(f) && f.length === v[0].length && f.length >= 2 && f.every(Number.isInteger)) ||
    v.every(f => f && typeof f === 'object' && !Array.isArray(f) && !('@' in f)) && v.some(f => listaDe(f) || Object.values(f).some(Number.isInteger) || !Object.keys(f).length)),
  alto(v, W, inf, ctx) { const t = trie(v, ctx); return t.ids.length > 90 ? 90 : Math.max(96, encajaTrie(t, W).alto); },
  pinta(L, v, ctx) {
    const t = trie(v, ctx), {hl} = ctx;
    if (t.ids.length > 90) return L.aviso('Son ' + t.ids.length + ' nodos: demasiados para dibujarlos.');
    const {pos, r} = encajaTrie(t, L.W), aristas = [], {fin, enlace} = extras(v, ctx), {papel, etiqueta, tienePapel} = Visor.util;
    for (const [i, hs] of t.hijos) for (const [c, x] of hs) if (pos.has(i) && pos.has(x)) aristas.push({id: i + '-' + c, a: i, b: x, texto: c, color: ARISTA});
    if (enlace) for (const i of t.ids) { const x = enlace(i); if (Number.isInteger(x) && x > 0 && x !== i && pos.has(x)) aristas.push({id: 'k' + i, a: i, b: x, flecha: true, tenue: true, curva: 16, color: '#7a5ea8'}); }
    L.red(t.ids.map(i => {
      const f = fin && fin(i), acaba = f === true || f > 0;
      return {id: i, ...pos.get(i), r, texto: i, relleno: papel(hl, i) ? RC[papel(hl, i)] : acaba ? '#1f6f5c' : BASE, borde: tienePapel(hl, i, 'current') ? '#fff' : acaba ? '#00ff88' : undefined, etiqueta: etiqueta(hl, i), lado: true, nota: f > 1 ? '×' + f : ''};
    }), aristas);
  }});
}
