/* Grafos: listas de adyacencia, con o sin pesos, dirigidas o no. */
{
const {RC, BASE, ARISTA, igual, esPonderada, papel, etiqueta, tienePapel} = Visor.util;
const TOPE = 60;
let cache = new Map();

// Los nodos se colocan una vez, con todas las aristas que llegará a tener el grafo:
// así no se mueven mientras se lee la entrada.
function plano(ctx, v) {
  const n = ctx.nombre;
  if (cache.has(n)) return cache.get(n);
  const claves = new Set(), pares = new Map();
  let ultimo = null, lista = true;
  for (const p of ctx.pasos) {
    const g = p.vars[n];
    if (!g || g === ultimo || typeof g !== 'object') continue;
    ultimo = g; lista = Array.isArray(g);
    const pond = esPonderada(g, ctx.info);
    for (const [u, vs] of Object.entries(g)) {
      claves.add(u);
      if (Array.isArray(vs)) for (const x of vs) { const w = String(pond && Array.isArray(x) ? x[0] : x); if (lista ? +w < g.length && +w >= 0 : true) { claves.add(w); pares.set(u + '>' + w, [u, w]); } }
    }
  }
  const usados = new Set([...pares.values()].flat());
  if (lista && !usados.has('0') && claves.size > 1) claves.delete('0');       // en 1..n, el 0 sobra
  const ids = [...claves].sort((a, b) => !isNaN(a) && !isNaN(b) ? a - b : a < b ? -1 : 1);
  const dirigido = [...pares.values()].some(([a, b]) => !pares.has(b + '>' + a));
  const r = {ids, dirigido, bloques: ids.length <= TOPE ? Colocar.grafo(ids, [...pares.values()], dirigido) : null};
  cache.set(n, r);
  return r;
}
const encaja = (P, W) => Colocar.encajar(P.bloques, W, {dx: 86, dy: 66, r: 18, maxH: 330});

Visor.dibujo({id: 'grafo', nombre: 'Grafo', entero: true,
  alCargar() { cache = new Map(); },
  vale(v, inf) {
    if (!v || typeof v !== 'object' || '@' in v) return false;
    const filas = Object.values(v), arr = Array.isArray(v);
    if (filas.length === 0) return !arr;
    if (!filas.every(Array.isArray)) return false;
    return esPonderada(v, inf) || filas.every(f => f.every(x => arr ? Number.isInteger(x) && x >= -1 && x <= v.length : typeof x !== 'object'));
  },
  alto(v, W, inf, ctx) { const P = plano(ctx, v); return P.bloques && P.ids.length ? Math.max(110, encaja(P, W).alto) : 90; },
  pinta(L, v, ctx) {
    const P = plano(ctx, v), {hl} = ctx;
    if (!P.ids.length) return L.aviso('Grafo vacío');
    if (!P.bloques) return L.aviso('Son ' + P.ids.length + ' nodos: demasiados para dibujarlos. Prueba con una entrada más pequeña.');
    const {pos, r, alto} = encaja(P, L.W), dy = Math.max(0, (L.H - alto) / 2), pond = esPonderada(v, ctx.info);
    const actual = new Set((hl.current || []).map(String)), aristas = [], hay = new Map();
    for (const [u, vs] of Object.entries(v)) for (const x of vs) { const p = pond && Array.isArray(x); hay.set(u + '>' + (p ? x[0] : x), p ? x.slice(1).join(',') : ''); }
    // Si una arista recta pasaría por encima de un tercer nodo, se curva para esquivarlo.
    const esquiva = (a, b) => {
      const A = pos.get(a), B = pos.get(b), dx = B.x - A.x, dy = B.y - A.y, L2 = dx * dx + dy * dy || 1;
      for (const id of P.ids) if (id !== a && id !== b) {
        const p = pos.get(id), t = ((p.x - A.x) * dx + (p.y - A.y) * dy) / L2, lado = (p.x - A.x) * dy - (p.y - A.y) * dx;
        if (t > .05 && t < .95 && Math.abs(lado) / Math.sqrt(L2) < r + 3) return (lado >= 0 ? 1 : -1) * 2.3 * (r + 6);
      }
      return 0;
    };
    const camino = new Set((hl.path || []).slice(1).map((x, i) => hl.path[i] + '>' + x));
    for (const [k, w] of hay) {
      const [a, b] = k.split('>'), vuelta = b + '>' + a, ida = hay.has(vuelta);
      if (ida && igual(hay.get(vuelta), w) && !P.dirigido && +b < +a) continue;             // no dirigida: se pinta una vez
      if (ida && !P.dirigido && igual(hay.get(vuelta), w) && isNaN(a) && b < a) continue;
      const enCamino = camino.has(k) || camino.has(vuelta), padre = hl.padre && (hl.padre[b] === +a || !P.dirigido && hl.padre[a] === +b);
      const viva = a !== b && actual.has(a) && actual.has(b);
      const doble = a !== b && ida && (P.dirigido || !igual(hay.get(vuelta), w));
      aristas.push({id: k, a, b, texto: w, flecha: P.dirigido, curva: a !== b && esquiva(a, b) || (doble ? 18 : 0),
        color: viva ? RC.frontier : enCamino ? RC.path : padre ? RC.visited : ARISTA, grosor: viva || enCamino ? 3.4 : padre ? 2.8 : 1.6});
    }
    L.red(P.ids.map(id => ({id, ...pos.get(id), y: pos.get(id).y + dy, r, texto: id, relleno: papel(hl, id) ? RC[papel(hl, id)] : BASE,
      borde: tienePapel(hl, id, 'current') ? '#fff' : undefined, etiqueta: etiqueta(hl, id)})), aristas);
  }});
}
