/* colocar.js — dónde va cada nodo en un dibujo. Solo geometría: ni SVG ni colores.
 *
 * Cada función devuelve un bloque {pos: Map(id → {x, y}), w, h} en unidades (columna, nivel).
 * encajar() reparte los bloques en filas y los pasa a píxeles.
 */
const Colocar = (() => {
'use strict';

/** Árbol con cualquier número de hijos: cada hoja ocupa una columna y el padre se centra. */
function arbol(raiz, hijos) {
  const pos = new Map(), visto = new Set();
  let col = 0, prof = 0;
  (function baja(n, y) {
    visto.add(n); prof = Math.max(prof, y);
    const hs = hijos(n).filter(h => !visto.has(h) && (visto.add(h), true));
    if (!hs.length) { pos.set(n, {x: col++, y}); return; }
    for (const h of hs) baja(h, y + 1);
    pos.set(n, {x: (pos.get(hs[0]).x + pos.get(hs[hs.length - 1]).x) / 2, y});
  })(raiz, 0);
  return {pos, w: Math.max(0, col - 1), h: prof};
}

/** Árbol binario en inorden: el hijo izquierdo siempre queda a la izquierda, aunque esté solo. */
function binario(raiz, izq, der) {
  const pos = new Map(), visto = new Set();
  let col = 0, prof = 0;
  (function baja(n, y) {
    if (n === null || n === undefined || visto.has(n)) return;
    visto.add(n); prof = Math.max(prof, y);
    baja(izq(n), y + 1);
    pos.set(n, {x: col++, y});
    baja(der(n), y + 1);
  })(raiz, 0);
  return {pos, w: Math.max(0, col - 1), h: prof};
}

/** Grafo dirigido sin ciclos: una columna por nivel (camino más largo desde un origen). null si hay ciclo. */
function capas(ids, sal) {
  const grado = new Map(ids.map(i => [i, 0])), nivel = new Map(ids.map(i => [i, 0]));
  for (const u of ids) for (const v of sal(u)) grado.set(v, grado.get(v) + 1);
  const cola = ids.filter(i => !grado.get(i)), antes = new Map(ids.map(i => [i, []]));
  let k = 0;
  for (; k < cola.length; k++) for (const v of sal(cola[k])) {
    antes.get(v).push(cola[k]);
    nivel.set(v, Math.max(nivel.get(v), nivel.get(cola[k]) + 1));
    grado.set(v, grado.get(v) - 1);
    if (!grado.get(v)) cola.push(v);
  }
  if (k < ids.length) return null;
  const pos = new Map(), columnas = [];
  for (const u of cola) (columnas[nivel.get(u)] = columnas[nivel.get(u)] || []).push(u);
  const alto = Math.max(...columnas.map(c => c.length)), zig = alto > 1 ? .18 : .7;       // en zigzag, ninguna arista pasa por debajo de otra
  columnas.forEach((c, x) => {
    const media = u => { const a = antes.get(u); return a.length ? a.reduce((s, p) => s + pos.get(p).y, 0) / a.length : 0; };
    if (x) c.sort((a, b) => media(a) - media(b));
    c.forEach((u, i) => pos.set(u, {x: x * 1.25, y: (alto - c.length) / 2 + i + (x % 2 ? zig : 0)}));
  });
  return {pos, w: (columnas.length - 1) * 1.25, h: alto - 1 + (columnas.length > 1 ? zig : 0)};
}

/** Grafo cualquiera: acerca los nodos vecinos y separa el resto (mayorización de la tensión). */
function tension(ids, vecinos) {
  const n = ids.length, idx = new Map(ids.map((u, i) => [u, i])), D = [];
  for (let s = 0; s < n; s++) {
    const d = Array(n).fill(-1), cola = [s];
    d[s] = 0;
    for (let k = 0; k < cola.length; k++) for (const v of vecinos(ids[cola[k]])) { const j = idx.get(v); if (d[j] < 0) { d[j] = d[cola[k]] + 1; cola.push(j); } }
    D.push(d);
  }
  const pares = [];
  for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) if (D[i][j] === 1) pares.push([i, j]);
  const relaja = orden => {
    const X = Array(n), Y = Array(n);
    orden.forEach((i, k) => { X[i] = Math.cos(2 * Math.PI * k / n) * n / 6; Y[i] = Math.sin(2 * Math.PI * k / n) * n / 6; });
    for (let it = 0; it < 160; it++) for (let i = 0; i < n; i++) {
      let sx = 0, sy = 0, sw = 0;
      for (let j = 0; j < n; j++) if (i !== j) {
        const d = D[i][j] === 1 ? 1 : D[i][j] * 1.05, w = 1 / (d * d), dx = X[i] - X[j], dy = Y[i] - Y[j], L = Math.hypot(dx, dy) || 1e-6;
        sx += w * (X[j] + d * dx / L); sy += w * (Y[j] + d * dy / L); sw += w;
      }
      if (sw) { X[i] = sx / sw; Y[i] = sy / sw; }
    }
    let nota = 0;                             // cruces de aristas y, a igualdad, distancias mal respetadas
    const gira = (a, b, c) => (X[b] - X[a]) * (Y[c] - Y[a]) - (Y[b] - Y[a]) * (X[c] - X[a]) > 0;
    pares.forEach(([a, b], p) => { for (let q = 0; q < p; q++) { const [c, d] = pares[q]; if (a !== c && a !== d && b !== c && b !== d && gira(a, b, c) !== gira(a, b, d) && gira(c, d, a) !== gira(c, d, b)) nota++; } });
    for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) nota += .2 / n * Math.pow(1 - Math.hypot(X[i] - X[j], Y[i] - Y[j]) / D[i][j], 2);
    return {X, Y, nota};
  };
  // Se prueba desde varios órdenes (siempre los mismos: el dibujo no cambia de una vez a otra) y gana el que menos cruza.
  let semilla = 7, mejor = null;
  const base = ids.map((_, i) => i);
  for (let k = 0; k < (n < 4 ? 1 : n <= 16 ? 14 : n <= 30 ? 6 : 2); k++) {
    const orden = base.slice();
    if (k) for (let i = n - 1; i > 0; i--) { semilla = semilla * 1103515245 + 12345 & 0x7fffffff; const j = semilla % (i + 1); [orden[i], orden[j]] = [orden[j], orden[i]]; }
    const r = relaja(orden);
    if (!mejor || r.nota < mejor.nota - 1e-6) mejor = r;
  }
  const {X, Y} = mejor;
  // Se gira para que lo más ancho quede en horizontal.
  const mx = X.reduce((a, b) => a + b, 0) / n, my = Y.reduce((a, b) => a + b, 0) / n;
  let xx = 0, yy = 0, xy = 0;
  for (let i = 0; i < n; i++) { const a = X[i] - mx, b = Y[i] - my; xx += a * a; yy += b * b; xy += a * b; }
  const t = -.5 * Math.atan2(2 * xy, xx - yy), c = Math.cos(t), s = Math.sin(t), P = X.map((x, i) => ({x: (x - mx) * c - (Y[i] - my) * s, y: (x - mx) * s + (Y[i] - my) * c}));
  // …y el primer nodo, arriba a la izquierda.
  const fx = P[0].x > 0 ? -1 : 1, fy = P[0].y > 0 ? -1 : 1;
  for (const p of P) { p.x *= fx; p.y *= fy; }
  const x0 = Math.min(...P.map(p => p.x)), y0 = Math.min(...P.map(p => p.y));
  return {pos: new Map(ids.map((u, i) => [u, {x: P[i].x - x0, y: P[i].y - y0}])), w: Math.max(...P.map(p => p.x)) - x0, h: Math.max(...P.map(p => p.y)) - y0};
}

