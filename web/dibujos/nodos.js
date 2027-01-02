/* Nodos unidos por punteros (listas enlazadas, árboles, treaps, tries) y tries guardados en una matriz. */
{
const {RC, BASE, ARISTA, igual, texto, corta, activos, evalua, estrecho} = Visor.util;
const VUELTA = /^(p|pa|par|parent|padre|father|up|prev|ant|anterior|link|fail|suf|suffix|sufl|enlace|back)$/i;     // no marcan la forma del dibujo
const IZQ = /^(l|lc|left|izq|izquierda|hi)$/i, DER = /^(r|rc|right|der|derecha|hd)$/i;
const DATO = ['key', 'clave', 'val', 'value', 'valor', 'x', 'v', 'data', 'dato', 'info', 'ch', 'c', 'name', 'nombre', 'id', 'num'];
const deDict = n => n.t === 'dict';                      // trie hecho con diccionarios: cada clave es una letra
const esRef = x => x !== null && typeof x === 'object' && !Array.isArray(x) && '@' in x, esSimple = x => x === null || typeof x !== 'object';
const partes = x => Array.isArray(x) ? x : x !== null && typeof x === 'object' && !esRef(x) ? Object.values(x) : [];
const conPeso = x => { const p = partes(x), n = p.filter(esRef).length; return p.length > (Array.isArray(x) ? 1 : 0) && n > 0 && n < 3 - Array.isArray(x) && p.every(y => esRef(y) || esSimple(y)); };      // [vecino, peso], {a: vecino, peso}, {de: él, a: vecino, peso}
/** A quién lleva y con qué peso. Si dice los dos extremos, el que no es él. */
const vecinoDe = (x, id) => { const p = partes(x), refs = p.filter(esRef), r = refs.find(y => String(y['@']) !== String(id)) || refs[0]; return [p.filter(y => !esRef(y)).map(texto).join(','), String(r['@']), false, true]; };
/** ¿Es algo suyo, Jugador(nombre, equipo) en equipo.gente? Lo único a lo que señala es a él: no lleva a ningún otro sitio. */
const esSuyo = (x, id) => !Array.isArray(x) && !esRef(x) && conPeso(x) && partes(x).filter(esRef).every(y => String(y['@']) === String(id));
const PUNTERO = /^\{"@":(\d+)\}$/;                       // map<Nodo*, int>: la clave es un nodo

let SABE = null;
function campos(n, letras = {}, id = '') {    // separa los datos de los punteros de un nodo
  const datos = [], hijos = [], vuelta = [], S = SABE || {listas: new Set(), atras: new Set()}, atras = k => VUELTA.test(k) || S.atras.has(n.t + '.' + k);
  for (const [k, v] of Object.entries(n.c)) {            // hijo: [rótulo, nodo, ¿es un campo suelto (l, r, next)?, ¿es uno más de una lista que crece?]
    if (esRef(v) && deDict(n)) hijos.push([k, String(v['@']), false]);
    else if (esRef(v)) (atras(k) ? vuelta : hijos).push([k, String(v['@']), true]);
    else if (v === null) { if (!atras(k)) hijos.push([k, null, true]); }
    else if (Array.isArray(v) && v.length && v.every(x => esSuyo(x, id))) datos.push([k, v.map(x => partes(x).find(y => !esRef(y)))]);
    else if (Array.isArray(v) && S.listas.has(n.t + '.' + k)) for (const x of v) hijos.push(esRef(x) ? ['', String(x['@']), false, true] : vecinoDe(x, id));
    else if (Array.isArray(v) && v.length && v.every(conPeso)) for (const x of v) hijos.push(vecinoDe(x, id));
    else if (!Array.isArray(v) && typeof v === 'object' && Object.keys(v).length && Object.keys(v).every(q => PUNTERO.test(q))) for (const [q, x] of Object.entries(v)) hijos.push([esSimple(x) ? texto(x) : '', PUNTERO.exec(q)[1], false, true]);
    else if (Array.isArray(v) && v.some(x => esRef(x) || x === null) && v.every(x => esRef(x) || x === null)) v.forEach((x, i) => { if (x) hijos.push([letras[k] || v.length === 26 ? String.fromCharCode((letras[k] || 'a').charCodeAt(0) + i) : v.length === 2 ? String(i) : k + i, String(x['@'])]); });
    else if (typeof v === 'object' && !Array.isArray(v) && Object.values(v).length && Object.values(v).every(esRef)) for (const [i, x] of Object.entries(v)) hijos.push([i, String(x['@'])]);
    else if (typeof v !== 'object' || Array.isArray(v) && v.length && v.length <= 6 && v.every(x => typeof x !== 'object')) datos.push([k, v]);
    else if (!Array.isArray(v) && Object.values(v).length && Object.values(v).length <= 6 && Object.values(v).every(x => typeof x !== 'object')) datos.push([k, Object.values(v)]);      // struct dentro del nodo: {Recta r; Nodo *izq, *der;}
  }
  datos.sort((a, b) => (DATO.indexOf(a[0]) + 1 || 99) - (DATO.indexOf(b[0]) + 1 || 99));
  return {datos, hijos, vuelta};
}

/** Lo que solo se sabe mirando la traza entera: qué campos son una lista que crece, y no unos huecos fijos; cuáles llevan de vuelta, como el jefe de cada uno de los que
 * están a cargo de alguien; y, si lo que forman no es un árbol sino un grafo, dónde va cada nodo: así no se mueven mientras se lee. */
function conoce(pasos) {
  if (SABE) return SABE;
  SABE = {listas: new Set(), atras: new Set(), red: null};
  const de = new Map(), largos = new Map(), clases = new Set(), enlaces = new Map(), sueltos = new Map(), cuantos = p => Object.entries(p.nodos).reduce((t, [i, n]) => t + campos(n, {}, i).hijos.filter(h => h[3]).length, 0);
  for (const p of pasos) for (const [i, n] of Object.entries(p.nodos)) if (!de.has(n)) {
    de.set(n, i); clases.add(n.t);
    for (const [k, v] of Object.entries(n.c)) if (Array.isArray(v)) {
      const q = largos.get(n.t + '.' + k) || {largos: new Set(), si: false, no: false};
      q.largos.add(v.length); q.si = q.si || v.some(x => esRef(x) || conPeso(x)); q.no = q.no || !v.every(x => esRef(x) || conPeso(x));
      largos.set(n.t + '.' + k, q);
    }
  }
  for (const [k, q] of largos) if (q.si && !q.no && q.largos.size > 1) SABE.listas.add(k);
  for (const [n, i] of de) for (const [k, x, campo, lista] of campos(n, {}, i).hijos) if (x !== null && x !== i) { if (lista) enlaces.set(i + '>' + x, [i, x]); else sueltos.set(n.t + '.' + k, [...sueltos.get(n.t + '.' + k) || [], [i, x]]); }
  for (const [k, xs] of sueltos) if (xs.every(([a, b]) => enlaces.has(b + '>' + a))) { SABE.atras.add(k); sueltos.delete(k); }
  if (!enlaces.size || clases.size > 1 || sueltos.size) return SABE;
  let lleno = null, cuanto = 0, antes = null;
  for (const p of pasos) if (p.nodos !== antes) { antes = p.nodos; const n = cuantos(p); if (n > cuanto) { lleno = p; cuanto = n; } }
  const van = Object.entries(lleno.nodos).flatMap(([i, n]) => campos(n, {}, i).hijos.filter(h => h[3] && h[1] !== i).map(h => i + '>' + h[1])), hay = new Set(van), ids = [...new Set(de.values())].sort((a, b) => a - b);
  const deDos = [...hay].some(k => hay.has(k.split('>').reverse().join('>'))), llegan = new Set([...hay].map(k => k.split('>')[1])).size < hay.size;      // a alguno se llega desde dos sitios
  const dirigido = ![...hay].every(k => hay.has(k.split('>').reverse().join('>')));
  if ((deDos || llegan) && ids.length <= 60) SABE.red = {dirigido, bloques: Colocar.grafo(ids, [...enlaces.values()], dirigido)};
  return SABE;
}

// Una lista de cabezas: cada casilla lleva a una lista enlazada, como en una tabla hash con cadenas o en los vecinos de
// cada vértice. Se dibuja la tabla de arriba abajo, y cada cadena hacia la derecha.
const objeto = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const cabeza = x => esRef(x) ? String(x['@']) : objeto(x) ? cabeza(Object.values(x).find(esRef)) : null;
const cabe = x => x === null || esRef(x) || objeto(x) && Object.values(x).filter(y => y === null || esRef(y)).length === 1;      // Node* t[N], o struct {Node* cabeza;} t[N]
const FILAS = 12, donde = (v, i) => v.casillas ? v.casillas[i] : i;      // de una tabla hash de 100003 solo viajan algunas casillas
function conTabla(nodos, vars, hijosDe, ids, W, w, h, solo) {          // `solo`: de una tabla grande, solo las casillas con algo
  const hay = Object.entries(vars).filter(([, v]) => Array.isArray(v) && v.length > 1 && v.every(cabe) && v.some(x => nodos[cabeza(x)]));
  if (hay.length !== 1) return null;
  const [nombre, v] = hay[0], visto = new Set(), pos = new Map(), filas = [], ancho = Math.max(30, 14 + 8 * String(donde(v, v.length - 1)).length), cuantas = solo ? v.filter(x => cabeza(x) !== null).length : v.length;
  const paso = h + (44 + (cuantas + 1) * (h + 20) <= 520 ? 20 : 10);  // con sitio para los nombres que van encima
  let larga = 0;
  for (let i = 0; i < v.length; i++) {
    const lleva = cabeza(v[i]), y = 30 + h / 2 + filas.length * paso;
    if (lleva === null && solo) continue;
    if (visto.has(lleva)) return null;                                 // dos casillas llevan a la misma cadena: no es esto
    let n = 0;
    for (let k = lleva; k && nodos[k] && !visto.has(k); k = hijosDe(k)[0]) { visto.add(k); pos.set(k, {x: 74 + ancho + w / 2 + n++ * (w + 34), y}); }
    larga = Math.max(larga, n);
    filas.push({i: donde(v, i), lleva, x: 44 + ancho / 2, y});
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
  const ref = x => Number.isInteger(x) && nodos[x] ? {'@': x} : null, refs = v => Object.defineProperty(v.map(ref), 'casillas', {value: v.casillas});
  return Object.fromEntries(Object.entries(vars).map(([n, v]) => [n, !infoDe(n).nodo ? v : !activos({n: infoDe(n).nodo}, paso).length ? null : Array.isArray(v) ? refs(v) : ref(v)]));
}
/** Con todos los datos en cada nodo; si así no caben, con menos. */
function disposicion(...a) {
  let d = null;
  for (const datos of [3, 1, 0]) { d = colocados(datos, ...a); if (d.tabla || d.E.f >= .8) break; }
  return d;
}
function colocados(cuantos, nodos, vars, W, letras) {
  const ids = Object.keys(nodos).sort((a, b) => a - b), C = Object.fromEntries(ids.map(i => [i, campos(nodos[i], letras, i)]));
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
  for (const [n, v] of Object.entries(vars)) if (Array.isArray(v) && v.length <= 40) v.forEach((x, i) => senala(x, n + '[' + donde(v, i) + ']')); else senala(v, n);
  const enlazada = !multiple && !binario.size && simples.size <= 1;
  const cajas = {};
  let w = 34, filas = 1;
  for (const i of ids) {
    const [p, ...o] = C[i].datos, L = [p ? (typeof p[1] === 'boolean' ? p[1] ? '✓' : '·' : corta(texto(p[1]), 8)) : '·', ...o.slice(0, cuantos).map(([k, v]) => corta(k, 6) + ' ' + corta(texto(v), 6))];
    cajas[i] = L; filas = Math.max(filas, L.length); w = Math.max(w, ...L.map((t, j) => 14 + t.length * (j ? 6.8 : 8)));
  }
  const h = 14 * filas + 14, hijosDe = i => C[i].hijos.map(x => x[1]).filter(x => x !== null && nodos[x]);
  const tabla = enlazada && simples.size ? conTabla(nodos, vars, hijosDe, ids, W, w, h) : null;
  if (tabla) return {ids, C, ref, cajas, w, h, E: tabla.E, enlazada, binario: false, tabla};
  const hijo = (i, lado) => { const h = (C[i].hijos.find(x => lado.test(x[0])) || [])[1]; return nodos[h] ? h : null; };
  const largo = i => { const v = new Set(); for (let k = i; k && !v.has(k); k = hijosDe(k)[0]) v.add(k); return v.size; };
  let raices = ids.filter(i => !entrantes.has(i));
  if (enlazada) raices.sort((a, b) => !!nodos[a].fuera - !!nodos[b].fuera || !ref[a] - !ref[b] || largo(b) - largo(a));      // primero, las cadenas que alguien tiene cogidas
  const bloques = [], visto = new Set(), bloqueDe = {};
  const pon = i => {
    const b = binario.size ? Colocar.binario(i, k => hijo(k, IZQ), k => hijo(k, DER)) : Colocar.arbol(i, hijosDe);
    const nuevos = [...b.pos.keys()].filter(k => !visto.has(k)).sort((p, q) => b.pos.get(p).y - b.pos.get(q).y);
    if (!nuevos.length) return;
    if (enlazada) { const m = Math.max(2, Math.floor((W - 20) / (w + 34))); nuevos.forEach((k, j) => b.pos.set(k, {x: j % m, y: Math.floor(j / m)})); b.w = Math.min(m, nuevos.length) - 1; b.h = Math.floor((nuevos.length - 1) / m); }
    for (const k of [...b.pos.keys()]) if (visto.has(k)) b.pos.delete(k); else { visto.add(k); bloqueDe[k] = bloques.length; }
    bloques.push(b);
  };
  raices.forEach(pon);
  for (const i of ids) if (!visto.has(i)) pon(i);
  const E = Colocar.encajar(bloques, W, {dx: enlazada ? w + 34 : binario.size ? w * .62 + 12 : w + 14, dy: h + (enlazada ? 34 : 30), r: w / 2, fijo: true, maxH: 460, arriba: 22, abajo: h / 2 - w / 2 + 14, hueco: enlazada ? 46 : 20, minimo: .5});
  return {ids, C, ref, cajas, w, h, E, enlazada, binario: binario.size > 0, bloqueDe};
}

/** Una función que se llama a sí misma con un hijo del nodo que tiene, recorre(t->izq) o recorre(izq[t]): en qué nodos están las llamadas que siguen a medias y en
 * cuáles las que ya han acabado, desde que se la llamó desde fuera. */
let BAJAN = new Map();                        // de cada función, el parámetro con el que baja, o null
function medias({paso: p, pasos, infoDe}) {
  const entra = q => !!q.llamada && q.llamada.tipo === 'entra', quien = q => q.llamada.texto.slice(0, q.llamada.texto.indexOf('('));
  const sitio = (q, n) => infoDe && infoDe(n).nodo && activos({n: infoDe(n).nodo}, q).length;        // la p de izq[p] también es un nodo
  const nodo = (q, n) => esRef(q.vars[n]) ? String(q.vars[n]['@']) : Number.isInteger(q.vars[n]) && q.nodos[q.vars[n]] && sitio(q, n) ? String(q.vars[n]) : null;
  const conBajada = q => {                     // lo dice la traza entera: ¿alguna vez la llamada de dentro ha recibido un hijo del nodo que tenía la de fuera?
    const f = quien(q);
    if (!BAJAN.has(f)) BAJAN.set(f, pasos.filter(h => entra(h) && quien(h) === f && h.fuera >= 0 && quien(pasos[h.fuera]) === f).flatMap(h => [...h.llamada.args || [], 'self', 'this'].filter(a => {
      const de = nodo(pasos[h.fuera], a), x = nodo(h, a);
      return x && de && x !== de && h.nodos[de] && campos(h.nodos[de]).hijos.some(q => q[1] === x);
    }))[0] ?? null);
    return BAJAN.get(f);
  };
  const seguidas = j => {                      // la que entró en el paso j y las que la han ido llamando, mientras sean de la misma función
    const res = [];
    for (let f = null; j >= 0; j = pasos[j].fuera) { const q = pasos[j]; if (!conBajada(q)) continue; if (f !== null && quien(q) !== f) break; f = quien(q); res.push(j); }
    return res;
  };
  let abiertas = seguidas(p.abre), raiz = abiertas.length ? abiertas[abiertas.length - 1] : -1;
  if (raiz < 0 && p.llamada && conBajada(p)) for (raiz = p.i - 1; raiz >= 0 && !(entra(pasos[raiz]) && pasos[raiz].nivel === p.nivel); raiz--);      // acaba de terminar la primera
  const en = j => nodo(pasos[j], conBajada(pasos[j])), f = raiz < 0 ? null : quien(pasos[raiz]), van = f === null ? [] : pasos.slice(raiz, p.i + 1).filter(q => entra(q) && quien(q) === f).map(q => q.i);
  const abiertos = new Set(abiertas.map(en));
  return {abiertos, hechos: new Set(van.map(en).filter(x => !abiertos.has(x)))};
}
// ── Un grafo de objetos: cada nodo guarda la lista de sus vecinos ─────────────
const ESPERAN = ['deque', 'stack', 'heap'];
function encajaRed(red, nodos) {
  const C = Object.fromEntries(Object.entries(nodos).map(([i, n]) => [i, campos(n, {}, i)])), unSolo = [...new Set(Object.values(C).flatMap(c => c.datos.filter(d => typeof d[1] === 'boolean').map(d => d[0])))];
  const marca = unSolo.length === 1 ? unSolo[0] : null, cajas = {};             // self.visto = False: el color ya lo dice
  let w = 34, filas = 1;
  for (const i in C) {
    const [p, ...o] = C[i].datos.filter(d => d[0] !== marca), L = [p ? corta(texto(p[1]), 8) : '·', ...o.slice(0, 2).map(([k, v]) => corta(k, 6) + ' ' + corta(texto(v), 6))];
    cajas[i] = L; filas = Math.max(filas, L.length); w = Math.max(w, ...L.map((t, j) => 14 + t.length * (j ? 6.8 : 8)));
  }
  const h = 14 * filas + 14;
  return {C, marca, cajas, w, h, en: W => Colocar.encajar(red.bloques, W, {dx: Math.max(86, w + 44), dy: Math.max(66, h + 34), r: w / 2, fijo: true, maxH: 460, arriba: 24, abajo: h / 2 - w / 2 + 14, hueco: 20, minimo: .5})};
}
function pintaRed(L, v, vars, ctx, red) {
  const {prev, infoDe} = ctx, {C, marca, cajas, w, h, en} = encajaRed(red, v), E = en(L.W), ids = Object.keys(v), quien = {}, van = new Set(), estan = new Set(), {abiertos, hechos} = medias(ctx);
  for (const [n, x] of Object.entries(vars)) {
    const inf = infoDe ? infoDe(n) : {}, suyos = Array.isArray(x) ? x.map(y => esRef(y) ? y : conPeso(y) ? y.find(esRef) : null).filter(Boolean).map(y => String(y['@'])) : null;
    if (esRef(x)) (quien[x['@']] = quien[x['@']] || []).push(n);
    else if (suyos && inf.tipo === 'set') suyos.forEach(i => estan.add(i));
    else if (suyos && (ESPERAN.includes(inf.tipo) || inf.deNodos && inf.deNodos.mengua)) suyos.forEach(i => van.add(i));
    else if (suyos && suyos.length < ids.length / 2) x.forEach((y, k) => { if (esRef(y)) (quien[y['@']] = quien[y['@']] || []).push(n + '[' + k + ']'); });      // red[0], red[1]…: están todos, no dice nada
  }
  const aristas = [], hechas = new Set();
  for (const i of ids) for (const [k, x] of C[i].hijos) if (x !== null && v[x]) {
    const id = red.dirigido || +i < +x ? i + '>' + x : x + '>' + i, viva = quien[i] && quien[x] && i !== x;
    if (hechas.has(id)) continue;
    hechas.add(id);
    aristas.push({id, a: i, b: x, texto: k, flecha: red.dirigido, curva: red.dirigido && C[x].hijos.some(q => q[1] === i) ? 18 : 0, color: viva ? RC.frontier : ARISTA, grosor: viva ? 3.4 : 1.6});
  }
  L.red(ids.map(i => {
    const a = prev && prev.nodos[i], datos = n => JSON.stringify(campos(n).datos), cambia = a && a !== v[i] && datos(a) !== datos(v[i]), si = marca && C[i].datos.some(d => d[0] === marca && d[1]);
    return {id: i, ...E.pos.get(i), w, h, lineas: cajas[i], relleno: abiertos.has(i) || van.has(i) ? RC.frontier : si || estan.has(i) || hechos.has(i) ? RC.visited : cambia ? RC.updated : BASE, borde: quien[i] ? '#fff' : undefined, etiqueta: (quien[i] || []).join(', '), lado: true};
  }), aristas);
}
Visor.dibujo({id: 'nodos', nombre: 'Nodos', entero: true, interno: true, vale: () => false, alCargar() { BAJAN = new Map(); SABE = null; },
  pide: (m, W) => { const {red} = conoce(m.ctx.pasos); return estrecho(m, W, (v, w, p) => red ? encajaRed(red, v).en(w) : disposicion(v, p.vars, w, m.ctx.letras).E); },
  alto(v, W, inf, ctx) { const {red} = conoce(ctx.pasos); return Object.keys(v).length > 90 ? 90 : Math.max(96, red ? encajaRed(red, v).en(W).alto : disposicion(v, apuntan(ctx, v), W, ctx.letras).E.alto); },
  pinta(L, v, ctx) {
    const {prev, paso, infoDe} = ctx, vars = apuntan(ctx, v), {red} = conoce(ctx.pasos);
    if (Object.keys(v).length > 90) return L.aviso('Son ' + Object.keys(v).length + ' nodos: demasiados para dibujarlos.');
    if (red) return pintaRed(L, v, vars, ctx, red);
    const {ids, C, ref, cajas, w, h, E, enlazada, binario, tabla, bloqueDe} = disposicion(v, vars, L.W, ctx.letras), aristas = [], ida = new Set(), celdas = [];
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
    for (const i of ids) for (const [k, x, campo] of C[i].hijos) if (x !== null && v[x]) { ida.add(x + '>' + i); aristas.push({id: i + k + x, a: i, b: x, flecha: true, texto: campo && (enlazada || binario) ? '' : k, tenue: binario && bloqueDe[i] !== bloqueDe[x]}); }      // en un árbol persistente, lo que se comparte con otra versión
    for (const i of ids) for (const [k, x] of C[i].vuelta) if (v[x] && !ida.has(i + '>' + x)) aristas.push({id: i + k + x, a: i, b: x, flecha: true, tenue: true, curva: 26});
    const {abiertos, hechos} = medias(ctx);
    L.red(celdas.concat(ids.map(i => {
      const a = prev && prev.nodos[i], cambia = prev && (!a || a !== v[i] && !igual(a, v[i]));
      return {id: i, ...E.pos.get(i), w, h, lineas: cajas[i], relleno: cambia ? RC.updated : abiertos.has(i) ? '#7a4400' : hechos.has(i) ? '#1f6f5c' : v[i].fuera ? '#24242e' : BASE, borde: ref[i] ? RC.frontier : undefined, etiqueta: (ref[i] || []).join(', '), lado: true};
    })), aristas);
  }});

// ── Trie en una lista: t[nodo][letra] = siguiente nodo ────────────────────────
// Cada nodo puede ser una fila de una matriz, un struct con una lista dentro, o un diccionario {letra: nodo}.
const FIN = /^(fin|es_?fin|fin_?palabra|end|is_?end|ends?|term|terminal|is_?word|word|palabra|stop|hoja|leaf|marca|cnt|cuenta|cantidad|out|output|id)$/i, ENLACE = /^(link|fail|suf|suffix|suflink|suffix_?link|sl|enlace|fallo|pi)$/i;
const listaDe = f => Array.isArray(f) ? f : Object.values(f).find(x => Array.isArray(x) && x.length > 1 && x.every(Number.isInteger));
const deLetra = (c, n, inf) => typeof c === 'string' ? c : inf.letra ? String.fromCharCode(inf.letra.charCodeAt(0) + c) : n === 26 ? String.fromCharCode(97 + c) : n === 52 ? String.fromCharCode(c < 26 ? 97 + c : 39 + c) : n > 64 ? String.fromCharCode(c) : String(c);
/** {letra: nodo}: el nodo entero, si es un diccionario, o el campo de un struct {int largo; map<char, int> sig;}. Los demás campos no llevan a ningún nodo. */
const mapaDe = f => Object.values(f).find(x => x !== null && typeof x === 'object' && !Array.isArray(x) && !('@' in x)) || (Object.keys(f).every(k => k.length === 1 || !isNaN(k)) ? f : {});
function flechas(f, n, inf) {                 // [[letra, nodo], …] de un nodo
  const l = listaDe(f), sale = l ? l.map((x, c) => [deLetra(c, l.length, inf), x]) : Object.entries(mapaDe(f));
  return sale.filter(([, x]) => Number.isInteger(x) && x > 0 && x < n);
}
let familias = new Map(), automatas = new Map();
/** Un autómata de sufijos se escribe como un trie, pero a un estado se llega por varios caminos (y nunca se da la vuelta). */
function esAutomata(ctx) {
  if (automatas.has(ctx.nombre)) return automatas.get(ctx.nombre);
  const v = ctx.pasos.reduce((u, p) => Array.isArray(p.vars[ctx.nombre]) ? p.vars[ctx.nombre] : u, []), entran = new Map();
  v.forEach(f => { if (f && typeof f === 'object') for (const x of new Set(flechas(f, cuantos(v, ctx.info), ctx.info).map(q => q[1]))) entran.set(x, (entran.get(x) || 0) + 1); });
  const E = estados(v, ctx), si = [...entran.values()].some(n => n > 1) && E.ids.length <= 60 && !!E.bloque;
  automatas.set(ctx.nombre, si);
  return si;
}
const cuantos = (v, inf) => Math.max(v.length, inf.n || 0);       // de int sig[60][26] solo llegan las filas con algo
/** Todos los estados y todas las letras con las que se pasa de uno a otro, por capas. */
function estados(v, ctx) {
  const hijos = new Map();
  let hasta = 0;                              // struct estado st[200]: los que ya existen
  v.forEach((f, i) => {
    const van = new Map();
    if (f && typeof f === 'object') for (const [c, x] of flechas(f, cuantos(v, ctx.info), ctx.info)) van.set(x, (van.has(x) ? van.get(x) + ',' : '') + c);
    hijos.set(i, [...van].map(([x, c]) => [c, x]));
    if (van.size) hasta = Math.max(hasta, i, ...van.keys());
  });
  const ids = Array.from({length: hasta + 1}, (_, i) => i);
  return {hijos, ids, bloque: Colocar.capas(ids, i => (hijos.get(i) || []).map(q => q[1])), automata: true};
}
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
  if (esAutomata(ctx)) { const e = estados(v, ctx); if (e.bloque) return e; }
  const padre = familia(ctx), hijos = new Map(), hay = new Set();
  v.forEach((f, i) => { for (const [c, x] of flechas(f, Infinity, ctx.info)) { const q = padre.get(x); if (q && q[0] === i && q[1] === c) { if (!hijos.has(i)) hijos.set(i, []); hijos.get(i).push([c, x]); hay.add(x); } } });
  const raices = [...hijos.keys()].filter(i => !hay.has(i)).sort((a, b) => a - b);      // el árbol de palíndromos tiene dos: la de los pares y la de los impares
  const bloques = (raices.length ? raices : [0]).map(k => Colocar.arbol(k, i => (hijos.get(i) || []).map(x => x[1])));
  return {hijos, bloques, ids: bloques.flatMap(b => [...b.pos.keys()])};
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
/** Cuánto hay que curvar la arista de A a B para que no pase por encima de ningún otro nodo: lo menos posible, y mejor hacia `lado`. */
function esquiva(A, B, otros, r, lado, desde = 0) {
  const dx = B.x - A.x, dy = B.y - A.y, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
  for (let c = desde; c <= 190; c += 19) for (const s of c ? [lado, -lado] : [1]) {
    const mx = (A.x + B.x) / 2 - uy * c * s, my = (A.y + B.y) / 2 + ux * c * s;
    const libre = otros.every(q => { for (let t = .1; t < .95; t += .08) { const a = (1 - t) * (1 - t), b = 2 * t * (1 - t), d = t * t; if (Math.hypot(a * A.x + b * mx + d * B.x - q.x, a * A.y + b * my + d * B.y - q.y) < r + 6) return false; } return true; });
    if (libre) return c * s;
  }
  return desde * lado;
}
const encajaTrie = (t, W) => {
  if (t.automata) return Colocar.encajar([t.bloque], W, {dx: 78, dy: 70, r: 14, arriba: 46, abajo: 38});
  for (const dx of [76, 58, 44]) { const E = Colocar.encajar(t.bloques, W, {dx, dy: 56, r: 14}); if (E.f === 1 || dx === 44) return E; }      // si hay sitio, separados: así caben los nombres
};
Visor.dibujo({id: 'trie', nombre: 'Trie', entero: true, indices: true, arbol: true,
  alCargar() { familias = new Map(); automatas = new Map(); },
  vale: v => Array.isArray(v) && v.length > 0 && (v.every(f => Array.isArray(f) && f.length === v[0].length && f.length >= 2 && f.every(Number.isInteger)) ||
    v.every(f => f && typeof f === 'object' && !Array.isArray(f) && !('@' in f)) && v.some(f => listaDe(f) || Object.values(f).some(Number.isInteger) || !Object.keys(f).length || Object.values(mapaDe(f)).some(Number.isInteger))),
  pide: (m, W) => estrecho(m, W, (v, w, p) => encajaTrie(trie(v, {...m.ctx, vars: p.vars}), w)),
  alto(v, W, inf, ctx) { const t = trie(v, ctx); return t.ids.length > 90 ? 90 : Math.max(96, encajaTrie(t, W).alto); },
  pinta(L, v, ctx) {
    const t = trie(v, ctx), {hl} = ctx;
    if (t.ids.length > 90) return L.aviso('Son ' + t.ids.length + ' nodos: demasiados para dibujarlos.');
    const {pos, r} = encajaTrie(t, L.W), aristas = [], {fin, enlace} = extras(v, ctx), {papel, etiqueta, tienePapel} = Visor.util;
    const curva = (i, x, lado, desde) => esquiva(pos.get(i), pos.get(x), t.ids.filter(k => k !== i && k !== x).map(k => pos.get(k)), r, lado, desde);
    for (const [i, hs] of t.hijos) for (const [c, x] of hs) if (pos.has(i) && pos.has(x)) aristas.push({id: t.automata ? i + '-' + x : i + '-' + c, a: i, b: x, texto: c, color: ARISTA, flecha: t.automata, curva: t.automata ? curva(i, x, -1, 0) : 0});
    if (enlace) for (const i of t.ids) { const x = enlace(i); if (Number.isInteger(x) && x >= (t.automata ? 0 : 1) && x !== i && pos.has(x)) aristas.push({id: 'k' + i, a: i, b: x, flecha: true, tenue: true, curva: t.automata ? curva(i, x, -1, 38) : 16, color: '#7a5ea8'}); }
    L.red(t.ids.map(i => {
      const f = fin && fin(i), acaba = f === true || f > 0;
      return {id: i, ...pos.get(i), r, texto: i, relleno: papel(hl, i) ? RC[papel(hl, i)] : acaba ? '#1f6f5c' : BASE, borde: tienePapel(hl, i, 'current') ? '#fff' : acaba ? '#00ff88' : undefined, etiqueta: etiqueta(hl, i), lado: !t.automata, nota: f > 1 ? '×' + f : ''};
    }), aristas);
  }});
}
