/* El plano y la recta: puntos (geometría), intervalos y rectas (la envolvente, Li Chao). */
{
const {RC, GRIS, papel, tienePapel, etiqueta, corta, igual, evalua, activos, texto} = Visor.util;
const esNum = x => typeof x === 'number' && Number.isFinite(x);
/** El punto que hay en un valor: un par, una terna que empieza por dos números o un struct {x, y}. */
function punto(p) {
  if (Array.isArray(p)) return p.length >= 2 && p.length <= 3 && p.every(esNum) ? [p[0], p[1]] : null;
  if (!p || typeof p !== 'object') return null;
  const ks = Object.keys(p), kx = ks.find(k => /^(x|X|first|re)$/.test(k)) || ks.length === 2 && ks[0], ky = ks.find(k => /^(y|Y|second|im)$/.test(k)) || ks.length === 2 && ks[1];
  return kx && ky && esNum(p[kx]) && esNum(p[ky]) ? [p[kx], p[ky]] : null;
}
const puntos = v => v.map(punto);
/** El punto al que se refiere una expresión del código. El de un struct suelto llega campo a campo: a.x y a.y. */
function elPunto(e, p) {
  const v = evalua(e, p), suyos = v === undefined ? Object.entries(p.vars).filter(([n]) => n.startsWith(e + '.') && !n.slice(e.length + 1).includes('.')) : [];
  return punto(suyos.length ? Object.fromEntries(suyos.map(([n, x]) => [n.slice(e.length + 1), x])) : v);
}
/** Los productos vectoriales del programa, en el orden en que se hacen: {i, hasta: en qué pasos se ven, van: cómo se llaman los dos extremos de cada
 * vector, ps: dónde están, quien: el paso de quien lo pide, linea: en qué línea lo pide, suyos: los nombres que son vectores, y no puntos}. */
let hechos = null;
function losGiros(pasos, giros) {
  if (hechos) return hechos;
  hechos = [];
  if (!giros) return hechos;
  const sale = p => !!p.llamada && p.llamada.tipo === 'sale';
  const entrada = p => { let j = sale(p) ? p.i - 1 : p.abre; while (sale(p) && j >= 0 && !(pasos[j].abre === j && pasos[j].nivel === p.nivel)) j--; return j; };      // cuándo entró la llamada que está corriendo
  const de = (van, q) => { const ps = van.map(v => v.map(e => elPunto(e, q))); return ps.flat().every(Boolean) ? {van, ps} : null; };
  const resta = ([a, b]) => String([b[0] - a[0], b[1] - a[1]]);
  for (const p of pasos) {
    const j = entrada(p), f = pasos[p.quien] || null, ultimo = hechos[hechos.length - 1];
    let g = null, quien = p, linea = 0, suyos = [];
    const luego = p.abre === p.i ? pasos[p.i + 1] : null;                  // al entrar en la función que la hace, la cuenta está en la línea que viene
    for (const l of new Set([p.aqui, p.linea, ...luego && luego.nivel === p.nivel ? [luego.linea] : []])) if (!g && giros[l]) { const hay = giros[l].map(v => de(v, p)).filter(Boolean); g = (p.fin || l === p.aqui && l !== p.linea ? hay[hay.length - 1] : hay[0]) || null; linea = l; }
    if (f && giros[f.linea]) {                 // cruz(p[i] - p[0], q - p[0]): dentro de cruz, los puntos los sabe quien la llama. Si en la línea hay varias, la que le ha dado esto
      const hay = giros[f.linea].map(v => de(v, f)).filter(Boolean), args = [...new Set((pasos[j].llamada.args || []).map(a => a.replace(/\.\w+$/, '')))], dados = new Set(args.map(a => String(elPunto(a, pasos[j]) || '')));
      const x = hay.find(h => h.ps.every(v => dados.has(resta(v)) || dados.has(String(v[1])))) || ultimo && ultimo.quien === f && ultimo || hay[0];      // en signo(cruz(…)), mientras corre signo, lo de antes
      if (x) { g = x; quien = f; linea = f.linea; suyos = args; }
    } else if (g && f) { quien = f; linea = f.linea; }      // lado(a, b, c) solo hace la cuenta: la pide la línea que la llama
    if (!g) continue;
    if (ultimo && ultimo.hasta === p.i - 1 && String(ultimo.ps) === String(g.ps)) { ultimo.hasta = p.i; ultimo.suyos = suyos.length ? suyos : ultimo.suyos; }
    else hechos.push({i: p.i, hasta: p.i, van: g.van, ps: g.ps, quien, linea, suyos});
  }
  return hechos;
}
/** El de este paso, si se está haciendo o se acaba de hacer. */
const giro = ctx => losGiros(ctx.pasos, ctx.giros).find(g => ctx.paso.i >= g.i && ctx.paso.i <= g.hasta) || null;
/** El último y los que se han pedido con él: lado(a, b, c) y lado(a, b, d) en la misma cuenta, o unas líneas más arriba. En otra vuelta del bucle, ya no. */
function juntos(ctx) {
  const van = losGiros(ctx.pasos, ctx.giros).filter(g => g.i <= ctx.paso.i), res = van.slice(-1);
  for (let k = van.length - 2; k >= 0; k--) {
    const a = van[k], b = van[k + 1];
    if (a.quien.abre !== b.quien.abre || a.quien.i !== b.quien.i && (a.linea > b.linea || a.linea === b.linea && String(a.van) === String(b.van))) break;
    res.push(a);
  }
  return res;
}
/** «c queda a la izquierda de a→b», o «de a→b a b→c se gira a la izquierda». */
function hacia({van: [[a, b], [c, d]], ps: [[p, q], [r, s]]}) {
  const z = Math.sign((q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])), lado = z > 0 ? 'a la izquierda' : 'a la derecha';
  return !z ? (a === c ? [a, b, d] : [...new Set([a, b, c, d])]).join(', ') + ': en línea' : a === c ? d + ' queda ' + lado + ' de ' + a + '→' + b : 'de ' + a + '→' + b + ' a ' + c + '→' + d + ' se gira ' + lado;
}
let marcos = null;                           // lo que ocupan todos los puntos del programa: la misma escala en todos los paneles
function marco(ctx) {
  if (!marcos) {
    marcos = {x0: Infinity, x1: -Infinity, y0: Infinity, y1: -Infinity};
    for (const p of ctx.pasos) for (const [n, v] of Object.entries(p.vars)) if (n === ctx.nombre || ctx.infoDe(n).vista === 'puntos') for (const q of Array.isArray(v) ? puntos(v) : []) if (q) {
      marcos.x0 = Math.min(marcos.x0, q[0]); marcos.x1 = Math.max(marcos.x1, q[0]); marcos.y0 = Math.min(marcos.y0, q[1]); marcos.y1 = Math.max(marcos.y1, q[1]);
    }
    if (ctx.nombre === '__plano') for (const q of losGiros(ctx.pasos, ctx.giros).flatMap(g => g.ps.flat())) {
      marcos.x0 = Math.min(marcos.x0, q[0]); marcos.x1 = Math.max(marcos.x1, q[0]); marcos.y0 = Math.min(marcos.y0, q[1]); marcos.y1 = Math.max(marcos.y1, q[1]);
    }
  }
  return marcos;
}
function paso(largo, n) {                    // 1, 2, 5, 10, 20…: un salto redondo entre rayas
  const x = largo / n || 1, e = Math.pow(10, Math.floor(Math.log10(x)));
  return e * (x / e <= 1 ? 1 : x / e <= 2 ? 2 : x / e <= 5 ? 5 : 10);
}
const ALTO = 300;
Visor.dibujo({id: 'puntos', nombre: 'Puntos en el plano', entero: true, indices: true,
  alCargar() { marcos = null; hechos = null; },
  vale: v => Array.isArray(v) && v.length > 0 && v.every(p => punto(p)),
  /** Si el programa no tiene los puntos en una lista, sino sueltos: los de los últimos productos vectoriales. */
  sueltos(paso, pasos, giros) { const ps = juntos({paso, pasos, giros}).flatMap(g => g.ps.flat()); return ps.length ? [...new Map(ps.map(q => [String(q), q])).values()] : null; },
  pide({ctx}, W) { const M = marco(ctx), lx = M.x1 - M.x0 || 1, ly = M.y1 - M.y0 || 1; return Math.max(300, 78 + .75 * lx * Math.min((W - 78) / lx, (ALTO - 76) / ly)); },
  alto: () => ALTO,
  pinta(L, v, ctx) {
    const {hl, info, vars} = ctx, M = marco(ctx), ps = puntos(v), W = L.W, izq = 38, der = 16, arr = ctx.giros ? 28 : 14, aba = 24;
    const lx = M.x1 - M.x0 || 1, ly = M.y1 - M.y0 || 1, k = Math.min((W - izq - der - 24) / lx, (ALTO - arr - aba - 24) / ly);
    const cx = izq + 12 + ((W - izq - der - 24) - lx * k) / 2, X = x => cx + (x - M.x0) * k, Y = y => ALTO - aba - 12 - ((ALTO - arr - aba - 24) - ly * k) / 2 - (y - M.y0) * k;
    const sx = Math.max(paso(lx, 8), 1), sy = Math.max(paso(ly, 5), 1);
    for (let x = Math.ceil(M.x0 / sx) * sx; x <= M.x1 + 1e-9; x += sx) { L.linea('gx' + x, X(x), arr, X(x), ALTO - aba, x ? '#26262c' : '#44444e', {'stroke-width': 1}); L.texto('tx' + x, X(x), ALTO - 8, x, GRIS, {'font-size': 11}); }
    for (let y = Math.ceil(M.y0 / sy) * sy; y <= M.y1 + 1e-9; y += sy) { L.linea('gy' + y, izq, Y(y), W - der, Y(y), y ? '#26262c' : '#44444e', {'stroke-width': 1}); L.texto('ty' + y, izq - 6, Y(y) + 4, y, GRIS, {'font-size': 11, 'text-anchor': 'end'}); }
    // Debajo, los demás puntos del programa: la envolvente se entiende viendo lo que envuelve.
    for (const [n, x] of Object.entries(vars)) if (n !== ctx.nombre && Array.isArray(x) && ctx.infoDe(n).vista === 'puntos') puntos(x).forEach((q, i) => { if (q) L.pon('circle', 'o' + n + i, {cx: X(q[0]), cy: Y(q[1]), r: 4, fill: '#3a3a55', class: 'suave'}); });
    const s = new Set(info.senales || []), une = s.has('seguidos') || s.has('crece') && s.has('mengua'), cierra = s.has('da_la_vuelta');
    if (une) ps.forEach((q, i) => { const r = i + 1 < ps.length ? ps[i + 1] : cierra && ps.length > 2 ? ps[0] : null; if (r) L.linea('u' + i, X(q[0]), Y(q[1]), X(r[0]), Y(r[1]), papel(hl, i) === 'updated' || papel(hl, i + 1) === 'updated' ? RC.updated : '#00a5a5', {'stroke-width': 2.2}); });
    // De qué rectas se pregunta el lado, mientras sus dos extremos sigan ahí: en «¿se cortan ab y cd?», los dos segmentos.
    const g = giro(ctx), hay = new Set(ps.map(String)), envuelve = Object.keys(vars).some(n => ['crece', 'mengua'].every(h => (ctx.infoDe(n).senales || []).includes(h)) && ctx.infoDe(n).vista === 'puntos'), rectas = new Map(juntos(ctx).map(x => x.ps[0]).filter(x => !g || String(x) !== String(g.ps[0])).filter(([a, b]) => hay.has(String(a)) && hay.has(String(b))).map(x => [String(x), x]));
    if (rectas.size < 4 && !envuelve) for (const [k, [a, b]] of rectas) L.linea('b' + k, X(a[0]), Y(a[1]), X(b[0]), Y(b[1]), '#00a5a5', {'stroke-width': 2.2});
    if (g) {
      const flecha = (id, a, b, color, mas) => {      // sin tapar los puntos de los extremos
        const x0 = X(a[0]), y0 = Y(a[1]), x1 = X(b[0]), y1 = Y(b[1]), l = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / l, uy = (y1 - y0) / l, px = x1 - 9 * ux, py = y1 - 9 * uy;
        if (l < 20) return;
        L.linea(id, x0 + 8 * ux, y0 + 8 * uy, px - 8 * ux, py - 8 * uy, color, {'stroke-width': 3, ...mas});
        L.pon('path', id + 'p', {d: 'M' + px + ' ' + py + 'L' + (px - 11 * ux + 5 * uy) + ' ' + (py - 11 * uy - 5 * ux) + 'L' + (px - 11 * ux - 5 * uy) + ' ' + (py - 11 * uy + 5 * ux) + 'Z', fill: color});
      };
      flecha('g0', ...g.ps[0], RC.frontier); flecha('g1', ...g.ps[1], RC.updated, {'stroke-dasharray': '6 5'});
      L.texto('giro', W - der, 11, corta(hacia(g), Math.floor((W - 60) / 6.7)), RC.updated, {'text-anchor': 'end', 'font-size': 12, class: 'halo'});
    }
    // Los nombres sueltos que valen un punto (p, o.x y o.y…) se escriben junto a él.
    const sueltos = {}, vectores = g && ctx.paso.nivel > g.quien.nivel ? g.suyos : [];
    for (const [n, x] of Object.entries(vars)) if (!vectores.includes(n.replace(/\.x$/, ''))) {
      const q = Array.isArray(x) && x.length === 2 ? punto(x) : n.endsWith('.x') && esNum(x) && esNum(vars[n.slice(0, -1) + 'y']) ? [x, vars[n.slice(0, -1) + 'y']] : null;
      if (q) (sueltos[q] = sueltos[q] || []).push(n.replace(/\.x$/, ''));
    }
    if (g) g.van.flat().forEach((n, i) => { const q = g.ps.flat()[i], ya = sueltos[q] = sueltos[q] || []; if ((n[0] === '(' || vectores.length && /^\w+$/.test(n)) && !ya.includes(n)) ya.push(n); });      // (x1,y1), o los de quien llama a la función
    // Y los que no están en la lista, si caen dentro del dibujo: el punto por el que se pregunta, el origen…
    const enLista = new Set(ps.map(String));
    for (const [q, nombres] of Object.entries(sueltos)) {
      const [x, y] = q.split(',').map(Number);
      if (enLista.has(q) || !(info.senales || []).includes('geometria') || x < M.x0 - .5 || x > M.x1 + .5 || y < M.y0 - .5 || y > M.y1 + .5) continue;
      L.pon('circle', 's' + q, {cx: X(x), cy: Y(y), r: 6, fill: '#141414', stroke: RC.current, 'stroke-width': 2.5, class: 'suave'});
      L.texto('es' + q, X(x), Y(y) - 11, corta(nombres.join(','), 12), RC.frontier, {'font-weight': 700, class: 'halo'});
    }
    ps.forEach((q, i) => {
      const r = papel(hl, i), act = tienePapel(hl, i, 'current'), nombres = [...new Set([...(etiqueta(hl, i) || '').split(',').filter(Boolean), ...sueltos[q] || []])], vivo = act || (sueltos[q] || []).length > 0;
      L.pon('circle', 'p' + i, {cx: X(q[0]), cy: Y(q[1]), r: vivo ? 7 : 5, fill: vivo ? RC.current : r ? RC[r] : '#00d4d4', stroke: vivo ? '#fff' : 'none', 'stroke-width': 1.5, class: 'suave'});
      const arriba = Y(q[1]) > 30;
      if (nombres.length) L.texto('e' + i, X(q[0]), Y(q[1]) + (arriba ? -11 : 21), corta(nombres.join(','), 12), RC.frontier, {'font-weight': 700, class: 'halo'});
      else if (ps.length <= 40 && ctx.nombre !== '__plano') L.texto('i' + i, X(q[0]) + 8, Y(q[1]) - 6, i, GRIS, {'font-size': 11, 'text-anchor': 'start', class: 'halo'});
    });
  }});

