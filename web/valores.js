/* valores.js — qué ha hecho cada línea del código, para escribirlo a su lado:
 *
 *     for (int i = 0; i < n; i++)     i = 0 1 2 3
 *         if (a[i] > mejor)           ✓ ✗ ✗ ✓
 *             mejor = a[i];           mejor = 5 8
 *
 * La traza dice qué línea hizo cada cambio (`tras`), qué decidió cada if (`si`) y qué devolvió cada función.
 * Aquí no se toca la página: apunta() lee la traza una vez y html() da el texto de una línea en un paso.
 */
const Valores = (() => {
'use strict';
const NADA = '¿?', MAX_CELDAS = 3, MAX_HISTORIA = 8, VENTANA = 80;
const igual = (a, b) => a === b || typeof a === 'object' && JSON.stringify(a) === JSON.stringify(b);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const corta = (s, n) => s.length > n ? s.slice(0, Math.max(1, n - 1)) + '…' : s;
/** «999 980 vueltas» */
const cuantas = n => String(n).replace(/\B(?=(\d{3})+$)/g, n > 9999 ? '\u00a0' : '') + (n === 1 ? ' vuelta' : ' vueltas');
const esRef = v => v !== null && typeof v === 'object' && '@' in v;

// ── Un valor en pocas letras ──────────────────────────────────────────────────
// ctx: {py: ¿es Python?, nodos: los de ese paso, numero: cómo se abrevian los números}
// n: tamaño real, si la lista viene recortada. par: las listas de dentro son pares o tuplas
function breve(v, ctx, max = 26, n = 0, par = false) {
  if (v === null) return ctx.py ? 'None' : 'nullptr';
  if (typeof v === 'boolean') return ctx.py ? v ? 'True' : 'False' : String(v);
  if (typeof v === 'number') return ctx.numero(String(v));
  if (typeof v === 'string') v = v.replace(/\0/g, '');               // char s[N], con el texto a partir de s + 1
  if (typeof v === 'string') return v === NADA || /^(-?\d{16,}|-?∞|NaN|…|-?\d+…\d+ \(\d+ cifras\))$/.test(v) ? ctx.numero(v) : /^((memoria )?liberada|→ .*)$/.test(v) ? corta(v, max) : "'" + corta(v, max - 2) + "'";
  if (esRef(v)) return nombre(v, ctx);
  if (Array.isArray(v)) {
    if (!v.length) return '[ ]';
    const veces = n || v.length;
    if (veces > 3 && v.every(x => igual(x, v[0]))) return veces + ' × ' + breve(v[0], ctx, max - 6, 0, par);
    return '[' + junta(v.map(x => () => dentro(x, ctx, 12, par)), max - 2, ' ') + ']';
  }
  return '{' + junta(Object.values(v).map(x => () => breve(x, ctx, 12)), max - 2, ', ') + '}';
}
const plana = v => Array.isArray(v) && v.length < 6 && v.every(x => x === null || typeof x !== 'object' || esRef(x));
/** Lo que hay en una casilla: (4,1) si es un par. */
const dentro = (v, ctx, max, par) => par && plana(v) ? '(' + junta(v.map(x => () => breve(x, ctx, 12)), max, ',') + ')' : breve(v, ctx, max, 0, par);
function junta(partes, max, entre) {
  let s = '';
  for (let i = 0; i < partes.length; i++) {
    const t = partes[i]();
    if (i && s.length + entre.length + t.length > max) return s + entre + '…';
    s += (i ? entre : '') + t;
  }
  return s;
}
function nombre(ref, ctx) {
  if (Cuentas.esIterador(ref)) {
    const a = Cuentas.apuntado(ref, ctx.vars || {});
    return a.fin ? 'end()' : (a.clave === undefined ? '' : Cuentas.escribeClave(a.clave) + ': ') + (a.valor === undefined ? a.donde : dentro(a.valor, ctx, 16, true));
  }
  const n = ctx.nodos[ref['@']];
  if (!n) return 'fuera de la vista';
  if (n.t === 'dict') return '{' + corta(Object.keys(n.c).join(','), 10) + '}';
  const c = Object.values(n.c).find(x => x !== null && typeof x !== 'object' && x !== NADA);
  return n.t + (c === undefined ? '' : '(' + corta(ctx.numero(String(c)), 8) + ')');
}

// ── Qué ha cambiado de una variable ───────────────────────────────────────────
// Devuelve [{que: 'dist[3]', op: '=', v: '7', de: 'celda'}, …]
//   op: «=», «+» y «−» si entra o sale algo, «→» en un puntero.   de: 'suelta', 'entera', 'celda' o 'bolsa'
const BOLSAS = ['set', 'heap', 'deque', 'stack'], DE_PARES = [...BOLSAS, 'tuple_list', 'weighted_adj', 'tuple'];
const esSuelta = v => v === null || typeof v !== 'object' || esRef(v);
function entera(que, v, inf, ctx, max = 30) {
  if (inf.bits && Number.isInteger(v) && v >= 0) return {que, op: '=', v: v.toString(2) + '₂', de: 'suelta'};
  const tupla = inf.tipo === 'tuple' || !inf.tipo && plana(v), puntero = v === null || esRef(v) || inf.tipo === 'ptr' || inf.tipo === 'iter';
  return {que, op: puntero ? '→' : '=', v: puntero && typeof v === 'string' ? v.replace(/^→ /, '') : tupla ? dentro(v, ctx, max, true) : breve(v, ctx, max, inf.n, DE_PARES.includes(inf.tipo)), de: esSuelta(v) || tupla ? 'suelta' : 'entera'};
}
function cambios(que, a, b, inf, ctx) {
  const todo = [entera(que, a, inf, ctx)], par = DE_PARES.includes(inf.tipo);
  if (b === undefined || esSuelta(a) || esSuelta(b) || todo[0].de === 'suelta' || Array.isArray(a) !== Array.isArray(b)) return todo;
  const res = [], bolsa = BOLSAS.includes(inf.tipo) || (inf.senales || []).includes('heapq');
  const cabe = bolsa ? deBolsa(que, a, b, res, ctx) : difiere(que, a, b, inf.tipo === 'map', res, ctx, par, inf.casillas);
  return cabe && (res.length || !bolsa) ? res : todo;                // sin diferencias: ha cambiado una parte que no se enseña
}
function sobran(a, b) {                     // lo que está en `a` y no en `b`, contando repetidos
  const cuenta = new Map(), res = [];
  for (const x of b) { const k = JSON.stringify(x); cuenta.set(k, (cuenta.get(k) || 0) + 1); }
  for (const x of a) { const k = JSON.stringify(x), c = cuenta.get(k) || 0; if (c) cuenta.set(k, c - 1); else res.push(x); }
  return res;
}
function deBolsa(que, a, b, res, ctx) {
  const entran = sobran(a, b), salen = sobran(b, a);
  if (entran.length + salen.length > MAX_CELDAS) return false;
  for (const x of salen) res.push({que, op: '−', v: dentro(x, ctx, 16, true), de: 'bolsa'});
  for (const x of entran) res.push({que, op: '+', v: dentro(x, ctx, 16, true), de: 'bolsa'});
  return true;
}
/** Añade a `res` las diferencias; false si son demasiadas y sale mejor escribirlo entero. */
function difiere(que, a, b, mapa, res, ctx, par, casillas) {
  if (a.mapa) return difiere(que, Object.fromEntries(a), Object.fromEntries(b), true, res, ctx, par);      // map<int, int> g[N]:  g[a][b] = 7
  const mete = c => { res.push(c); return res.length <= MAX_CELDAS; };
  const celda = (k, x, y, punto) => {
    const q = que + (punto ? '.' + k : '[' + (typeof k === 'string' ? Cuentas.escribeClave(k) : k) + ']');
    if (!esSuelta(x) && !esSuelta(y) && Array.isArray(x) === Array.isArray(y) && !(par && plana(x) && plana(y))) return difiere(q, x, y, false, res, ctx, par);
    return mete({que: q, op: x === null || esRef(x) ? '→' : '=', v: dentro(x, ctx, 16, par), de: 'celda'});
  };
  if (!Array.isArray(a)) {
    for (const k in b) if (!(k in a) && !mete({que, op: '−', v: Cuentas.escribeClave(k), de: 'bolsa'})) return false;
    for (const k in a) if (!(k in b && igual(a[k], b[k])) && !celda(k, a[k], k in b ? b[k] : null, !mapa && !ctx.py)) return false;
    return true;
  }
  const n = Math.min(a.length, b.length);
  if (a.length !== b.length) {              // ha crecido o menguado: por el final o, si sale algo, por el principio
    const [largo, corto, op] = a.length > b.length ? [a, b, '+'] : [b, a, '−'];
    let sueltos = null;
    if (corto.every((x, i) => igual(x, largo[i]))) sueltos = largo.slice(n);
    else if (corto.every((x, i) => igual(x, largo[i + largo.length - n]))) sueltos = largo.slice(0, largo.length - n);
    return !!sueltos && sueltos.length <= MAX_CELDAS && sueltos.every(x => mete({que, op, v: dentro(x, ctx, 16, par), de: 'bolsa'}));
  }
  for (let i = 0; i < n; i++) if (!igual(a[i], b[i]) && !celda(casillas ? casillas[i] : i, a[i], b[i])) return false;
  return true;
}
/** Como se llama la variable en esa línea: en una función puede ser un parámetro, y en un método no se escribe el objeto. */
const sale = (x, codigo) => new RegExp('(^|\\W)' + x.replace(/\W/g, '\\$&') + '(\\W|$)').test(codigo);
function llamada(n, codigo, alias) {
  const corto = n.replace(/^.*\./, '').replace('[]', '');
  return sale(n, codigo) ? n : alias.find(x => sale(x, codigo)) || (sale(corto, codigo) ? corto : n);
}
/** Un nodo se llama como el puntero que lleva a él: «cur->next», y si no hay ninguno, «Node(5).next». */
function campo(id, k, paso, ctx, codigo) {
  const son = Object.keys(paso.vars).filter(n => esRef(paso.vars[n]) && paso.vars[n]['@'] === +id), v = son.find(n => sale(n, codigo)) || son[0];
  return v ? v + (ctx.py ? '.' : '->') + k : nombre({'@': id}, ctx) + '.' + k;
}

// ── De la traza a lo que ha hecho cada línea ──────────────────────────────────
/** Map(línea → [{i: paso, que, op, v}, …]), en orden. `pasos` son los de la traza ya desplegados. */
function apunta(traza, pasos, info, numero) {
  const lineas = new Map(), py = traza.lenguaje !== 'cpp';
  const pon = (l, i, c) => { if (l) { if (!lineas.has(l)) lineas.set(l, []); lineas.get(l).push({i, ...c}); } };
  const comoAhi = (n, l) => llamada(n, traza.codigo[l - 1] || '', info(n).alias || []);
  traza.pasos.forEach((q, i) => {
    const p = pasos[i], antes = i ? pasos[i - 1] : {vars: {}, nodos: {}, salida: 0}, ctx = {py, nodos: p.nodos, vars: p.vars, numero}, c = q.llamada, args = c && c.args || [], ya = new Set([...args, ...q.vuelven || [], 'self', 'this']);
    for (const [l, si] of q.si || []) pon(l, i, {que: '', op: '?', v: si ? '✓' : '✗', de: 'si'});
    if (c && c.tipo === 'entra') for (const n of args) if (n in p.vars && p.vars[n] !== NADA && n !== 'self' && n !== 'this') pon(p.linea, i, entera(n, p.vars[n], info(n), ctx, 20));
    if (c && c.valor !== undefined) pon(p.linea, i, {que: '', op: '→', v: esRef(c.valor) ? nombre(c.valor, ctx) : (p.llamada || c).valor, de: 'da'});
    if (q.salta) return void pon(q.salta[0], i, {que: '', op: '', v: '⋯ ' + cuantas(q.salta[1]) + ' más', de: 'salto'});      // lo que haya cambiado lo han hecho varias líneas
    if (!q.tras) return;
    // for (auto& x : v) cin >> x;  Al empezar la vuelta x es lo que hubiera ahí, y en la misma línea pasa a ser otra cosa: lo de antes solo se ve en ese paso.
    const r = traza.pasos[i - 1], empieza = r && r.tras === q.tras && (r.vueltas || []).some(([l]) => l === q.tras) && !(q.vueltas || []).some(([l]) => l === q.tras);
    for (const [n, v] of Object.entries(q.cambia || {})) {
      if (ya.has(n) || info(n).deriva || info(n).recuerda || v === NADA || v === '' && !py && !(n in antes.vars) || Array.isArray(v) && v.length && v.every(x => x === NADA)) continue;
      const suyos = cambios(comoAhi(n, q.tras), v, antes.vars[n], info(n), ctx), van = lineas.get(q.tras) || [];
      if (empieza && n in (r.cambia || {}) && suyos.some(x => x.de === 'suelta'))
        for (let k = van.length; k-- && van[k].i >= i - 1;) if (van[k].i < i && van[k].de === 'suelta' && suyos.some(x => x.que === van[k].que)) van[k].hasta = i;
      for (const x of suyos) pon(q.tras, i, x);
    }
    for (const [id, n] of Object.entries(q.nodos || {})) {      // un nodo nuevo ya se ve en el puntero que lo estrena
      const m = antes.nodos[id];
      if (n && m && !n.deriva) for (const k in n.c) if (!igual(n.c[k], m.c[k])) for (const x of cambios(campo(id, k, p, ctx, traza.codigo[q.tras - 1] || ''), n.c[k], m.c[k], {}, ctx)) pon(q.tras, i, x);
    }
    const escrito = traza.salida.slice(antes.salida, p.salida).replace(/[ \t]*\n/g, '⏎').trim();
    if (escrito) pon(q.tras, i, {que: 'escribe', op: '', v: corta(escrito, 24), de: 'escribe'});
  });
  for (const [l, ev] of lineas) lineas.set(l, alinea(ev, pasos, info, {py, numero}));
  return lineas;
}
/** «a, b = 3, 3» puede cambiar solo una de las dos. Se apuntan las dos, para que cada columna sea una vuelta. */
function alinea(ev, pasos, info, base) {
  const sueltas = [...new Set(ev.filter(e => e.de === 'suelta').map(e => e.que))];
  if (sueltas.length < 2) return ev;
  const res = [];
  for (let a = 0, b; a < ev.length; a = b) {
    for (b = a; b < ev.length && ev[b].i === ev[a].i;) b++;
    const tanda = ev.slice(a, b), p = pasos[ev[a].i];
    if (tanda.some(e => e.de === 'suelta')) for (const n of sueltas)
      if (n in p.vars && p.vars[n] !== NADA && !tanda.some(e => e.que === n)) tanda.push({i: p.i, ...entera(n, p.vars[n], info(n), {...base, nodos: p.nodos, vars: p.vars})});
    res.push(...tanda);
  }
  return res;
}

// ── El texto de una línea en un paso ──────────────────────────────────────────
const pegado = g => g.op === '+' || g.op === '−';
const cabecera = g => g.que.length + (g.op === '?' || !g.op ? g.que ? 1 : 0 : pegado(g) ? 1 : g.que ? 3 : 2);
const ancho = (g, k) => g.vs.slice(-k).reduce((s, e) => s + e.v.length + 1 + pegado(g), cabecera(g) - 1);
/** Lo último que ha hecho la línea hasta el paso `cur`, en no más de `hueco` letras si puede ser. `detalle(suceso)`: con qué números ha decidido un if. */
function resume(sucesos, cur, hueco, codigo, detalle) {
  let a = 0, b = sucesos.length;
  while (a < b) { const m = a + b >> 1; if (sucesos[m].i <= cur) a = m + 1; else b = m; }
  if (!a) return null;
  const grupos = new Map(), desde = Math.max(0, a - VENTANA);
  for (let k = desde; k < a; k++) {
    if (sucesos[k].hasta <= cur) continue;
    const e = sucesos[k], c = e.que + e.op, g = grupos.get(c) || {que: e.que, op: e.op, de: e.de, vs: []};
    g.vs.push(e); g.ultimo = k; grupos.delete(c); grupos.set(c, g);
  }
  // Primero, el último valor de cada cosa, empezando por lo más reciente; luego, historia mientras quepa.
  const todos = [...grupos.values()].reverse(), van = [], hay = todos.some(g => g.de !== 'celda');
  let celdas = hay ? 3 : 6, libre = hueco - (todos.some(g => g.de === 'celda') ? 4 : 1);
  for (const g of todos) {
    if (g.de === 'celda' && !celdas--) continue;
    const w = ancho(g, 1) + (van.length ? 3 : 0);
    if (van.length && w > libre) break;
    g.k = 1; libre -= w; van.push(g);
  }
  const si = van.find(g => g.de === 'si'), que = si && si.vs[si.vs.length - 1];
  if (detalle && que && que.i === cur) {       // si lo acaba de decidir, mejor con qué números que lo que salió otras veces
    const d = detalle(que);
    if (d && d.length < libre) { si.con = d; libre -= d.length + 1; }
  }
  const sueltas = van.filter(g => g.de === 'suelta'), tandas = [...sueltas.length ? [sueltas] : [], ...van.filter(g => g.de !== 'suelta' && g.de !== 'entera').map(g => [g])];
  for (let sigue = true; sigue;) {
    sigue = false;
    for (const gs of tandas) {               // las sueltas, todas a la vez
      const quedan = gs.filter(g => g.vs.length > g.k), w = quedan.reduce((s, g) => s + g.vs[g.vs.length - 1 - g.k].v.length + 1 + pegado(g), 0);
      if (!quedan.length || quedan[0].k >= MAX_HISTORIA || w > libre) continue;
      for (const g of quedan) g.k++;
      libre -= w; sigue = true;
    }
  }
  // Se leen en el orden en que salen en el código; las casillas, en el que se han tocado.
  const sitio = g => g.de === 'si' ? -1 : g.de === 'celda' || !g.que ? 1e6 + g.ultimo : codigo.search(new RegExp('\\b' + g.que.split(/\W/)[0] + '(?!\\w)')) >>> 0;
  van.sort((x, y) => sitio(x) - sitio(y) || x.ultimo - y.ultimo);
  if (!van.length) return null;
  const primera = van[0], cortada = primera.de !== 'entera' && primera.de !== 'celda' && primera.k < primera.vs.length;
  return {van, faltan: van.some(g => g.de === 'celda') && van.length < todos.length && !cortada};
}
function html(sucesos, cur, hueco, codigo, detalle) {
  const r = resume(sucesos, cur, hueco, codigo, detalle);
  if (!r) return '';
  return (r.faltan ? '<span class="vg"><i>…</i></span>' : '') + r.van.map(g => {
    const vs = g.vs.slice(-g.k), pre = pegado(g) ? g.op : '';
    const valor = (e, i) => (g.con && i === vs.length - 1 ? '<i class="vcon">' + esc(g.con) + '</i> ' : '') + '<b class="' + (g.de !== 'si' ? 'vv' : e.v === '✓' ? 'vsi' : 'vno') + (i === vs.length - 1 ? ' vult' : '') + (e.i === cur ? ' vnuevo' : '') + '">' + pre + esc(e.v) + '</b>';
    return '<span class="vg">' + (g.que ? '<i>' + esc(g.que) + (g.op === '=' || g.op === '→' ? ' ' + g.op : '') + '</i> ' : g.op === '→' ? '<i>→</i> ' : '') +
      (g.de !== 'entera' && g.de !== 'celda' && g.k < g.vs.length ? '<i>…</i> ' : '') + vs.map(valor).join(' ') + '</span>';
  }).join('');
}
const texto = h => h.replace(/<\/span><span/g, '</span>   <span').replace(/<[^>]*>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');

return {apunta, html, texto, breve, cuantas};
})();