/** Grafo entero, componente a componente: árbol, capas o tensión según lo que sea. */
function grafo(ids, aristas, dirigido) {
  const vec = new Map(ids.map(i => [i, new Set()])), sal = new Map(ids.map(i => [i, new Set()])), entra = new Map(ids.map(i => [i, 0]));
  for (const [a, b] of aristas) if (a !== b) {
    vec.get(a).add(b); vec.get(b).add(a);
    if (!sal.get(a).has(b)) { sal.get(a).add(b); entra.set(b, entra.get(b) + 1); }
  }
  const visto = new Set(), bloques = [];
  for (const s of ids) {
    if (visto.has(s)) continue;
    const comp = [s]; visto.add(s);
    for (let k = 0; k < comp.length; k++) for (const v of vec.get(comp[k])) if (!visto.has(v)) { visto.add(v); comp.push(v); }
    const orden = ids.filter(i => comp.includes(i)), E = orden.reduce((t, u) => t + vec.get(u).size, 0) / 2;
    if (E === comp.length - 1) {
      const raiz = dirigido ? orden.find(u => !entra.get(u)) || orden[0] : orden[0];
      bloques.push(arbol(raiz, u => ids.filter(v => vec.get(u).has(v))));
    } else bloques.push(dirigido && capas(orden, u => [...sal.get(u)]) || tension(orden, u => vec.get(u)));
  }
  return bloques;
}