// ── Intervalos [a, b): uno por fila, todos en la misma recta ──────────────────
const FI = 22, MAXI = 40;
const llega = (x, camino) => camino.reduce((v, k) => v === null || v === undefined ? v : v[k], x);
const tramo = (x, inf) => { const q = inf.tramo ? inf.tramo.campos.map(c => llega(x, c)) : (Array.isArray(x) ? x : Object.values(x || {})).slice(0, 2); return q.length === 2 && q.every(esNum) ? q : null; };
Visor.dibujo({id: 'intervalos', nombre: 'Intervalos', entero: true, indices: true,
  vale: (v, inf) => Array.isArray(v) && v.length > 0 && v.every(x => { const q = x && typeof x === 'object' && tramo(x, inf); return q && q[0] <= q[1]; }),
  alto: v => 30 + FI * Math.min(MAXI, v.length),
  pinta(L, v, {hl, info, marca: p}) {
    const de = info.tramo && info.tramo.nombres ? info.tramo : null, aqui = de && activos(info.recorre, p).includes(de.nombres[0]) ? de.nombres.map(n => evalua(n, p)) : null;
    const t = v.map(x => tramo(x, info));
    info.min = Math.min(info.min ?? Infinity, ...t.map(q => q[0])); info.max = Math.max(info.max ?? -Infinity, ...t.map(q => q[1]));
    const rotulos = [...Object.keys(info.indices || {}), ...(info.vueltas || []).map(x => x.nombres.join(','))].map(n => n.length), letras = Math.min(14, Math.max(2, ...rotulos)), num = 7 * String(Math.min(MAXI, v.length) - 1).length;
    const izq = 22 + num + 7 * letras, der = 18, X = x => izq + (x - info.min) / (info.max - info.min || 1) * (L.W - izq - der), s = Math.max(1, paso(info.max - info.min, 10)), H = 8 + FI * Math.min(MAXI, v.length);
    const lim = de && evalua(de.raya, p), raya = de && esNum(lim) && lim >= info.min && lim <= info.max ? lim : null;      // con quién se comparan: dónde acaba el último elegido
    for (let x = Math.ceil(info.min / s) * s; x <= info.max + 1e-9; x += s) { L.linea('g' + x, X(x), 4, X(x), H, '#2b2b33', {'stroke-width': 1}); if (raya === null || Math.abs(X(x) - X(raya)) > 38) L.texto('t' + x, X(x), H + 15, x, GRIS, {'font-size': 11}); }
    t.slice(0, MAXI).forEach(([a, b], i) => {
      const y = 6 + i * FI, r = papel(hl, i), act = tienePapel(hl, i, 'current') || !!aqui && igual(aqui, [a, b]), f = r && r !== 'current' ? RC[r] : '#00a5a5', e = etiqueta(hl, i);
      L.rect('r' + i, X(a), y, Math.max(4, X(b) - X(a)), FI - 6, f, act ? {stroke: RC.frontier, 'stroke-width': 3} : {});
      L.texto('i' + i, izq - 8, y + 13, (e ? corta(e, letras) + ' ' : '') + i, e || act ? RC.frontier : GRIS, {'text-anchor': 'end', 'font-size': 11, 'font-weight': e || act ? 700 : 400});
    });
    if (raya !== null) { L.linea('raya', X(raya), 2, X(raya), H, RC.current, {'stroke-width': 2, 'stroke-dasharray': '5 4'}); const t = (de.raya.length > 12 ? 'hasta ' : de.raya + ' = ') + raya; L.texto('traya', Math.min(X(raya), L.W - 4 - 3.7 * t.length), H + 15, t, RC.current, {'font-size': 12, 'font-weight': 700, class: 'halo'}); }
  }});

