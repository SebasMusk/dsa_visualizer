/* Grafos, estén guardados como estén: listas de adyacencia, lista de aristas, matriz, el siguiente de cada uno, o dos lados. */
{
const {RC, BASE, ARISTA, igual, esEntero, esSimple, esPonderada, papel, etiqueta, tienePapel, texto, corta, evalua, activos, rotulador, estrecho} = Visor.util;
const TOPE = 60;
// Un color por grupo: componentes, los dos lados de un grafo bipartito… Se repiten si hay más de ocho.
const GRUPO = ['#4a86d8', '#8a63d2', '#a8703a', '#b25c86', '#1f9e9e', '#c0a040', '#6c7a89', '#5f8f3e'];
const quitado = (hl, id) => !!hl.fuera && hl.fuera.includes(String(id));      // un vértice que ya no cuenta: el centroide que se ha quitado
const relleno = (hl, id) => { const r = papel(hl, id), g = hl.grupo && hl.grupo[id]; return !r && quitado(hl, id) ? '#1d1d24' : g && (!r || r === 'visited') ? GRUPO[(g - 1) % GRUPO.length] : r ? RC[r] : BASE; };

// ── Cada forma de guardarlo → [[u, v, rótulo, ¿tenue?, más rótulo], …] ────────
const DESTINO = ['to', 'v', 'dest', 'destino', 'hasta', 'hacia', 'node', 'nodo', 'b', 'y', 'j'], APARTE = /^(rev|inv|id|idx|i|from|u|desde|origen|a)$/i;
const CAPACIDAD = /^(c|cap|capacity|capacidad|ca)$/i, FLUJO = /^(f|flow|flujo|fl)$/i;
const buscaCampo = (nombres, suyo, re) => nombres.includes(suyo) ? suyo : nombres.find(q => re.test(q));      // el que dice el código o, si no, por su nombre
const campoDe = (x, inf) => inf.campo in x ? inf.campo : esEntero(inf.campo) ? Object.keys(x)[inf.campo] : DESTINO.find(d => esEntero(x[d]));
/** Si los vértices son casillas o estados, {(0, 1): [(0, 0), (1, 1)]}, de cuántas partes es cada uno: entonces (0, 0) es un vecino, y no el 0 con peso 0. */
function partesDe(v) {
  const n = Array.isArray(v) ? [] : Object.keys(v).map(k => /^\(.*,.*\)$|^\[.*,.*\]$/.test(k) ? k.split(',').length : 0);
  return n.length && n.every(x => x === n[0]) ? n[0] : 0;
}
function casillaVecina(x, inf, n, clase) {
  const nombra = y => Cuentas.deParejas(y)[clase], suyo = Array.isArray(x) ? x : Object.values(x), k = esEntero(inf.campo) && Array.isArray(suyo[inf.campo]) ? inf.campo : suyo.findIndex(Array.isArray);
  return k < 0 ? [nombra(suyo.slice(0, n)), suyo.slice(n).map(texto).join(',')] : [nombra(suyo[k]), suyo.filter((_, i) => i !== k).map(texto).join(',')];      // {{a, b}, w}
}
/** Lo que hay en una fila de la lista de adyacencia: a quién lleva, con qué peso, si por ahí ya no se puede pasar y, en un flujo, el coste. */
function vecino(x, inf, origen) {
  if (esSimple(x)) return [x, ''];
  if (Array.isArray(x)) {
    const k = esEntero(inf.campo) ? inf.campo : 0, c = esEntero(inf.capacidad) && x.length > inf.capacidad ? inf.capacidad : -1;      // [v, queda, vuelta]
    const otros = x.filter((_, i) => i !== k && i !== c && String(i) !== origen && (c < 0 || i !== inf.vuelta)).map(texto).join(',');
    return c < 0 ? [x[k], otros] : [x[k], texto(x[c]), !x[c], otros];
  }
  const k = campoDe(x, inf), otros = Object.keys(x).filter(q => q !== k && q !== origen && q !== inf.vuelta && !APARTE.test(q)), c = buscaCampo(otros, inf.capacidad, CAPACIDAD), f = buscaCampo(otros, inf.flujo, FLUJO);
  return c ? [x[k], f ? texto(x[f]) + '/' + texto(x[c]) : texto(x[c]), !x[c], otros.filter(q => q !== c && q !== f).map(q => texto(x[q])).join(',')] : [x[k], otros.map(q => texto(x[q])).join(',')];
}
/** Si cada arista guarda también de dónde sale, en qué campo: en g[u], el que siempre vale u. Eso ya lo dice el dibujo. */
function origenDe(v, inf) {
  const filas = Object.entries(v).filter(([, f]) => f.length), una = filas.length > 1 && filas[0][1][0];
  if (!una || typeof una !== 'object') return undefined;
  const suyo = Array.isArray(una) ? String(esEntero(inf.campo) ? inf.campo : 0) : campoDe(una, inf);
  return Object.keys(una).find(q => q !== suyo && filas.every(([u, f]) => f.every(x => x && String(x[q]) === u)));
}
/** Si las filas guardan números de arista, en su lugar, las aristas: los que dicen a dónde van son esos. */
function resuelve(v, inf, vars) {
  const lista = inf.aristas_en && Cuentas.busca(vars, inf.aristas_en);
  return !inf.aristas_en ? v : v.map(f => Array.isArray(lista) ? f.map(i => lista[i]).filter(x => x !== undefined && x !== null) : []);
}
/** Lo que hay siguiendo un camino: [1, 0]. En un struct, «el segundo» es su segundo campo: auto [a, b] = aristas[i]. */
const llega = (x, camino) => camino.reduce((v, k) => v === null || v === undefined ? v : esEntero(k) && typeof v === 'object' && !Array.isArray(v) ? Object.values(v)[k] : v[k], x);
function resto(x, caminos, aqui = []) {      // el peso: todo lo que no es un extremo
  if (caminos.some(c => igual(c, aqui))) return [];
  const porPuesto = !Array.isArray(x) && caminos.some(c => esEntero(c[aqui.length]));
  return esSimple(x) ? [texto(x)] : (Array.isArray(x) || porPuesto ? Object.values(x).map((y, i) => [i, y]) : Object.entries(x)).flatMap(([k, y]) => resto(y, caminos, [...aqui, k]));
}
const extremos = inf => inf.aristas ? inf.aristas.campos : [[0], [1]];
const cuantos = (v, inf) => Math.max(v.length, inf.n || 0);      // de vector<int> g[100] solo llegan las filas que se usan, pero puede haber vértices más allá
const hayArista = x => x === true || typeof x === 'number' && x !== 0 && Math.abs(x) < 1e8;      // ni 0 ni «infinito»
const FORMAS = {
  grafo(v, inf) {
    const n = partesDe(v), clase = n && Object.keys(v)[0][0] === '[' ? 1 : 0, de = n ? undefined : origenDe(v, inf);
    return Object.entries(v).flatMap(([u, vs]) => vs.map(x => { const [b, ...mas] = n && !esSimple(x) ? casillaVecina(x, inf, n, clase) : vecino(x, inf, de); return [u, String(b), ...mas]; }));
  },
  aristas(v, inf) {
    const [a, b] = extremos(inf), c = v[0] && !Array.isArray(v[0]) && Object.keys(v[0]).indexOf(buscaCampo(Object.keys(v[0]), inf.capacidad, CAPACIDAD)), hayCap = esEntero(c) && c >= 0;
    const de = x => { const cap = hayCap && Object.values(x)[c]; return hayCap ? [texto(cap), !cap, resto(x, [a, b, esEntero(b[0]) ? [c] : [Object.keys(x)[c]]]).join(',')] : [resto(x, [a, b]).join(',')]; };
    return v.map(x => [String(llega(x, a)), String(llega(x, b)), ...de(x)]).filter(e => e[0] !== '0' || e[1] !== '0');      // 0–0: aún sin leer
  },
  matriz(v) { const conPeso = v.some(f => f.some(x => hayArista(x) && x !== 1 && x !== true)); return v.flatMap((f, i) => f.map((x, j) => hayArista(x) && i !== j && [String(i), String(j), conPeso ? texto(x) : '']).filter(Boolean)); },
  funcional: v => v.map((x, i) => [String(i), String(x), '']).filter(([a, b]) => a !== '0' || b !== '0' || v.lastIndexOf(0) > 0),
  bipartito: (v, inf) => v.flatMap((vs, u) => vs.map(x => { const [b, t] = vecino(x, inf); return ['i' + u, 'd' + b, t]; })),
};
const nodosDe = {
  grafo: v => Array.isArray(v) ? v.map((_, i) => String(i)) : Object.keys(v), funcional: v => v.map((_, i) => String(i)),
  matriz: v => v.length <= 21 ? v.map((_, i) => String(i)) : [], bipartito: (v, inf) => v.flatMap((vs, u) => vs.length ? ['i' + u] : []), aristas: () => [],
};

// ── Dónde va cada nodo ────────────────────────────────────────────────────────
// Se colocan una vez, con todas las aristas que llegará a tener el grafo: así no se mueven mientras se lee la entrada.
let cache = new Map();
function plano(ctx, forma) {
  const n = ctx.nombre + ':' + forma;
  if (cache.has(n)) return cache.get(n);
  const claves = new Set(), pares = new Map(), residuo = new Set(), inicial = new Map(), inf = ctx.info, gastan = (inf.senales || []).some(s => s === 'fila_mengua' || s === 'fila_borra');
  const idas = [];                                     // si se van quitando aristas, como en un circuito de Euler: cuáles faltan, y entre qué pasos
  let ultimo = null, lista = true, largo = 0, habia = new Set();          // `largo`: letras del rótulo más largo de una arista
  for (const p of ctx.pasos) {
    if (!p.vars[ctx.nombre] || !inf.aristas_en && p.vars[ctx.nombre] === ultimo || typeof p.vars[ctx.nombre] !== 'object' || !DIBUJO[forma].vale(p.vars[ctx.nombre], inf)) continue;
    const g = resuelve(p.vars[ctx.nombre], inf, p.vars);
    ultimo = inf.aristas_en ? g : p.vars[ctx.nombre]; lista = Array.isArray(g);
    for (const k of nodosDe[forma](g, inf)) claves.add(k);
    const ahora = new Set();
    for (const [a, b, t, tenue, mas] of FORMAS[forma](g, inf)) if (forma !== 'grafo' || !lista || +b >= 0 && +b < cuantos(g, inf)) {
      const k = a + '>' + b;
      ahora.add(k);
      claves.add(a); claves.add(b); largo = Math.max(largo, String(t).length + (mas ? 3 + mas.length : 0));
      if (!pares.has(k)) { pares.set(k, [a, b]); inicial.set(k, t); if (tenue) residuo.add(k); }        // nace vacía: es la vuelta de una arista de flujo
    }
    if (gastan) {
      const faltan = [...habia].filter(k => !ahora.has(k)), otro = faltan.length > 2;      // de golpe, muchas: se ha vaciado para otro caso
      for (const x of idas) if (x.hasta === Infinity && (otro || ahora.has(x.k))) x.hasta = p.i;
      if (!otro) for (const k of faltan) idas.push({k, desde: p.i, hasta: Infinity});
      habia = ahora;
    }
  }
  const usados = new Set([...pares.values()].flat()), desde0 = usados.has('0');
  if (lista && (inf.letra_fila || inf.letra) && usados.size) for (const k of claves) if (!usados.has(k)) claves.delete(k);        // de las letras, solo las que tienen alguna arista
  if (lista && !desde0 && claves.size > 1) claves.delete('0');       // en 1..n, el 0 sobra
  if (lista && ctx.N) for (const k of claves) if (!usados.has(k) && +k >= ctx.N + !desde0) claves.delete(k);      // int g[100]: de lo que sobra no se dibuja nada
  const ids = [...claves].sort((a, b) => !isNaN(a) && !isNaN(b) ? a - b : a.length - b.length || (a < b ? -1 : 1));
  const simetrica = v => v.every((f, i) => f.every((x, j) => i === j || !v[j] || hayArista(x) === hayArista(v[j][i])));
  const dirigido = forma === 'funcional' || (forma === 'aristas' ? !!(inf.aristas && inf.aristas.dirigida) : forma === 'matriz' ? !inf.simetrica && !!ultimo && !simetrica(ultimo)
    : forma !== 'bipartito' && [...pares].some(([k, [a, b]]) => !residuo.has(k) && (!pares.has(b + '>' + a) || residuo.has(b + '>' + a))));
  const r = {ids, dirigido, residuo, inicial, idas, largo: residuo.size ? 2 * largo : largo, bloques: ids.length > TOPE ? null : forma === 'bipartito' ? [lados(ids)] : Colocar.casillas(ids, [...pares.values()]) || Colocar.grafo(ids, [...pares.values()], dirigido)};
  cache.set(n, r);
  return r;
}
function lados(ids) {
  const izq = ids.filter(x => x[0] === 'i'), der = ids.filter(x => x[0] === 'd'), alto = Math.max(izq.length, der.length), pos = new Map();
  for (const [x, col] of [[0, izq], [2.6, der]]) col.forEach((id, i) => pos.set(id, {x, y: (alto - col.length) / 2 + i}));
  return {pos, w: 2.6, h: alto - 1};
}
function encaja(P, W, forma) {                 // si hay sitio, los nodos se separan lo que pida el rótulo más largo
  for (const dx of [Math.min(190, 52 + 7.4 * P.largo), 86]) if (dx >= 86) {
    const E = Colocar.encajar(P.bloques, W, {dx, dy: forma === 'bipartito' ? 46 : 66 * Math.min(1.3, dx / 86), r: 18, maxH: 330});
    if (E.f === 1 || dx === 86) return E;
  }
}

// ── Pintar ────────────────────────────────────────────────────────────────────
const altoGrafo = (P, W, forma) => P.bloques && P.ids.length ? Math.max(110, encaja(P, W, forma).alto) : 90;
function pinta(L, v, ctx, forma, H, elegidas = new Set()) {
  const P = plano(ctx, forma), {hl, info: inf} = ctx;
  if (!P.ids.length) return L.aviso('Grafo vacío');
  if (!P.bloques) return L.aviso('Son ' + P.ids.length + ' nodos: demasiados para dibujarlos. Prueba con una entrada más pequeña.');
  const {pos, r, alto} = encaja(P, L.W, forma), dy = Math.max(0, (H - alto) / 2), actual = new Set((hl.current || []).map(String)), aristas = [], hay = new Map(), tenues = new Set();
  for (let [a, b, t, tenue, mas] of FORMAS[forma](resuelve(v, inf, ctx.vars), inf)) {
    const k = a + '>' + b, antes = P.inicial.get(k);
    if (P.residuo.size && !P.residuo.has(k)) { tenue = false; if (/^\d+$/.test(t) && /^\d+$/.test(antes)) t = antes - t + '/' + antes; }      // flujo / capacidad
    if (mas) t += ' a ' + mas;               // y a cuánto sale
    if (!hay.has(k)) { hay.set(k, t); if (tenue) tenues.add(k); }
    else if (!tenue) { hay.set(k, tenues.has(k) || hay.get(k) === t ? t : hay.get(k) + ' ' + t); tenues.delete(k); }      // dos aristas entre los mismos nodos
  }
  // Si una arista recta pasaría por encima de un tercer nodo, se curva para esquivarlo.
  const esquiva = (a, b) => {
    const A = pos.get(a), B = pos.get(b), dx = B.x - A.x, dy = B.y - A.y, L2 = dx * dx + dy * dy || 1;
    for (const id of P.ids) if (id !== a && id !== b) {
      const p = pos.get(id), t = ((p.x - A.x) * dx + (p.y - A.y) * dy) / L2, lado = (p.x - A.x) * dy - (p.y - A.y) * dx;
      if (t > .05 && t < .95 && Math.abs(lado) / Math.sqrt(L2) < r + 3) return (lado >= 0 ? 1 : -1) * 2.3 * (r + 6);
    }
    return 0;
  };
  const camino = new Set((hl.path || []).slice(1).map((x, i) => hl.path[i] + '>' + x)), pareja = forma === 'bipartito' && inf.pareja && ctx.vars[Object.keys(ctx.vars).find(k => k.split('.').pop() === inf.pareja.split('.').pop())];
  for (const [k, w] of hay) {
    const [a, b] = k.split('>'), vuelta = b + '>' + a, ida = hay.has(vuelta);
    if (!pos.has(a) || !pos.has(b) || P.residuo.has(k)) continue;                         // la vuelta de una arista de flujo: ya lo dice la ida, con su 2/3
    if (ida && igual(hay.get(vuelta), w) && !P.dirigido && +b < +a) continue;             // no dirigida: se pinta una vez
    if (ida && !P.dirigido && igual(hay.get(vuelta), w) && isNaN(a) && b < a) continue;
    const enCamino = camino.has(k) || camino.has(vuelta), padre = hl.padre && (String(hl.padre[b]) === a || !P.dirigido && String(hl.padre[a]) === b);
    const viva = a !== b && actual.has(a) && actual.has(b), casada = pareja && pareja[+b.slice(1)] === +a.slice(1);
    const doble = a !== b && ida && !P.residuo.has(vuelta) && (P.dirigido || !igual(hay.get(vuelta), w)), puesta = casada || elegidas.has(k) || elegidas.has(vuelta);
    aristas.push({id: k, a, b, texto: w, flecha: P.dirigido, curva: a !== b && forma !== 'bipartito' && esquiva(a, b) || (doble ? 18 : 0), tenue: tenues.has(k) || !viva && (quitado(hl, a) || quitado(hl, b)),
      color: viva ? RC.frontier : puesta ? RC.visited : enCamino ? RC.path : padre ? RC.visited : ARISTA, grosor: viva || enCamino || puesta ? 3.4 : padre ? 2.8 : 1.6});
  }
  for (const {k, desde, hasta} of P.idas) {          // por las que ya se ha pasado y se han quitado
    const [a, b] = k.split('>');
    if (ctx.paso.i < desde || ctx.paso.i >= hasta || hay.has(k) || !pos.has(a) || !pos.has(b) || !P.dirigido && (hay.has(b + '>' + a) || +b < +a)) continue;
    const viva = a !== b && actual.has(a) && actual.has(b);
    aristas.push({id: k, a, b, texto: '', flecha: P.dirigido, tenue: !viva, curva: a !== b && esquiva(a, b) || (P.dirigido && (hay.has(b + '>' + a) || P.idas.some(x => x.k === b + '>' + a)) ? 18 : 0), color: viva ? RC.frontier : '#2f8f63', grosor: viva ? 3.4 : 2});
  }
  const llama = rotulador(inf, null, 0, forma === 'funcional' ? 1 : 0), nombre = id => isNaN(id) ? Cuentas.escribeClave(id) : llama(id);      // si cada vértice es una letra, se ve la letra
  L.red(P.ids.map(id => ({id, ...pos.get(id), y: pos.get(id).y + dy, r, sitio: forma === 'bipartito' ? id[0] : '', texto: forma === 'bipartito' ? id.slice(1) : nombre(id), relleno: relleno(hl, id),
    borde: tienePapel(hl, id, 'current') ? '#fff' : quitado(hl, id) ? '#4a4a56' : undefined, etiqueta: etiqueta(hl, id)})), aristas);
}

// ── Los dibujos ───────────────────────────────────────────────────────────────
const deEnteros = v => Array.isArray(v) && v.length > 0 && v.every(f => Array.isArray(f) && f.every(x => Number.isInteger(x) && x >= -1 && x <= 1e6));
const DIBUJO = {
  grafo: {nombre: 'Grafo', vale(v, inf) {
    if (!v || typeof v !== 'object' || '@' in v) return false;
    const filas = Object.values(v), arr = Array.isArray(v);
    if (filas.length === 0) return !arr;
    if (!filas.every(Array.isArray)) return false;
    if (partesDe(v)) return filas.every(f => f.every(x => x !== null && typeof x === 'object'));
    if (inf.aristas_en) return arr && filas.every(f => f.every(esEntero));
    if (filas.some(f => f.length) && filas.every(f => f.every(x => x && typeof x === 'object' && !Array.isArray(x) && !('@' in x) && campoDe(x, inf) !== undefined))) return true;       // structs: {to, w}
    return esPonderada(v, inf) || filas.every(f => f.every(x => arr ? Number.isInteger(x) && x >= -1 && x <= cuantos(v, inf) : typeof x !== 'object'));
  }},
  matriz: {nombre: 'Grafo (matriz)', vale: v => Array.isArray(v) && v.length > 1 && v.length <= 80 && v.every(f => Array.isArray(f) && f.length === v[0].length && f.every(esSimple)) && Math.abs(v.length - v[0].length) < 2},
  funcional: {nombre: 'Grafo (siguiente)', vale: v => Array.isArray(v) && v.length > 1 && v.every(x => esEntero(x) && x >= 0 && x <= v.length)},
  bipartito: {nombre: 'Dos lados', vale: v => deEnteros(v) && v.some(f => f.length)},
};
for (const [forma, d] of Object.entries(DIBUJO)) Visor.dibujo({id: forma, nombre: d.nombre, entero: true, vale: d.vale,
  alCargar() { cache = new Map(); },
  nodos: (v, inf, vars) => [...new Set([...nodosDe[forma](v, inf), ...FORMAS[forma](resuelve(v, inf, vars), inf).flatMap(e => [e[0], e[1]])])],
  pide(m, W) {                                 // lo más estrecho en lo que casi no encoge ni se pone mucho más alto
    const P = plano(m.ctx, forma), alto = P.bloques && P.ids.length && encaja(P, W, forma).alto;
    for (let w = 140; alto && w < W; w += 20) { const E = encaja(P, w, forma); if (E.f >= .84 && E.alto <= 1.3 * alto) return w; }
    return Infinity;
  },
  alto: (v, W, inf, ctx) => altoGrafo(plano(ctx, forma), W, forma), pinta: (L, v, ctx) => pinta(L, v, ctx, forma, L.H)});

// Una lista de aristas se ve de las dos maneras: el grafo que forman y, debajo, la lista en su orden.
const enFila = (v, inf) => { const [a, b] = extremos(inf), entre = inf.aristas && inf.aristas.dirigida ? '→' : '–'; return v.map(x => { const p = resto(x, [a, b]).join(','); return llega(x, a) + entre + llega(x, b) + (p && ' ' + p); }); };
/** En Kruskal, las aristas que se quedan: las que se estaban mirando cuando una raíz del DSU dejó de serlo. */
let uniones = new Map();
function quedan(ctx) {
  const inf = ctx.info;
  if (!inf.aristas || inf.aristas.dirigida) return [];
  if (!uniones.has(ctx.nombre)) {
    const res = [], raiz = (x, i) => x === i || x < 0;
    let par = null;
    ctx.pasos.forEach((p, i) => {
      const [x, y] = inf.aristas.nombres.map(n => evalua(n, p)), antes = i && ctx.pasos[i - 1].vars;
      if (x !== undefined && y !== undefined && activos(inf.recorre, p).length) par = x + '>' + y;
      for (const [n, v] of Object.entries(p.vars)) if (par && antes && v !== antes[n] && Array.isArray(v) && Array.isArray(antes[n]) && v.length === antes[n].length && ctx.infoDe(n).vista === 'bosque' && !p.sinCambio.has(n) &&
        v.some((z, j) => esEntero(z) && raiz(antes[n][j], j) && !raiz(z, j))) res.push([i, par]);
    });
    uniones.set(ctx.nombre, res);
  }
  return uniones.get(ctx.nombre).filter(([i]) => i <= ctx.pasos.indexOf(ctx.paso)).map(x => x[1]);
}
DIBUJO.aristas = {vale: (v, inf) => Array.isArray(v) && v.length > 0 && v.every(x => x && typeof x === 'object' && !('@' in x) && extremos(inf).every(c => { const y = llega(x, c); return esEntero(y) && y >= -1 || typeof y === 'string'; }))};
Visor.dibujo({id: 'aristas', nombre: 'Aristas', entero: true, vale: DIBUJO.aristas.vale,
  alCargar() { uniones = new Map(); },
  nodos: (v, inf) => [...new Set(FORMAS.aristas(v, inf).flatMap(e => [e[0], e[1]]))],
  pide(m, W) { const P = plano(m.ctx, 'aristas'); return estrecho(m, W, (v, w) => ({f: P.bloques && P.ids.length ? encaja(P, w, 'aristas').f : 1, alto: this.alto(v, w, {...m.ctx.info}, m.ctx)})); },
  alto(v, W, inf, ctx) { const f = enFila(v, inf); return altoGrafo(plano(ctx, 'aristas'), W, 'aristas') + Visor.util.celdas.alto(f, W, inf) + 6; },
  pinta(L, v, ctx) {
    const {info: inf, vars, prev, nombre} = ctx, f = enFila(v, inf), abajo = Visor.util.celdas.alto(f, L.W, inf), antes = prev && prev.vars[nombre];
    pinta(L, v, ctx, 'aristas', L.H - abajo - 6, new Set(quedan(ctx)));
    const hl = {}, [x, y] = ctx.hl.current && inf.aristas ? inf.aristas.nombres.map(n => evalua(n, ctx.marca)) : [], [a, b] = extremos(inf);
    if (x !== undefined) hl.current = v.map((e, i) => llega(e, a) === x && llega(e, b) === y ? i : -1).filter(i => i >= 0);
    if (Array.isArray(antes) && antes !== v) hl.updated = v.map((e, i) => i >= antes.length || !igual(e, antes[i]) ? i : -1).filter(i => i >= 0);
    Visor.util.celdas.pinta(L, f, {...ctx, hl}, {y0: L.H - abajo});
  }});
}
