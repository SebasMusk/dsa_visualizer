/* Dos dimensiones: rejilla (matrices, laberintos, tablas de DP) y tabla (listas de struct). */
{
const {RC, GRIS, tinta, texto, corta, esc, igual, papel, esSimple, rotulador, sitioRotulo, unos} = Visor.util;
const filaDe = f => typeof f === 'string' ? Array.from(f) : Array.isArray(f) ? f : [f];      // en algún paso puede haber un número suelto, si la vista la ha elegido alguien
const MAXF = 60, MAXC = 80;
/** Las filas que llega a tener: si va creciendo, que las casillas no encojan por el camino. */
const filasDe = (v, inf, {pasos = [], nombre} = {}) => inf.filas = Math.max(v.length, inf.filas || Math.max(0, ...pasos.map(p => { const x = p.vars[nombre]; return Array.isArray(x) ? x.length : 0; })));
/** ¿No hay nada en ninguna de sus filas, en ningún paso? Es lo que se ve al escribir vector<vector<int>> adj(n + 1); y nada más. */
const nada = x => Array.isArray(x) && x.every(f => Array.isArray(f) && !f.length);
const vacias = (v, inf, {pasos = [], nombre} = {}) => inf.vacias ??= nada(v) && pasos.length > 0 && pasos.every(p => p.vars[nombre] == null || nada(p.vars[nombre]));      // un mapa de casillas también se ve así, y no es una lista

Visor.dibujo({id: 'rejilla', nombre: 'Rejilla', entero: true,
  vale: v => Array.isArray(v) && v.length > 0 && v.every(f => (Array.isArray(f) || typeof f === 'string' && f.length > 1)) &&
    v.some(f => f.length > 0),
  alto(v, W, inf, ctx) { if (vacias(v, inf, ctx)) return 52; const m = this.medida(v, W, inf, ctx); return m.arriba + m.f * m.cs + 8; },
  /** {f, c, celda}: filas, columnas y lo ancha que pide ser cada casilla para que se lea lo que lleva dentro. */
  cuantas(v) {
    const f = Math.min(MAXF, v.length), c = Math.min(MAXC, Math.max(1, ...v.map(x => filaDe(x).length)));
    return {f, c, celda: 10 + 8 * Math.min(10, Math.max(1, ...v.slice(0, f).map(x => Math.max(0, ...filaDe(x).slice(0, c).map(y => texto(y).length)))))};
  },
  pide(m) {
    if (!m.celda) for (const [v] of unos(m, 40)) { const {c, celda} = this.cuantas(v); m.c = Math.max(m.c || 0, c); m.celda = Math.max(m.celda || 0, celda); }
    return 44 + m.c * Math.max(24, m.celda);
  },
  medida(v, W, inf, ctx) {
    const {f, c, celda} = this.cuantas(v), H = ctx && ctx.H || 400, grande = Math.min(36, (.34 * H - 44) / filasDe(v, inf, ctx));      // si es pequeña y hay sitio, que se vea grande
    inf.celda = Math.max(inf.celda || 0, celda, ctx && ctx.celda || 0);          // si va junto a otra, las dos iguales
    const cs = Math.max(9, Math.min((W - 44) / c, Math.max(24, grande, Math.min(44, inf.celda)), f > 12 ? 26 : 44));
    return {f, c, cs, cw: Math.max(cs, Math.min((W - 44) / c, inf.celda >= 50 ? inf.celda : 0)), arriba: cs >= 16 ? 36 : 8};      // con números largos, más anchas que altas
  },
  pinta(L, v, ctx) {
    if (vacias(v, ctx.info, ctx)) return L.aviso(v.length > 1 ? `[ ${v.length} listas, todas vacías ]` : v.length ? '[ una lista, vacía ]' : '[ vacía ]');
    const {hl, info, infoDe} = ctx, {f, c, cs, cw, arriba} = this.medida(v, L.W, info, ctx), libre = L.W - c * cw, x0 = Math.max(30, Math.min(libre - 6, Math.max(libre / 2, 62))), rol = {}, [f0, c0] = v.desde || [];
    const fila_ = v.desde ? k => String(k + f0) : rotulador(info, infoDe, v.length, 0), col_ = v.desde ? k => String(k + c0) : rotulador(info, infoDe, c, 1);
    for (const r of ['path', 'updated', 'current', 'frontier', 'visited']) for (const k of hl[r] || []) if (Array.isArray(k) && !rol[k]) rol[k] = r;
    const E = hl.labels || {}, toca = new Set((hl.casilla || []).map(String));
    for (let r = 0; r < f; r++) {
      const fila = filaDe(v[r]);
      if (cs >= 16) L.texto('f' + r, x0 - 8, arriba + r * cs + cs / 2 + 4, (E['f' + r] ? corta(E['f' + r], Math.max(2, Math.floor((x0 - 24) / 7))) + ' ' : '') + fila_(r), E['f' + r] ? RC.frontier : GRIS, {'text-anchor': 'end', 'font-size': 11, 'font-weight': E['f' + r] ? 700 : 400});
      for (let k = 0; k < Math.min(c, fila.length); k++) {
        const val = fila[k], p = rol[[r, k]], muro = val === '#';
        const fondo = p ? RC[p] : muro ? '#5a5a6e' : val === undefined || val === '.' || val === false || val === '¿?' || val === '\0' ? '#1b2436' : val === true ? '#00a857' : '#1e3a5f';
        L.rect('r' + r + '-' + k, x0 + k * cw, arriba + r * cs, cw - 1.5, cs - 1.5, fondo, toca.has(r + ',' + k) ? {rx: 2, stroke: RC.frontier, 'stroke-width': 2.5} : {rx: 2});
        const t = val === undefined ? '' : corta(texto(val), Math.max(2, Math.floor(cw / 7)));      // de un mapa, lo que aún no está
        if (cs >= 15 && !muro) L.texto('v' + r + '-' + k, x0 + k * cw + cw / 2 - .75, arriba + r * cs + cs / 2 + 4, t, tinta(fondo), {'font-size': Math.min(13, cs * .55 + 2, (cw - 4) / (.62 * t.length))});
      }
    }
    if (cs >= 16) for (let k = 0; k < c; k++) {
      const x = x0 + k * cw + cw / 2, e = E['c' + k];
      L.texto('c' + k, x, arriba - 7, col_(k).length * 7 > cw ? k : col_(k), e ? RC.frontier : GRIS, {'font-size': 11, 'font-weight': e ? 700 : 400});
      if (e) L.texto('n' + k, x, arriba - 20, corta(e, sitioRotulo(k, cw, 0, c, q => E['c' + q])), RC.frontier, {'font-size': 12, 'font-weight': 700});
    }
  }});

// Tabla hash (y cualquier lista de listas): cada fila, con lo que tiene dentro.
const HF = 30;
let conAlgo = new Map();
/** Qué filas se ven: todas, salvo que cada una sea una letra; entonces, solo las que llegan a tener algo. */
function cuales(v, ctx) {
  const todas = Object.keys(v);
  if (!ctx || !ctx.info || !ctx.info.letra_fila || !Array.isArray(v)) return todas;
  if (!conAlgo.has(ctx.nombre)) {
    const c = new Set();
    let ultimo = null;
    for (const p of ctx.pasos) { const x = p.vars[ctx.nombre]; if (Array.isArray(x) && x !== ultimo) x.forEach((f, i) => { if (f.length) c.add(String(i)); }); ultimo = x; }
    conAlgo.set(ctx.nombre, c);
  }
  const c = conAlgo.get(ctx.nombre);
  return c.size ? todas.filter(i => c.has(i)) : todas;
}
const claro = x => Array.isArray(x) ? x.map(texto).join(x.length === 2 ? ': ' : ', ') : texto(x);
Visor.dibujo({id: 'cubetas', nombre: 'Filas', entero: true, indices: true,
  alCargar() { conAlgo = new Map(); },
  vale: v => v !== null && typeof v === 'object' && !('@' in v) && Object.keys(v).length > 0 && Object.values(v).every(f => Array.isArray(f) && f.every(x => esSimple(x) || Array.isArray(x) && x.every(esSimple))),
  pide: m => Math.max(180, ...unos(m).map(([v]) => 72 + 70 * !Array.isArray(v) + Math.max(0, ...Object.values(v).map(f => f.reduce((s, x) => s + 30 + 8 * Math.min(14, claro(x).length), 0))))),
  alto(v, W, inf, ctx) { const n = cuales(v, ctx).length; return 10 + HF * Math.min(MAXF, n) + (n > MAXF ? 18 : 0); },
  pinta(L, v, ctx) {
    const {hl, antes, info} = ctx, llama = rotulador(info, null, 0, 0), toca = new Set((hl.casilla || []).map(String));
    const filas = cuales(v, ctx), deMapa = !Array.isArray(v), W0 = deMapa ? Math.max(30, Math.min(100, 14 + 7.5 * Math.max(...filas.map(k => k.length)))) : 30;      // un map de listas: a la izquierda, la clave
    filas.slice(0, MAXF).forEach((k0, i) => {
      const f = v[k0], y = 6 + i * HF, act = (hl.current || []).some(q => String(q) === k0), e = hl.labels && hl.labels[k0], a = antes && antes[k0];
      L.rect('c' + i, 40, y, W0, HF - 6, act ? '#5a3300' : '#26263f', act ? {stroke: RC.frontier, 'stroke-width': 2} : {});
      L.texto('i' + i, 40 + W0 / 2, y + 16, deMapa ? corta(k0, Math.floor((W0 - 10) / 7)) : llama(k0), act ? '#ffd9a8' : GRIS, {'font-size': 12});
      if (e) L.texto('e' + i, 34, y + 16, corta(e, 5), RC.frontier, {'text-anchor': 'end', 'font-weight': 700});
      let x = 40 + W0;
      for (let k = 0; k < f.length; k++) {
        const t = corta(claro(f[k]), 14), w = 16 + 8 * t.length;
        if (x + 14 + w > L.W - (k < f.length - 1 ? 34 : 2)) { L.texto('m' + i, x + 12, y + 16, '… y ' + (f.length - k) + ' más', GRIS, {'text-anchor': 'start', 'font-size': 11}); break; }
        const nuevo = a && (k >= a.length || !igual(a[k], f[k])), fondo = nuevo ? RC.updated : '#00a5a5';
        L.linea('l' + i + '-' + k, x, y + 12, x + 12, y + 12, '#50507c');
        L.rect('r' + i + '-' + k, x + 14, y, w, HF - 6, fondo, toca.has(k0 + ',' + k) ? {stroke: RC.frontier, 'stroke-width': 3} : {});
        L.texto('v' + i + '-' + k, x + 14 + w / 2, y + 16, t, tinta(fondo), {'font-size': 12.5, 'font-weight': 700});
        x += 14 + w;
      }
    });
    if (filas.length > MAXF) L.texto('mas', L.W / 2, 10 + HF * MAXF + 10, 'y ' + (filas.length - MAXF) + ' filas más', GRIS, {'font-size': 12});
  }});

// vector<struct>: una fila por elemento y una columna por campo.
Visor.dibujo({id: 'tabla', nombre: 'Tabla', html: true, indices: true,
  vale: v => v && typeof v === 'object' && !('@' in v) && Object.values(v).length > 0 && Object.values(v).every(x => x && typeof x === 'object' && !Array.isArray(x) && !('@' in x)),
  pinta(div, v, {hl, antes}) {
    const celda = x => x && typeof x === 'object' && !Array.isArray(x) && !('@' in x) ? Object.entries(x).map(([k, y]) => k + '→' + texto(y)).join(' ') : texto(x);      // un map o un struct dentro
    const claves = Object.keys(v), rotulo = i => Array.isArray(v) ? i : esc(claves[i]);        // un dict de dicts también es una tabla
    v = Object.values(v); antes = antes && Object.values(antes);
    const campos = [...new Set(v.flatMap(x => Object.keys(x)))], punt = {};
    for (const [k, n] of Object.entries(hl.labels || {})) punt[k] = [n];
    const filas = v.slice(0, 60).map((x, i) => {
      const a = antes && antes[i], act = punt[i];
      return '<tr class="' + (act ? 'tact' : papel(hl, i) === 'updated' ? 'tcam' : '') + '"><th>' + (act ? '<b>' + esc(act.join()) + '</b> ' : '') + rotulo(i) + '</th>' +
        campos.map(c => '<td class="' + (a && !igual(a[c], x[c]) ? 'tcam' : '') + '">' + esc(corta(celda(x[c]), 24)) + '</td>').join('') + '</tr>';
    });
    div.innerHTML = '<table class="vtabla"><thead><tr><th></th>' + campos.map(c => '<th>' + esc(c) + '</th>').join('') + '</tr></thead><tbody>' + filas.join('') + '</tbody></table>' +
      (v.length > 60 ? '<p class="vmas">y ' + (v.length - 60) + ' más</p>' : '');
    const act = div.querySelector('.tact');
    if (act) div.scrollTop = Math.max(0, act.offsetTop - 60);
  }});
}
