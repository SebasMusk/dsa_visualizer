/* Estructuras escondidas en una lista: Fenwick, árbol de segmentos y montículo. */
{
const {RC, BASE, CELDA, ARISTA, GRIS, tinta, texto, corta, igual, papel, tienePapel, etiqueta, esSimple, esTupla, unos} = Visor.util;
const fondo = (hl, i, normal) => { const r = papel(hl, i); return r && r !== 'current' ? RC[r] : normal; };
const marco = (hl, i) => tienePapel(hl, i, 'current') ? {stroke: RC.frontier, 'stroke-width': 3} : {};

/** Lo larga que llega a ser y las letras de lo que más ocupa. */
const masLargo = m => { const van = unos(m); return {n: Math.max(...van.map(([v]) => v.length)), letras: Math.max(1, ...van.flatMap(([v]) => v.slice(0, 300).map(x => Math.min(12, texto(x).length))))}; };

// ── Fenwick (BIT): cada casilla guarda la suma del tramo que cubre su barra ───
const bajo = i => i & -i;
function tramo(i, base) { return base ? [i - bajo(i) + 1, i] : [i & (i + 1), i]; }
Visor.dibujo({id: 'fenwick', nombre: 'Fenwick (BIT)', entero: true, indices: true,
  vale: v => Array.isArray(v) && v.length > 1 && v.length <= 129 && v.every(esSimple),
  pide(m) { const {n, letras} = masLargo(m); return 12 + n * Math.max(30, 12 + 8 * letras); },
  niveles: (v, base) => 1 + Math.max(...v.map((_, i) => i < base ? 0 : Math.round(Math.log2(tramo(i, base)[1] - tramo(i, base)[0] + 1)))),
  alto(v, W, inf) { return this.niveles(v, inf.base === 0 ? 0 : 1) * 30 + 42; },
  pinta(L, v, {hl, info}) {
    info.celda = Math.max(info.celda || 64, Math.min(100, 8 * Math.max(...v.map(x => texto(x).length)) + 12));      // con números largos, más anchas
    const base = info.base === 0 ? 0 : 1, n = v.length - base, cw = Math.min(info.celda, (L.W - 12) / n), x0 = (L.W - cw * n) / 2, N = this.niveles(v, base);
    for (let i = base; i < v.length; i++) {
      const [a, b] = tramo(i, base), niv = Math.round(Math.log2(b - a + 1)), x = x0 + (a - base) * cw, w = (b - a + 1) * cw, y = 6 + (N - 1 - niv) * 30 + 10;
      const f = fondo(hl, i, CELDA), e = etiqueta(hl, i);
      L.linea('g' + i, x + w - cw / 2, y + 22, x + w - cw / 2, 6 + N * 30 + 10, '#333350', {'stroke-width': 1});
      L.rect('r' + i, x + 1, y, w - 3, 24, f, marco(hl, i));
      const t = corta(texto(v[i]), Math.max(1, Math.floor((w - 4) / 8)));
      if (cw >= 13) L.texto('v' + i, Math.min(x + w - cw / 2, x + w - 5 - 3.7 * t.length) - .5, y + 16.5, t, tinta(f), {'font-weight': 700, 'font-size': 12, 'text-anchor': 'middle'});
      if (cw >= 15 || i % 5 === 0) L.texto('i' + i, x + w - cw / 2, 6 + N * 30 + 23, e ? e + '=' + i : i, e ? RC.frontier : GRIS, {'font-size': e ? 12 : 11, 'font-weight': e ? 700 : 400});
    }
  }});

// ── Árbol de segmentos en una lista: los hijos de i están en 2i y 2i+1 ────────
let tocadas = new Map(), repartos = new Map();
function uso(ctx) {                           // casillas que en algún momento dejan de valer lo inicial, o que ya nacen con algo: t = [0] * n + a
  const n = ctx.nombre;
  if (tocadas.has(n)) return tocadas.get(n);
  let primero = null, ultimo = null;
  const t = new Set();
  for (const p of ctx.pasos) {
    const v = p.vars[n];
    if (!Array.isArray(v) || !v.length || v === ultimo) continue;
    ultimo = v; primero = primero || v;
    v.forEach((x, i) => { if (i >= primero.length || !igual(x, primero[i])) t.add(i); });
  }
  if (primero && !primero.every(x => igual(x, primero[0]))) primero.forEach((x, i) => { if (ctx.info.base === 0 || i && !igual(x, primero[0])) t.add(i); });      // con la raíz en 1, lo que hay en la 0 es el relleno
  const r = {t, tope: Math.max(1, ...t)};
  tocadas.set(n, r);
  return r;
}
/** Dónde va cada nodo de un árbol enorme, del que solo han viajado los nodos por los que pasa el programa (`casillas`). Los niveles que no están
 *  en `niveles` son de tiras en las que no hay nada nuevo: ocupan una fila estrecha entre todos. {nodos, tiras: [{i, x, w, y}], huecos, alto}, y las x van de 0 a 1. */
function reparto(ctx, base) {
  const {nombre, info} = ctx;
  if (repartos.has(nombre)) return repartos.get(nombre);
  const {t} = uso(ctx), todos = info.casillas.map((k, i) => ({i, k, u: k + 1 - base, d: Math.floor(Math.log2(k + 1 - base)), hijos: []})).filter(q => q.u > 0);
  const niveles = info.niveles || Array.from({length: 1 + Math.max(...todos.map(q => q.d))}, (_, d) => d), fila = new Map(), huecos = [], tiras = [];
  let y = 4;
  niveles.forEach((d, j) => {
    const faltan = j ? d - niveles[j - 1] - 1 : 0;
    if (faltan) { huecos.push({y, faltan}); y += 24; }
    fila.set(d, y); y += 38;
  });
  const nodos = todos.filter(q => fila.has(q.d) && (!t.size || t.has(q.i) || !q.d || fila.has(q.d - 1))), por = new Map(nodos.map(q => [q.u, q]));      // el hermano que nunca se toca, solo si se ve a su padre
  for (const q of nodos) { let u = q.u >> 1; while (u && !por.has(u)) u >>= 1; if (u) por.get(u).hijos.push(q); }
  const pesa = q => q.peso = q.hijos.length ? q.hijos.reduce((s, h) => s + pesa(h), 0) : 1;
  const pone = (q, x, w) => { Object.assign(q, {x, w, y: fila.get(q.d)}); for (const h of q.hijos) { pone(h, x, w * h.peso / q.peso); x += w * h.peso / q.peso; } };
  if (por.has(1)) { pesa(por.get(1)); pone(por.get(1), 0, 1); }
  for (const q of todos) if (!fila.has(q.d)) {           // los que se quedan en un hueco: encima de lo que llevan debajo
    const suyos = nodos.filter(h => h.d > q.d && h.u >> h.d - q.d === q.u), x = Math.min(...suyos.map(h => h.x)), prox = niveles.find(d => d > q.d);
    if (suyos.length) tiras.push({i: q.i, k: q.k, x, w: Math.max(...suyos.map(h => h.x + h.w)) - x, y: fila.get(prox) - 24});
  }
  const r = {nodos: nodos.filter(q => 'x' in q), tiras, huecos, alto: y + 4};
  repartos.set(nombre, r);
  return r;
}
const enNodo = x => !Array.isArray(x) ? texto(x) : x.length && x.every(Array.isArray) ? x.map(y => y.map(texto).join('-')).join(' ') : x.map(texto).join(' ');      // si en cada nodo hay una lista
Visor.dibujo({id: 'segmentos', nombre: 'Árbol de segmentos', entero: true, indices: true, arbol: true,
  alCargar() { tocadas = new Map(); repartos = new Map(); },
  vale: v => Array.isArray(v) && v.length > 2 && v.every(x => esSimple(x) || Array.isArray(x) || !('@' in x)),
  medida(v, ctx) { const base = ctx.info.base === 0 ? 0 : 1, tope = Math.min(255, v.length - 1, Math.max(uso(ctx).tope, Math.min(v.length - 1, 3))); return {base, tope, niv: Math.floor(Math.log2(tope + 1 - base)) + 1}; },
  pide(m) { return m.ctx.info.casillas ? Infinity : 12 + Math.max(36, 8 + 8 * masLargo(m).letras) * (1 << this.medida(m.q.valor, m.ctx).niv - 1); },
  alto(v, W, inf, ctx) { return inf.casillas ? reparto(ctx, inf.base === 0 ? 0 : 1).alto + 4 : this.medida(v, ctx).niv * 38 + 18; },
  pinta(L, v, ctx) {
    const {hl, info} = ctx, W = L.W - 12, {t} = uso(ctx), desigual = v.some(x => Array.isArray(x) && x.length !== v[0].length);
    const nodo = (i, k, x, y, w) => {                    // `i`: dónde está en `v`; `k`: en el programa
      const libre = t.size > 0 && !t.has(i), f = fondo(hl, i, libre ? '#1b2a30' : '#1f7f86'), e = etiqueta(hl, i), ancho = Math.max(1, Math.floor((w - 6) / 8));
      L.rect('r' + i, x + 1, y, w - 2, 34, f, marco(hl, i));
      if (w >= 15) L.texto('v' + i, x + w / 2, y + (w >= 34 ? 26 : 22), corta(desigual ? enNodo(v[i]) : texto(v[i]), ancho), libre && f === '#1b2a30' ? '#7d8f96' : tinta(f), {'font-weight': 700, 'font-size': 13});
      if (w >= 6 + 7 * String(k).length) L.texto('i' + i, x + w / 2, y + 11.5, e && w >= 24 + 7 * (e + k).length ? e + ' = ' + k : k, tinta(f), {'font-size': 11, opacity: e ? 1 : .8, 'font-weight': e ? 700 : 400});
    };
    if (info.casillas) {
      const {nodos, tiras, huecos} = reparto(ctx, info.base === 0 ? 0 : 1);
      for (const {y, faltan} of huecos) {
        const van = tiras.filter(q => q.y === y && papel(hl, q.i)), con = van.filter(q => etiqueta(hl, q.i));      // por dónde pasa, si es por uno de esos
        for (const q of con.length ? con : van) L.rect('t' + q.i, 7 + q.x * W, y, q.w * W - 2, 20, fondo(hl, q.i, '#1b2a30'), marco(hl, q.i));
        for (const q of con) L.texto('e' + q.i, 6 + (q.x + q.w / 2) * W, y + 14, corta(etiqueta(hl, q.i) + ' = ' + q.k, Math.max(1, Math.floor((q.w * W - 6) / 7))), tinta(fondo(hl, q.i, '#1b2a30')), {'font-size': 11, 'font-weight': 700});
        if (!con.length) L.texto('h' + y, L.W / 2, y + 14, '⋯ ' + faltan + ' niveles iguales', van.length ? tinta(fondo(hl, van[0].i, '#1b2a30')) : GRIS, {'font-size': 11});
      }
      for (const q of nodos) nodo(q.i, q.k, 6 + q.x * W, q.y, q.w * W);
      return;
    }
    const {base, tope} = this.medida(v, ctx);
    for (let i = base; i <= tope; i++) {
      const k = i + 1 - base, d = Math.floor(Math.log2(k)), w = W / (1 << d);
      nodo(i, i, 6 + (k - (1 << d)) * w, 4 + d * 38, w);
    }
  }});

// ── Un montículo, o un árbol binario escrito por niveles: el mismo truco, dibujado como árbol ──
Visor.dibujo({id: 'monticulo', nombre: 'Montículo, por niveles', entero: true, indices: true, arbol: true,
  vale: v => Array.isArray(v) && v.length <= 63 && v.every(x => esSimple(x) || esTupla(x) || !Array.isArray(x) && !('@' in x) && Object.values(x).every(esSimple)),
  // La raíz está en 0 (heapq, 2i + 1 y 2i + 2) o en 1 (2i y 2i + 1, con la casilla 0 sin usar).
  base: inf => (inf.senales || []).includes('hijos1') ? 1 : 0,
  pide(m) { const {n, letras} = masLargo(m); return Math.max(140, Math.max(38, 26 + 8 * letras) * (1 << Math.floor(Math.log2(Math.max(1, n))))); },
  alto(v, W, inf) { return Math.max(96, (Math.floor(Math.log2(Math.max(1, v.length - this.base(inf)))) + 1) * 54 + 24); },
  pinta(L, v, {hl, info, paso, pasos}) {
    const base = this.base(info), hasta = (Visor.util.tramoVivo(v, info, paso, pasos) || [0, v.length])[1];      // lo que queda detrás ya ha salido
    if (v.length <= base) return L.aviso('[ vacío ]');
    const nodos = [], aristas = [];
    const sale = (info.senales || []).some(s => ['intercambia', 'heapq', 'ordena_a_mano'].includes(s)), falta = x => x === null || x === '-' || x === 'null' || x === '#';      // en uno que viene hecho, los huecos
    v.forEach((x, j) => {
      const i = j - base;
      if (i < 0 || !sale && falta(x)) return;
      const d = Math.floor(Math.log2(i + 1)), hueco = L.W / (1 << d), t = corta(texto(x), Math.max(2, Math.min(12, Math.floor((hueco - 10) / 8)))), w = Math.max(28, 14 + 8 * t.length);
      const fuera = j >= hasta, f = fondo(hl, j, fuera ? '#24242e' : BASE);
      nodos.push({id: i, x: (i + 1 - (1 << d) + .5) * hueco, y: 32 + d * 54, w: Math.min(w, hueco - 2), h: 26, texto: t, relleno: f, etiqueta: [i || fuera || !sale ? '' : 'sale primero', etiqueta(hl, j)].filter(Boolean).join(' ')});
      if (i && (sale || !falta(v[((i - 1) >> 1) + base]))) aristas.push({id: i, a: (i - 1) >> 1, b: i, color: fuera ? '#2e2e3a' : ARISTA});
    });
    L.red(nodos, aristas);
  }});
}
