/* marcas.js — qué se resalta en cada dibujo en un paso, y con qué nombre.
 *
 * Un paso cuenta lo que acaba de hacer la línea `aqui` y cuál es la siguiente, `linea`. De cada estructura se marca:
 *
 *   · lo que ha cambiado;
 *   · dónde están los nombres que la recorren: la i de X[i], mientras dura el bucle;
 *   · las casillas que ha tocado esa línea, aunque el índice sea una cuenta (dp[i-1][j-peso]). Si no ha
 *     tocado ninguna, las que va a tocar la siguiente;
 *   · por qué elemento va cada «for x in X»;
 *   · en un grafo, además, lo visitado, la frontera y el camino.
 *
 * Sale de lo que la traza sabe de cada variable: `indices`, `pares`, `accesos`, `vueltas` y `recorre`
 * (docs/formato_traza.md). Los nombres de abajo solo cuentan donde el código no puede decirlo.
 *
 * El resultado es {papel: [claves], casilla: [[fila, columna]], labels: {clave: rótulo}, padre, grupo: {vértice: número}, fuera: [vértices que ya no cuentan],
 * de: el paso del que salen, si no es este}.
 */
const Marcas = (() => {
'use strict';
const {esEntero, esSimple, igual, evalua, activos, estrena, justoAntes} = Visor.util;
const NOM_NODO = ['u', 'v', 'node', 'cur', 'curr', 'nodo', 'start', 'src'];
const NOM_VISITADO = ['visited', 'seen', 'vis', 'visitado', 'visitados', 'used', 'done'];
const NOM_FRONTERA = ['queue', 'q', 'stack', 'st', 'pq', 'frontier', 'heap', 'cola', 'pila'];
const NOM_DIST = ['dist', 'dis', 'd', 'distance', 'distancia', 'level', 'nivel', 'depth'];
const NOM_PADRE = ['parent', 'par', 'prev', 'pre', 'padre', 'from', 'p'];
const PARES = [['r', 'c'], ['nr', 'nc'], ['i', 'j'], ['x', 'y'], ['nx', 'ny'], ['curr_r', 'curr_c']];
const ultimo = n => n.split('.').pop().replace(/_*(\[\])?$/, '');

const pon = (hl, r, k) => { const a = hl[r] || (hl[r] = []); if (!a.some(x => igual(x, k))) a.push(k); };
/** Un «0» o una 'a' señalan una casilla, pero no la bautizan. */
const tieneNombre = e => /(^|[^'\w])[A-Za-z_]/.test(e);
/** De «c - 'a'» o «ord(c) - ord('a')», c: la casilla ya dice qué letra es. */
const sinLetra = e => e.replace(/\bord\(([^()]+)\)-(?:ord\('\w'\)|9[67]|6[45]|48)/g, '$1').replace(/^([\w.[\]+-]+)-'\w'$/, '$1');
function rotula(hl, k, n) {
  if (!tieneNombre(n)) return;
  n = sinLetra(n);
  const L = hl.labels || (hl.labels = {}), c = String(k), ya = L[c] ? L[c].split(',') : [];
  if (!ya.includes(n)) L[c] = [...ya, n].join(',');
}
/** La casilla que señala una expresión en algo de `largo` casillas, o -1. En Python se puede contar desde el final. */
function posicion(expresion, p, largo) {
  let k = evalua(expresion, p);
  if (typeof k === 'boolean') k = +k;
  if (esEntero(k) && k < 0 && p.py) k += largo;
  return esEntero(k) && k >= 0 && k < largo ? k : -1;
}

/** [[índices de cada casilla que toca la línea], paso en el que hay que hacer las cuentas]: justo antes de que corra. */
function tocadas(inf, p, ha_cambiado) {
  const de = l => (inf.accesos || []).filter(q => q[1].includes(l)).map(q => q[0]);
  if (p.tras && !p.llamada && (p.tras !== p.linea || ha_cambiado)) {
    const es = de(p.tras);
    if (es.length) return [es, justoAntes(p) || p];
  }
  return [p.fin ? [] : de(p.linea).filter(es => !estrena(p, es)), p];
}
/** Los «for x in X» que están corriendo: [{k: por qué elemento va (negativo, desde el final), n: cómo lo llama, valor, fila}]. */
function vueltas(inf, p, pasos) {
  const res = [];
  for (const {nombres, lineas: [a, b], fila, orden: [desde, paso] = ['0', 1]} of inf.vueltas || []) {
    for (let q = p; q && q.aqui >= a && q.aqui <= b; q = pasos[q.previo]) {
      const v = q.vueltas.find(x => x[0] === a);
      if (v) { res.push({k: evalua(desde, q) + (v[1] - 1) * paso, n: nombres.join(','), valor: evalua(nombres[0], p), solo: nombres.length === 1, fila: fila ? posicion(fila[0], q, Infinity) : -1}); break; }
    }
  }
  return res;
}

/** En qué casilla está, de una lista con ese largo, o -1. */
const casillaDe = (w, largo) => { const k = w.k < 0 ? w.k + largo : w.k; return k >= 0 && k < largo ? k : -1; };

// ── La recursión, sobre el propio dibujo ──────────────────────────────────────
/** Las funciones que se llaman a sí mismas con un sitio de alguna de estas estructuras, y con qué cuentas se sabe cuál es: {lineas, en: ['u'], sola}. De la que está
 * corriendo o, si no hay ninguna, de la última que corrió: los pasos en los que entraron las llamadas que siguen a medias, de dentro afuera,
 * y los de las que ya han acabado desde que se la llamó desde fuera. */
const SITIOS = new WeakMap();                // de cada una de esas funciones, con qué sitio se la llamó en cada paso
const LLAMADAS = new WeakMap();              // de cada animación, por estructura, qué función entra en cada paso: con mil llamadas a medias se pregunta miles de veces
function recursion(nombres, infoDe, p, pasos) {
  const entra = q => q.llamada && q.llamada.tipo === 'entra', cabe = (f, q) => q.linea >= f.lineas[0] && q.linea <= f.lineas[1], largo = f => f.lineas[1] - f.lineas[0];
  if (!LLAMADAS.has(pasos)) LLAMADAS.set(pasos, {});
  const cada = LLAMADAS.get(pasos)[nombres] = LLAMADAS.get(pasos)[nombres] || [];
  const de = j => j in cada ? cada[j] : cada[j] = entra(pasos[j]) ? nombres.flatMap(n => infoDe(n, pasos[j]).llaman || []).filter(f => cabe(f, pasos[j])).sort((a, b) => largo(a) - largo(b))[0] : undefined;      // las que reciben otra no cuentan
  const seguidas = (j, cuantas = Infinity) => {      // la que entró en el paso j y, detrás, las que la han ido llamando, mientras sean de la misma función
    const res = [];
    for (let f; j >= 0 && res.length < cuantas; j = pasos[j].fuera) { const g = de(j); if (g && f && g !== f) break; if (g) { f = g; res.push(j); } }
    return res;
  };
  const abiertas = seguidas(p.abre);
  let ultima = abiertas;
  for (let j = p.i; !ultima.length && j >= 0; j--) ultima = de(j) ? seguidas(j) : [];
  if (!ultima.length) return null;
  const f = de(ultima[0]), raiz = ultima[ultima.length - 1], sin = new Set(abiertas), entran = (desde = raiz) => { const res = []; for (let j = desde; j <= p.i; j++) if (de(j) === f) res.push(j); return res; };
  return {f, abiertas, hechas: entran().filter(j => !sin.has(j)), entran, madre: j => seguidas(j, 2)[1], sitio: j => { if (!SITIOS.has(f)) SITIOS.set(f, new Map()); const s = SITIOS.get(f); if (!s.has(pasos[j])) s.set(pasos[j], f.en.map(e => evalua(e, pasos[j]))); return s.get(pasos[j]); },
          fin: () => { let j = raiz; while (j < p.i && pasos[j + 1].nivel >= pasos[raiz].nivel) j++; return j; },
          viva: abiertas.length > 0 || !!p.llamada && p.nivel === pasos[raiz].nivel};
}

// ── Lo que se dibuja a partir de una lista o de una lista de listas ───────────
function enLista(hl, v, inf, p, cambio, pasos) {
  const filas = Array.isArray(v[0]) && v.every(Array.isArray), suyas = inf.pares || [], [es, q] = tocadas(inf, p, cambio);
  const segundos = new Set(suyas.map(x => x[1]).filter(n => !suyas.some(x => x[0] === n)));       // de X[i][j], el que elige la fila es i
  const punteros = activos(inf.indices, p).filter(n => !segundos.has(n)), largo = v.largo || v.length;
  const marca = (n, paso) => { const k = Cuentas.sitio(v, posicion(n, paso, largo)); if (k >= 0) { pon(hl, 'current', k); rotula(hl, k, n); } };
  for (const n of punteros) marca(n, p);
  for (const e of es) if (!punteros.includes(e[0])) marca(e[0], q);
  if (filas) {
    const casilla = (a, b, paso) => { const f = posicion(a, paso, v.length), c = f < 0 ? -1 : v[f].mapa ? Cuentas.sitio(v[f], evalua(b, paso)) : posicion(b, paso, v[f].length); if (c >= 0) pon(hl, 'casilla', [f, c]); };
    for (const [a, b, rangos] of suyas) if (activos({[a + ',' + b]: rangos}, p).length) casilla(a, b, p);
    for (const e of es) if (e.length > 1) casilla(e[0], e[1], q);
  }
  for (const w of vueltas(inf, p, pasos)) {
    if (w.fila >= 0) { const c = filas && w.fila < v.length ? casillaDe(w, v[w.fila].length) : -1; if (c >= 0) pon(hl, 'casilla', [w.fila, c]); continue; }
    const k = inf.tipo === 'set' && w.solo ? v.findIndex(x => igual(x, w.valor)) : Cuentas.sitio(v, casillaDe(w, largo));      // un set de Python no se recorre en el orden en que se enseña
    if (k >= 0) { pon(hl, 'current', k); rotula(hl, k, w.n); }
  }
  for (const {nombres, lineas: [a, b]} of inf.trozos || []) if (p.aqui >= a && p.aqui <= b || p.linea >= a && p.linea <= b) for (const n of nombres) { const k = Cuentas.sitio(v, posicion(n, p, largo)); if (k >= 0 && evalua(n, p) >= 0) rotula(hl, k, n); }      // los dos cabos de una búsqueda binaria
  if (inf.vivo && inf.vivo.desde) for (const n of [inf.vivo.desde, inf.vivo.hasta].filter(n => /^[A-Za-z_][\w.]*$/.test(n || ''))) { const k = Cuentas.sitio(v, posicion(n, p, largo)); if (k >= 0) rotula(hl, k, n); }      // los dos cabos de una cola a mano
}
function enMapa(hl, v, inf, p, cambio, pasos) {
  const marca = (k, n) => {
    const clave = k !== undefined && !esSimple(k) ? Cuentas.clave(v, k) : k === undefined || !(String(k) in v) ? undefined : String(k);
    if (clave !== undefined) { pon(hl, 'current', clave); rotula(hl, clave, n); }
  };
  const [es, q] = tocadas(inf, p, cambio), punteros = activos(inf.indices, p);
  for (const n of punteros) marca(evalua(n, p), n);
  for (const e of es) if (!punteros.includes(e[0])) marca(evalua(e[0], q), e[0]);
  for (const w of vueltas(inf, p, pasos)) if (w.fila < 0) marca(Array.isArray(w.valor) && w.solo ? w.valor[0] : w.valor, w.n);
}
/** Una tabla montada a partir de una lista o de un mapa: cada índice, X[i*m + j] o X[(i, j)], es una de sus casillas. */
function enMalla(hl, v, inf, p, cambio, pasos) {
  const partes = new Map(inf.malla.partes.map(([e, f, c, r]) => [e, {f, c, r}])), [es, q] = tocadas(inf, p, cambio), van = new Set();
  const senala = (e, paso, rol) => {
    const x = v.sitio(evalua(e, paso)), n = partes.get(e), fuera = n && [n.f, n.c].some((t, k) => x && evalua(t, paso) !== x[k] + v.desde[k]);      // con la j más allá de la última columna, i*m + j cae en la fila de abajo
    if (!x || fuera && rol === 'current') return;
    pon(hl, rol, x);
    if (n && !fuera) { rotula(hl, 'f' + x[0], n.f); rotula(hl, 'c' + x[1], n.c); }
  };
  for (const [e, {r}] of partes) if (activos({[e]: r}, p).length) { senala(e, p, 'current'); van.add(e); }
  for (const e of activos(inf.indices, p)) if (!partes.has(e)) { senala(e, p, 'current'); van.add(e); }
  for (const [e] of es) if (!van.has(e)) senala(e, q, 'casilla');
  for (const w of vueltas(inf, p, pasos)) { const x = w.fila < 0 && v.sitio(v.ancho ? w.k : w.solo ? w.valor : null); if (x) pon(hl, 'casilla', x); }
}
function enRejilla(hl, v, nombre, inf, p, cambio, pasos, infoDe) {
  const {vars} = p, accesos = inf.accesos || [], [es, q] = tocadas(inf, p, cambio), ent = n => esEntero(vars[n]);
  const suyos = inf.pares ? inf.pares.filter(x => activos({[x[0] + ',' + x[1]]: x[2]}, p).length).map(x => [x[0], x[1]]) : accesos.length ? [] : PARES;
  const hay = new Set(suyos.map(x => x.join())), casilla = (a, b, paso) => { const f = posicion(a, paso, v.length), c = f < 0 ? -1 : posicion(b, paso, v[f].length); return c < 0 ? null : [f, c]; };
  const bautiza = ([f, c], a, b) => { rotula(hl, 'f' + f, a); rotula(hl, 'c' + c, b); };
  for (const [a, b] of [...suyos, ...suyos.map(([a, b]) => ['n' + a, 'n' + b])]) {
    const x = casilla(a, b, p);
    if (!x) continue;
    const vecino = a[0] === 'n' && b[0] === 'n' && (hay.has(a.slice(1) + ',' + b.slice(1)) || ent(a.slice(1)) && ent(b.slice(1)));
    pon(hl, vecino ? 'frontier' : 'current', x);
    if (!vecino) bautiza(x, a, b);
  }
  for (const e of es) {                       // de dónde sale cada valor: dp[i-1][j-peso]
    if (hay.has(e.slice(0, 2).join())) continue;
    const x = e.length < 2 ? null : casilla(e[0], e[1], q), f = e.length < 2 ? posicion(e[0], q, v.length) : -1;
    if (f >= 0) rotula(hl, 'f' + f, e[0]);
    if (x) { pon(hl, 'casilla', x); bautiza(x, e[0], e[1]); }
  }
  if (!inf.pares) for (const n of activos(inf.indices, p)) { const f = posicion(n, p, v.length); if (f >= 0) rotula(hl, 'f' + f, n); }
  for (const w of vueltas(inf, p, pasos)) {
    const c = w.fila < 0 ? casillaDe(w, v.length) : w.fila < v.length ? casillaDe(w, v[w.fila].length) : -1;
    if (c >= 0) w.fila < 0 ? rotula(hl, 'f' + c, w.n) : pon(hl, 'casilla', [w.fila, c]);
  }
  // Lo visitado y la frontera también se ven en el mapa: qué lista lo sabe lo dice el código y, si no, su nombre.
  const dentro = (f, c) => esEntero(f) && esEntero(c) && f >= 0 && f < v.length && c >= 0 && c < v[f].length, {visto, esperan} = inf;
  const guarda = (rol, x, [a, b]) => { for (const y of Array.isArray(x) ? x : []) { const f = baja(y, a), c = baja(y, b); if (dentro(f, c)) pon(hl, rol, [f, c]); } };
  for (const [q, donde] of Object.entries(esperan || {})) if (donde.length === 2) {
    const van = cola(q, donde, p, pasos, infoDe);
    guarda('frontier', van.esperan, donde);
    if (!visto) guarda('visited', van.salidos, donde);
  }
  if (visto) {
    const lista = enTraza(visto.lista, p, pasos), x = Cuentas.busca(vars, lista), nada = vacia({...visto, lista}, pasos);
    if (visto.donde) guarda('visited', x, visto.donde);
    else if (Array.isArray(x)) x.forEach((fila, f) => { if (Array.isArray(fila)) fila.forEach((y, c) => { if (!nada(y) && dentro(f, c)) pon(hl, 'visited', [f, c]); }); });
  }
  const esCasilla = x => Array.isArray(x) && x.length === 2 && dentro(x[0], x[1]);
  for (const [n, x] of Object.entries(vars)) {
    const c = ultimo(n), rol = !visto && NOM_VISITADO.includes(c) ? 'visited' : !esperan && NOM_FRONTERA.includes(c) ? 'frontier' : null;
    if (!rol || !Array.isArray(x) || n === nombre) continue;
    if (!['list', 'heap'].includes(infoDe(n).tipo) && x.every(esCasilla)) for (const k of rol === 'visited' ? x : esperando(n, [[]], p, pasos, infoDe)) pon(hl, rol, k);
    else if (rol === 'visited' && x.length === v.length && x.every((f, r) => Array.isArray(f) && f.length === v[r].length)) x.forEach((f, r) => f.forEach((y, k) => { if (y === true || y === 1) pon(hl, rol, [r, k]); }));
  }
}

// ── Grafos y árboles ──────────────────────────────────────────────────────────
function nodosEn(v, tipo, cuantos, claves) {  // nodos que nombra un «visited» o una cola
  if (Array.isArray(v)) {
    if (!['set', 'deque', 'stack', 'heap'].includes(tipo) && v.length) {
      if (v.every(x => typeof x === 'boolean') || v.length >= cuantos && v.every(x => x === 0 || x === 1))
        return v.map((x, i) => x ? String(i) : null).filter(x => x !== null);
    }
    const cual = x => !Array.isArray(x) ? String(x) : Cuentas.vertice(claves, x) || (x.length ? cual(x[x.length - 1]) : null);      // en (d, u), el último
    return v.map(cual).filter(x => x !== null);
  }
  return v && typeof v === 'object' ? Object.entries(v).filter(([, x]) => x && x !== -1).map(([k]) => k) : [];
}
/** El trozo de `x` al que lleva ese camino: con [1, 0], x[1][0]. En un struct se cuentan los campos. */
const baja = (x, camino) => camino.reduce((y, k) => y === null || typeof y !== 'object' ? undefined : (Array.isArray(y) ? y : Object.values(y))[k], x);
/** De una cola hecha a mano en un array, los que quedan en ella. null si aún no se sabe. */
function vivos(x, inf, p, pasos) {
  if (!inf.vivo || !Array.isArray(x)) return x;
  const dentro = Visor.util.tramoVivo(x, inf, p, pasos, true);
  return dentro ? x.filter((_, i) => dentro(i)) : null;
}
/** Quién espera en la cola `q` y quién ha salido ya de ella, desde que empezó a llenarse. Si alguno ha entrado varias veces, cuenta lo último que hizo:
 * a un Dijkstra le quedan repetidos de los que ya ha sacado, y esos no esperan; pero al que se vuelve a meter después de sacarlo le toca otra vez.
 * Que se quede vacía un momento, al sacar el único que había, no es empezar: lo es si lo siguiente entra en una línea de más arriba, o si antes se estaba en `otroBucle`. */
function cola(q, donde, p, pasos, infoDe, otroBucle = () => false) {
  q = enTraza(q, p, pasos);
  const inf = infoDe(q), hay = r => { const x = Cuentas.busca(r.vars, q); return Array.isArray(x) ? vivos(x, inf, r, pasos) : null; }, clave = y => JSON.stringify(donde.map(c => baja(y, c)));
  const ahora = hay(p) || [], salio = new Map();                             // de cada uno: el que ha salido, o null si lo último ha sido entrar
  for (let i = p.i - 1, luego = ahora, entra = 0; i >= 0; i--) {             // `entra`: en qué línea entró el primero, después de quedarse vacía
    const x = hay(pasos[i]);
    if (otroBucle(pasos[i].aqui)) break;
    if (x === luego || x && !x.length && !luego.length) continue;
    if (!x) { if (salio.size || luego.length) break; continue; }
    if (!x.length) entra = pasos[i + 1].aqui;
    else if (!luego.length && entra && entra < pasos[i + 1].aqui) break;
    for (const k of nuevos(luego, x)) if (!salio.has(clave(luego[k]))) salio.set(clave(luego[k]), null);
    for (const k of nuevos(x, luego)) if (!salio.has(clave(x[k]))) salio.set(clave(x[k]), x[k]);
    luego = x;
  }
  return {esperan: ahora.filter(y => !salio.get(clave(y))), salidos: [...salio.values()].filter(y => y !== null)};
}
const esperando = (...a) => cola(...a).esperan;
let PRIMEROS = new Map(), GRUPOS = new Map();
/** Con qué nace una lista: el «infinito» de dist, por ejemplo. */
function primerValor(n, pasos) {
  if (!PRIMEROS.has(n)) {
    let x = (pasos.find(q => Array.isArray(q.vars[n]) && q.vars[n].length) || {vars: {}}).vars[n];
    while (Array.isArray(x)) x = x[x.length - 1];
    PRIMEROS.set(n, x);
  }
  return PRIMEROS.get(n);
}
const esInfinito = y => typeof y === 'number' && Math.abs(y) >= 1e9;
/** ¿Vale eso lo que vale donde aún no se ha llegado? */
const vacia = ({lista, vacio}, pasos) => y => vacio === 0 ? !y || y === '¿?' : vacio === -1 ? y === -1 : igual(y, primerValor(lista, pasos)) || esInfinito(y);
/** Cómo se llama en la traza lo que el código llama `l`: la d de bfs(s, d) es unas veces una lista y otras otra. Vale lo de esta llamada o, si ya ha vuelto, lo de la última. */
function enTraza(l, p, pasos) {
  const aqui = Cuentas.enLlamada(p.son, l);
  if (aqui !== undefined || Cuentas.busca(p.vars, l) !== undefined) return aqui || l;
  for (let i = p.i - 1; i >= 0; i--) { const x = Cuentas.enLlamada(pasos[i].son, l); if (x !== undefined) return x; }
  return l;
}
/** Los vértices a los que ya ha llegado el programa, según la lista en la que lo apunta, {lista, vacio}. Si va desde los dos lados, según las dos: {lista, vacio, tambien: [la otra]}. */
function vistos({lista, vacio, tambien = []}, p, claves, pasos, infoDe) {
  if (tambien.length) return [...new Set([lista, ...tambien].flatMap(l => vistos({lista: l, vacio}, p, claves, pasos, infoDe)))];
  lista = enTraza(lista, p, pasos);
  const x = Cuentas.busca(p.vars, lista);
  if (x === undefined) return [];
  if (vacio === 'fuera') return (Array.isArray(x) ? nodosEn(x, infoDe(lista).tipo || 'set', Infinity, claves) : Object.keys(x || {})).filter(k => claves.has(k));
  if (!Array.isArray(x)) return Object.keys(x || {}).filter(k => claves.has(k) && x[k] !== vacio && x[k] !== false && !esInfinito(x[k]));
  const nada = vacia({lista, vacio}, pasos);
  return x.map((y, i) => nada(y) ? null : String(i)).filter(k => k !== null && claves.has(k));
}
/** De qué grupo es cada vértice, numerados según aparecen. Una lista en la que nunca hay dos iguales no son grupos: es un orden. */
function grupos(lista, p, pasos) {
  const lleno = y => esEntero(y) && y > 0 || y === true;
  if (!GRUPOS.has(lista)) {
    const orden = new Map();
    let repite = false, ultimo = null;
    for (const q of pasos) {
      const x = Cuentas.busca(q.vars, lista);
      if (!Array.isArray(x) || x === ultimo) continue;
      ultimo = x;
      const y = x.filter(lleno);
      repite = repite || new Set(y).size < y.length;
      for (const z of y) if (!orden.has(z)) orden.set(z, orden.size + 1);
    }
    GRUPOS.set(lista, repite ? orden : null);
  }
  const x = Cuentas.busca(p.vars, lista), orden = GRUPOS.get(lista);
  return orden && Array.isArray(x) ? Object.fromEntries(x.flatMap((y, i) => lleno(y) ? [[i, orden.get(y)]] : [])) : null;
}
/** Dónde se apunta lo visitado. Si lo recorren varias funciones y cada una lo apunta en un sitio, donde lo haga la que está corriendo, o la última que corrió. */
function dondeLoVisto(inf, p, pasos) {
  for (let i = inf.vistos ? p.i : -1; i >= 0; i--) { const l = pasos[i].aqui || pasos[i].linea, x = inf.vistos.find(x => l >= x.lineas[0] && l <= x.lineas[1]); if (x) return x; }
  return inf.vistos ? inf.vistos[0] : inf.visto;
}
/** Lo que ya está visitado, lo que espera y por qué arista se llegó a cada uno. */
function recorrido(hl, claves, panel, p, pasos, infoDe, otras) {
  const {nombre, tipo} = panel, {vars} = p, inf = infoDe(nombre), listas = Object.entries(vars).filter(([, x]) => Array.isArray(x));
  const es = x => Cuentas.vertice(claves, x), suyas = panel.de || [nombre], sitio = j => { const x = rec.sitio(j)[0]; return es(x) || String(x); };
  let rec = recursion(suyas, infoDe, p, pasos);
  if (rec && !rec.abiertas.length && pasos[rec.fin()].vars[nombre] !== vars[nombre]) rec = null;      // ya es otro grafo: el del caso siguiente
  const sola = rec && (rec.f.sola || tipo === 'arbol') && (rec.abiertas.length > 0 || !inf.visto);      // nadie apunta a dónde ha llegado: lo dicen las llamadas
  let visitado = !!inf.visto || !!sola;
  if (rec) {
    for (const j of rec.abiertas) if (claves.has(sitio(j))) pon(hl, 'frontier', sitio(j));
    if (sola) for (const j of rec.hechas) if (claves.has(sitio(j))) pon(hl, 'visited', sitio(j));
    if (sola && rec.f.fuera) for (const id of vistos(rec.f.fuera, p, claves, pasos, infoDe)) pon(hl, 'fuera', id);      // el centroide que ya se ha quitado
  }
  const quita = suyas.some(n => (infoDe(n).llaman || []).some(f => f.fuera && inf.visto && f.fuera.lista === inf.visto.lista));
  const apunta = dondeLoVisto(inf, p, pasos), otroBucle = inf.vistos ? l => inf.vistos.some(x => x.lista !== apunta.lista && !(apunta.tambien || []).includes(x.lista) && l >= x.lineas[0] && l <= x.lineas[1]) : undefined;
  if (inf.visto && !sola) for (const id of vistos(apunta, p, claves, pasos, infoDe)) pon(hl, quita ? 'fuera' : 'visited', id);
  if (inf.grupo) hl.grupo = grupos(inf.grupo, p, pasos);
  for (const [q, donde] of Object.entries(inf.esperan || {})) {
    const {esperan, salidos} = cola(q, donde, p, pasos, infoDe, otroBucle), marca = (rol, ys) => { for (const y of ys) { const id = es(donde.length > 1 ? donde.map(c => baja(y, c)) : baja(y, donde[0])); if (id !== undefined) pon(hl, rol, id); } };
    marca('frontier', esperan);
    if (!sola && !quita && (esperan.length || !inf.visto)) marca('visited', salidos);      // el que ya ha salido de la cola está visto, aunque nadie lo apunte
    if (!inf.visto && salidos.length) visitado = true;
  }
  const deOtra = n => otras.some(o => o.visto && o.visto.lista === n || n in (o.esperan || {}));
  for (const [n, x] of inf.ajena ? [] : Object.entries(vars)) {                     // por el nombre, si el código no lo dice: ni con otro grafo, ni con lo que es de otro
    if (deOtra(n)) continue;
    const c = ultimo(n), marca = (rol, t) => { for (const id of nodosEn(vivos(x, infoDe(n), p, pasos), t, claves.size, claves)) if (claves.has(id)) pon(hl, rol, id); };
    if (!inf.visto && !sola && NOM_VISITADO.includes(c)) { visitado = true; marca('visited', infoDe(n).tipo); }
    if (!inf.esperan && NOM_FRONTERA.includes(c) && Array.isArray(x) && !x.some(y => typeof y === 'boolean') && !(inf.visto && inf.visto.lista === n)) marca('frontier', infoDe(n).tipo || 'deque');
  }
  if (tipo !== 'arbol' && !inf.ajena) {
    const dist = !visitado && listas.find(([n, x]) => !deOtra(n) && NOM_DIST.includes(ultimo(n)) && x.length >= claves.size);      // sin «visited»: un nodo con distancia ya está alcanzado
    if (dist) {
      const vacio = dist[1].includes(-1) ? -1 : primerValor(dist[0], pasos);             // memset(d, -1, …) en una global que nace a 0
      dist[1].forEach((y, i) => { if (!igual(y, vacio) && !(typeof y === 'number' && y >= 1e9) && claves.has(String(i))) pon(hl, 'visited', String(i)); });
    }
    if (Array.isArray(vars.path) && vars.path.length > 1) for (const x of vars.path) pon(hl, 'path', es(x) || String(x));
    for (const [n, x] of listas) if (NOM_PADRE.includes(ultimo(n)) && infoDe(n).vista !== 'bosque' && x.length >= claves.size && x.every(y => y === null || esEntero(y))) hl.padre = x;
    if (rec && !hl.padre && (sola || !rec.f.sola)) {                   // por qué arista se llegó a cada uno: la de la primera llamada
      hl.padre = {};
      for (const j of rec.entran(sola ? undefined : 0)) { const k = rec.madre(j), a = sitio(j); if (!(a in hl.padre)) hl.padre[a] = k === undefined ? null : sitio(k); }
    }
  }
}
/** `quien`: solo por dónde va. */
function enGrafo(hl, claves, panel, p, pasos, infoDe, quien) {
  const {nombre, tipo} = panel, inf = infoDe(nombre), es = x => Cuentas.vertice(claves, x), suyas = panel.de || [nombre];
  const otras = Object.keys(p.vars).filter(n => !suyas.includes(n)).map(n => infoDe(n)).filter(o => o.vista === inf.vista);
  if (!quien) recorrido(hl, claves, panel, p, pasos, infoDe, otras);
  const porIndices = ['arbol', 'matriz', 'funcional'].includes(tipo), tablas = (panel.de || [nombre]).map(x => infoDe(x).recorre || porIndices && infoDe(x).indices).filter(Boolean);
  const nombres = tablas.length ? new Set(tablas.flatMap(t => activos(t, p))) : inf.ajena ? [] : [...NOM_NODO, 'x', ...(tipo === 'arbol' ? ['i', 'idx'] : [])].filter(n => !otras.some(o => n in (o.recorre || {})));
  for (const n of tipo === 'aristas' && inf.aristas ? inf.aristas.nombres.filter(n => [...nombres].includes(n)) : nombres) {
    const x = evalua(n, p);
    if (x !== null && x !== undefined && typeof x !== 'boolean' && es(x) !== undefined) { pon(hl, 'current', es(x)); rotula(hl, es(x), /\W(\d|first|second)\]?$|^(std::)?get</.test(n) ? '·' : /\]$/.test(n) ? n : n.replace(/^.*\W(?=\w)/, '')); }
  }
}
/** En un emparejamiento cada nombre está en su lado: el que indexa, a la izquierda, y el vecino, a la derecha. */
function enParejas(hl, claves, nombre, inf, p, pasos, infoDe) {
  const rec = recursion([nombre], infoDe, p, pasos);
  for (const j of rec ? rec.abiertas : []) if (claves.has('i' + rec.sitio(j)[0])) pon(hl, 'frontier', 'i' + rec.sitio(j)[0]);
  for (const n of activos(inf.recorre, p)) {
    const x = p.vars[n], k = (n in (inf.indices || {}) ? 'i' : 'd') + x;
    if (esEntero(x) && claves.has(k)) { pon(hl, 'current', k); rotula(hl, k, n); }
  }
}

/** En una tabla o en una lista, los sitios de las llamadas a medias. Si es un árbol guardado en una lista, también los de las que han acabado, hasta que termine la primera. */
function enCasillas(hl, v, nombre, p, pasos, infoDe, arbol) {
  const rec = recursion([nombre], infoDe, p, pasos);
  if (!rec || !rec.viva) return;
  const donde = j => {
    const x = rec.sitio(j);
    if (v.sitio) return v.sitio(x.length > 1 ? x : x[0]);
    if (typeof v === 'object' && !Array.isArray(v)) return Array.isArray(x[0]) ? Cuentas.clave(v, x[0]) : String(x[0]) in v ? String(x[0]) : undefined;
    const f = Cuentas.sitio(v, x[0]);
    return x.length < 2 ? f >= 0 && f < v.length ? f : undefined : Array.isArray(v[f]) && esEntero(x[1]) && x[1] >= 0 && x[1] < v[f].length ? [f, x[1]] : undefined;
  };
  const marca = (rol, js) => { for (const j of js) { const k = donde(j); if (k !== undefined && k !== null) pon(hl, rol, k); } };
  marca('frontier', rec.abiertas);
  if (arbol) marca('visited', rec.hechas);
}

// ── Lo que ha cambiado ────────────────────────────────────────────────────────
function nuevos(ahora, antes) {               // posiciones de `ahora` que no estaban (diferencia de multiconjuntos)
  const cuenta = new Map(), res = [];
  for (const x of antes) { const k = JSON.stringify(x); cuenta.set(k, (cuenta.get(k) || 0) + 1); }
  ahora.forEach((x, i) => { const k = JSON.stringify(x), c = cuenta.get(k) || 0; if (c) cuenta.set(k, c - 1); else res.push(i); });
  return res;
}
const deClaves = ({tipo, valor}) => tipo === 'mapa' || ['cubetas', 'bosque'].includes(tipo) && !Array.isArray(valor);      // lo que se señala son claves, no posiciones
function cambios(hl, panel, v, antes, inf, dibujo) {
  if (dibujo.indices && !deClaves(panel)) {
    const a = Array.from(v), b = Array.from(antes);
    const corto = Math.min(a.length, b.length), seguidas = a.length !== b.length && Array.from({length: corto}, (_, i) => i).some(i => !igual(a[i], b[i]));      // ha entrado o salido algo que no está al final
    if (panel.tipo === 'cola' || panel.tipo === 'prioridad' || inf.tipo === 'set' || seguidas) for (const i of nuevos(a, b)) pon(hl, 'updated', i);
    else a.forEach((x, i) => { if (i >= b.length || !igual(x, b[i])) pon(hl, 'updated', i); });
  } else if (deClaves(panel)) { for (const [k, x] of Object.entries(v)) if (!(k in antes) || !igual(x, antes[k])) pon(hl, 'updated', k); }
  else if (panel.tipo === 'rejilla' && antes.length === v.length) v.forEach((f, r) => Array.from(f).forEach((x, c) => { if (!antes[r] || !igual(x, antes[r][c])) pon(hl, 'updated', [r, c]); }));
}

const LEJOS = 40;                             // cuántas llamadas hacia fuera se mira: en una recursión que no acaba hay mil, y ninguna dice nada
/** Los resaltados de un panel. `antes`: su valor en el paso anterior, si se veía igual. `infoEn(n, p)`: lo que se sabe de una variable en ese paso. */
function de(panel, p, antes, dibujo, pasos, infoEn) {
  const hl = enUnPaso(panel, p, antes, dibujo, pasos, (n, x = p) => infoEn(n, x)), donde = ['current', 'casilla', 'labels'];
  // Dentro de una función que no toca esta estructura se sigue viendo por dónde va quien la ha llamado: la arista que mira Kruskal, mientras corre busca(a).
  for (let q = pasos[p.quien], lejos = 0; q && lejos < LEJOS && !donde.some(r => hl[r]); q = pasos[q.quien], lejos++) {
    const suyo = enUnPaso(panel, q, undefined, dibujo, pasos, (n, x = q) => infoEn(n, x), true);
    for (const r of donde) if (suyo[r]) { hl[r] = suyo[r]; hl.de = q.i; }
  }
  return hl;
}
/** `quien`: es para saber por dónde va el que la ha llamado; las llamadas a medias ya están puestas. */
function enUnPaso(panel, p, antes, dibujo, pasos, infoDe, quien = false) {
  const {nombre, tipo, valor: v} = panel, inf = infoDe(nombre), hl = JSON.parse(JSON.stringify(p.resalta[nombre] || {})), cambio = antes !== undefined && antes !== v;
  if (cambio) cambios(hl, panel, v, antes, inf, dibujo);
  if (deClaves(panel)) enMapa(hl, v, inf, p, cambio, pasos);
  else if (dibujo.indices) enLista(hl, v, inf, p, cambio, pasos);
  else if (v.sitio) enMalla(hl, v, inf, p, cambio, pasos);
  else if (tipo === 'rejilla') enRejilla(hl, v, nombre, inf, p, cambio, pasos, infoDe);
  else if (dibujo.nodos) {
    const claves = new Set(dibujo.nodos(v, inf, p.vars));
    if (tipo === 'bipartito') enParejas(hl, claves, nombre, inf, p, pasos, infoDe); else enGrafo(hl, claves, panel, p, pasos, infoDe, quien);
  }
  if (inf.llaman && !dibujo.nodos && !quien) enCasillas(hl, v, nombre, p, pasos, infoDe, dibujo.arbol);
  if (dibujo.indices || tipo === 'mapa') for (const [n, x] of Object.entries(p.vars)) {       // los iteradores que apuntan aquí dentro
    if (!Cuentas.esIterador(x) || x['@'][0] !== nombre || x['@'][1] === null) continue;
    const k = Array.isArray(v) ? Cuentas.sitio(v, x['@'][1]) : x['@'][1];
    if (k !== -1) { pon(hl, 'current', k); rotula(hl, k, n); }
  }
  return hl;
}
return {de, alCargar() { PRIMEROS = new Map(); GRUPOS = new Map(); }};
})();