/** Si cada vértice es una casilla, «(2, 3)», y las aristas van a las de al lado, cada una en su fila y su columna. Si no, null. */
function casillas(ids, aristas) {
  const pos = new Map();
  for (const k of ids) { const m = /^[([](-?\d+), ?(-?\d+)[)\]]$/.exec(k); if (!m) return null; pos.set(k, {x: +m[2], y: +m[1]}); }
  if (!aristas.length || !aristas.every(([a, b]) => Math.abs(pos.get(a).x - pos.get(b).x) < 3 && Math.abs(pos.get(a).y - pos.get(b).y) < 3)) return null;
  const xs = [...pos.values()].map(p => p.x), ys = [...pos.values()].map(p => p.y), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0;
  if (w > 14 || h > 9 || 4 * ids.length < (w + 1) * (h + 1)) return null;      // ni tan grande que no quepa, ni casi todo huecos
  for (const p of pos.values()) { p.x -= x0; p.y -= y0; }
  return [{pos, w, h}];
}

/** Reparte los bloques en filas de ancho W. Devuelve posiciones en píxeles, radio y alto total. `fijo`: lo que se dibuja no encoge. */
function encajar(bloques, W, {dx, dy, r, maxH = 440, arriba = 18, abajo = 8, hueco = 16, minimo = .32, fijo = false}) {
  let mejor = null;
  for (let f = 1; ; f -= .08) {
    const R = fijo ? r : Math.max(9, r * Math.max(f, .62)), px = dx * f, py = dy * Math.max(f, .6);
    const filas = [[]];
    let x = 0, cabe = true;
    for (const b of bloques) {
      const mas = Math.max(0, (b.nota || 0) - b.w * px / 2);          // sitio para lo que se escribe al lado de la raíz
      let ancho = b.w * px + 2 * R + hueco + mas, esc = 1;
      if (ancho > W) { esc = Math.max(.05, (W - 2 * R - hueco - mas) / Math.max(b.w * px, 1)); ancho = W; cabe = false; }
      if (x + ancho > W + .5 && filas[filas.length - 1].length) { filas.push([]); x = 0; }
      filas[filas.length - 1].push({b, x, ancho, esc});
      x += ancho;
    }
    const pos = new Map();
    let y = 0;
    for (const fila of filas) {
      if (!fila.length) continue;
      const libre = (W - fila.reduce((s, q) => s + q.ancho, 0)) / 2, h = Math.max(...fila.map(q => q.b.h)) * py + 2 * R + arriba + abajo;
      for (const {b, x, ancho, esc} of fila) for (const [id, p] of b.pos) pos.set(id, {x: libre + x + hueco / 2 + R + p.x * px * esc, y: y + arriba + R + p.y * py});
      y += h;
    }
    mejor = {pos, alto: Math.ceil(y), r: R, f};
    if (cabe && y <= maxH || f <= minimo) return mejor;
  }
}

return {arbol, binario, capas, tension, grafo, casillas, encajar};
})();
if (typeof module !== 'undefined') module.exports = Colocar;
