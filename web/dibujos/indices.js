/* Estructuras escondidas en una lista: Fenwick, árbol de segmentos y montículo. */
{
const {RC, BASE, CELDA, ARISTA, GRIS, tinta, texto, corta, igual, papel, tienePapel, etiqueta, esSimple} = Visor.util;
const fondo = (hl, i, normal) => { const r = papel(hl, i); return r && r !== 'current' ? RC[r] : normal; };
const marco = (hl, i) => tienePapel(hl, i, 'current') ? {stroke: RC.frontier, 'stroke-width': 3} : {};

// ── Fenwick (BIT): cada casilla guarda la suma del tramo que cubre su barra ───
const bajo = i => i & -i;
function tramo(i, base) { return base ? [i - bajo(i) + 1, i] : [i & (i + 1), i]; }
Visor.dibujo({id: 'fenwick', nombre: 'Fenwick (BIT)', entero: true, indices: true,
  vale: v => Array.isArray(v) && v.length > 1 && v.length <= 129 && v.every(esSimple),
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
let tocadas = new Map();
function uso(ctx) {                           // casillas que en algún momento dejan de valer lo inicial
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
  const r = {t, tope: Math.max(1, ...t)};
  tocadas.set(n, r);
  return r;
}
const enNodo = x => !Array.isArray(x) ? texto(x) : x.length && x.every(Array.isArray) ? x.map(y => y.map(texto).join('-')).join(' ') : x.map(texto).join(' ');      // si en cada nodo hay una lista
Visor.dibujo({id: 'segmentos', nombre: 'Árbol de segmentos', entero: true, indices: true,
  alCargar() { tocadas = new Map(); },
  vale: v => Array.isArray(v) && v.length > 2 && v.every(x => esSimple(x) || Array.isArray(x) || !('@' in x)),
  medida(v, ctx) { const base = ctx.info.base === 0 ? 0 : 1, tope = Math.min(255, v.length - 1, Math.max(uso(ctx).tope, Math.min(v.length - 1, 3))); return {base, tope, niv: Math.floor(Math.log2(tope + 1 - base)) + 1}; },
  alto(v, W, inf, ctx) { return this.medida(v, ctx).niv * 38 + 18; },
  pinta(L, v, ctx) {
    const {hl} = ctx, {base, tope} = this.medida(v, ctx), W = L.W - 12, {t} = uso(ctx), desigual = v.some(x => Array.isArray(x) && x.length !== v[0].length);
    for (let i = base; i <= tope; i++) {
      const k = i + 1 - base, d = Math.floor(Math.log2(k)), s = k - (1 << d), w = W / (1 << d), x = 6 + s * w, y = 4 + d * 38, libre = t.size > 0 && !t.has(i), f = fondo(hl, i, libre ? '#1b2a30' : '#1f7f86'), e = etiqueta(hl, i);
      L.rect('r' + i, x + 1, y, w - 2, 34, f, marco(hl, i));
      const ancho = Math.max(1, Math.floor((w - 6) / 8));
      if (w >= 15) L.texto('v' + i, x + w / 2, y + (w >= 34 ? 26 : 22), corta(desigual ? enNodo(v[i]) : texto(v[i]), ancho), libre && f === '#1b2a30' ? '#7d8f96' : tinta(f), {'font-weight': 700, 'font-size': 13});
      if (w >= 34) L.texto('i' + i, x + w / 2, y + 11.5, e && w >= 60 ? e + ' = ' + i : i, tinta(f), {'font-size': 11, opacity: e ? 1 : .8, 'font-weight': e ? 700 : 400});
    }
  }});

// ── Un montículo, o un árbol binario escrito por niveles: el mismo truco, dibujado como árbol ──
Visor.dibujo({id: 'monticulo', nombre: 'Montículo, por niveles', entero: true, indices: true,
  vale: v => Array.isArray(v) && v.length <= 63 && v.every(x => esSimple(x) || Array.isArray(x) && x.every(esSimple)),
  // La raíz está en 0 (heapq, 2i + 1 y 2i + 2) o en 1 (2i y 2i + 1, con la casilla 0 sin usar).
  base: inf => (inf.senales || []).includes('hijos1') ? 1 : 0,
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