// ── Rectas y = k·x + b: la envolvente (CHT) y lo que hay en un árbol de Li Chao ──
const ALTOR = 250, COLOR = ['#00d4d4', '#8a63d2', '#d0824a', '#4a86d8', '#c0a040', '#b25c86', '#5fa84f', '#7d8f96'];
let cuadros = new Map();
/** [k, b] de lo que hay en una casilla, o null. Una recta con b enorme es que ahí aún no hay ninguna. */
function recta(q, inf) {
  if (!q || typeof q !== 'object' || !inf.rectas) return null;
  const r = inf.rectas.campos.map(c => Array.isArray(q) || !Number.isInteger(c) ? q[c] : Object.values(q)[c]).map(x => typeof x === 'string' && /^-?\d+$/.test(x) ? Number(x) : x);
  return r.every(esNum) ? r : null;
}
const nula = ([k, b]) => Math.abs(b) >= 1e14 || Math.abs(k) >= 1e14;
/** Lo que hay que enseñar para que quepan todas en todos los pasos: de la menor a la mayor x por la que se pregunta. */
function cuadro(ctx) {
  if (cuadros.has(ctx.nombre)) return cuadros.get(ctx.nombre);
  const xs = ctx.pasos.map(p => evalua(ctx.info.rectas.x, p)).filter(x => esNum(x) && Math.abs(x) < 1e14);
  let x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Infinity, y1 = -Infinity, ultimo = null;
  if (!xs.length) { x0 = 0; x1 = 10; }
  if (x0 === x1) { x0--; x1++; }
  for (const p of ctx.pasos) {
    const v = p.vars[ctx.nombre];
    if (!Array.isArray(v) || v === ultimo) continue;
    ultimo = v;
    for (const q of v) { const r = recta(q, ctx.info); if (r && !nula(r)) for (const x of [x0, x1]) { y0 = Math.min(y0, r[0] * x + r[1]); y1 = Math.max(y1, r[0] * x + r[1]); } }
  }
  if (!(y0 < y1)) { y0 = Number.isFinite(y0) ? y0 - 1 : 0; y1 = y0 + 2; }
  const c = {x0, x1, y0, y1};
  cuadros.set(ctx.nombre, c);
  return c;
}
Visor.dibujo({id: 'rectas', nombre: 'Rectas', entero: true, indices: true,
  alCargar() { cuadros = new Map(); },
  vale: (v, inf) => !!(inf && inf.rectas) && Array.isArray(v) && v.length > 0 && v.length <= 200 && v.every(q => recta(q, inf)),
  alto: () => ALTOR,
  pinta(L, v, ctx) {
    const {hl, info, vars, paso: p} = ctx, {x0, x1, y0, y1} = cuadro(ctx), izq = 46, der = 74, arr = 20, aba = 24, X = x => izq + (x - x0) / (x1 - x0) * (L.W - izq - der), Y = y => ALTOR - aba - (y - y0) / (y1 - y0) * (ALTOR - arr - aba);
    const sx = Math.max(paso(x1 - x0, 8), 1), sy = paso(y1 - y0, 4), x = evalua(info.rectas.x, p), aqui = esNum(x) && x >= x0 && x <= x1;
    for (let g = Math.ceil(x0 / sx) * sx; g <= x1 + 1e-9; g += sx) { L.linea('gx' + g, X(g), arr, X(g), ALTOR - aba, '#26262c', {'stroke-width': 1}); if (!aqui || Math.abs(X(g) - X(x)) > 30) L.texto('tx' + g, X(g), ALTOR - 8, g, GRIS, {'font-size': 11}); }
    for (let g = Math.ceil(y0 / sy) * sy; g <= y1 + 1e-9; g += sy) { L.linea('gy' + g, izq, Y(g), L.W - der, Y(g), Math.abs(g) < 1e-9 ? '#44444e' : '#26262c', {'stroke-width': 1}); L.texto('ty' + g, izq - 6, Y(g) + 4, corta(texto(g), 6), GRIS, {'font-size': 11, 'text-anchor': 'end'}); }
    const rs = v.map(q => recta(q, info)), hay = rs.map((r, i) => [r, i]).filter(q => !nula(q[0]));
    // La que se está evaluando: el objeto en cuyo método se está, o la casilla que señala el código.
    const [ck, cb] = info.rectas.campos, evaluada = r => vars['this.' + ck] === r[0] && vars['this.' + cb] === r[1] || vars['self.' + ck] === r[0] && vars['self.' + cb] === r[1];
    const nombres = hay.map(([r, i]) => ({i, r, y: Y(r[0] * x1 + r[1]), e: etiqueta(hl, i), act: evaluada(r) || tienePapel(hl, i, 'current'), nueva: papel(hl, i) === 'updated'})).sort((a, b) => a.y - b.y);
    for (const n of nombres) L.linea('r' + n.i, X(x0), Y(n.r[0] * x0 + n.r[1]), X(x1), n.y, n.act ? RC.current : n.nueva ? RC.updated : COLOR[n.i % COLOR.length], {'stroke-width': n.act || n.nueva ? 3 : 2, class: 'suave'});
    let libre = arr - 6;                                 // los números, a la derecha, sin pisarse
    nombres.forEach((n, k) => {
      const y = Math.max(libre, Math.min(n.y + 4, ALTOR - aba + 4 - 13 * (nombres.length - 1 - k))); libre = y + 13;
      if (nombres.length <= 16) L.texto('n' + n.i, L.W - der + 6, y, corta((n.e ? n.e + ' ' : '') + n.i, 9), n.e || n.act ? RC.frontier : COLOR[n.i % COLOR.length], {'font-size': 12, 'font-weight': 700, 'text-anchor': 'start'});
    });
    if (aqui) {
      L.linea('x', X(x), arr - 6, X(x), ALTOR - aba, RC.frontier, {'stroke-width': 1.5, 'stroke-dasharray': '5 4'});
      L.texto('tx', X(x), ALTOR - 8, corta(info.rectas.x, 8) + ' = ' + x, RC.frontier, {'font-size': 12, 'font-weight': 700, class: 'halo'});
      let encima = -Infinity;                            // lo que valen ahí, de arriba abajo y sin pisarse
      for (const n of nombres.map(n => ({...n, aqui: n.r[0] * x + n.r[1]})).sort((a, b) => b.aqui - a.aqui)) {
        const y = n.aqui, pone = Math.max(Y(y) + (Y(y) < 40 ? 16 : -8), encima + 15);
        if (n.act) encima = pone;
        L.pon('circle', 'c' + n.i, {cx: X(x), cy: Y(y), r: n.act ? 6 : 4, fill: n.act ? RC.current : COLOR[n.i % COLOR.length], stroke: n.act ? '#fff' : 'none', 'stroke-width': 1.5, class: 'suave'});
        if (n.act) L.texto('v' + n.i, X(x) + (X(x) > L.W - 130 ? -10 : 10), pone, texto(y), '#fff', {'font-size': 13, 'font-weight': 700, 'text-anchor': X(x) > L.W - 130 ? 'end' : 'start', class: 'halo'});
      }
    }
  }});
}
