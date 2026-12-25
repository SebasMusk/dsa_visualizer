/* Árboles guardados en listas: binario (hijo izquierdo y derecho) y bosque (el padre de cada uno). */
{
const {RC, BASE, ARISTA, esEntero, papel, tienePapel, etiqueta, texto, corta, rotulador} = Visor.util;

// ── Árbol binario: dos listas left/right, o un dict {nodo: (izq, der)} ────────
function modelo(v) {
  const izq = {}, der = {}, ids = new Set(), rot = {};
  if (Array.isArray(v.izq)) {
    const N = v.izq.length, hijo = x => esEntero(x) && x > 0 && x < N ? String(x) : null;   // 0, -1 y None: sin hijo
    for (let i = 0; i < N; i++) {
      const k = String(i); izq[k] = hijo(v.izq[i]); der[k] = hijo(v.der[i]);
      if (izq[k] || der[k]) ids.add(k);
      if (izq[k]) ids.add(izq[k]);
      if (der[k]) ids.add(der[k]);
    }
    if (!ids.size) ids.add(N > 1 ? '1' : '0');
    for (const k of ids) rot[k] = v.vals ? texto(v.vals[+k]) : k;
  } else {
    const s = x => x === null || x === undefined ? null : String(x);
    for (const [k, [a, b]] of Object.entries(v)) { izq[k] = s(a); der[k] = s(b); ids.add(k); if (izq[k] !== null) ids.add(izq[k]); if (der[k] !== null) ids.add(der[k]); }
    for (const k of ids) rot[k] = k;
  }
  return {izq, der, ids: [...ids], rot};
}
function encaja(m, W) {
  const hijos = new Set([...Object.values(m.izq), ...Object.values(m.der)]);
  let raices = m.ids.filter(k => !hijos.has(k));
  if (!raices.length) raices = [m.ids[0]];
  return Colocar.encajar(raices.map(r => Colocar.binario(r, k => m.izq[k], k => m.der[k])), W, {dx: 46, dy: 52, r: 17, maxH: 380});
}
Visor.dibujo({id: 'arbol', nombre: 'Árbol binario', entero: true,
  vale: v => v && typeof v === 'object' && !Array.isArray(v) && !('@' in v) && (Array.isArray(v.izq) || Object.values(v).length > 0 && Object.values(v).every(x => Array.isArray(x) && x.length === 2 && x.every(y => y === null || typeof y !== 'object'))),
  nodos: v => modelo(v).ids,
  alto(v, W) { const m = modelo(v); return m.ids.length > 80 ? 90 : Math.max(110, encaja(m, W).alto); },
  pinta(L, v, {hl}) {
    const m = modelo(v);
    if (m.ids.length > 80) return L.aviso('Son ' + m.ids.length + ' nodos: demasiados para dibujarlos.');
    const {pos, r} = encaja(m, L.W), aristas = [];
    for (const k of m.ids) for (const h of [m.izq[k], m.der[k]]) if (h !== null && h !== undefined && pos.has(h)) aristas.push({id: k + '-' + h, a: k, b: h});
    L.red(m.ids.filter(k => pos.has(k)).map(k => ({id: k, ...pos.get(k), r, texto: corta(m.rot[k], 5), relleno: papel(hl, k) ? RC[papel(hl, k)] : BASE,
      borde: tienePapel(hl, k, 'current') ? '#fff' : undefined, etiqueta: etiqueta(hl, k)})), aristas);
  }});

// ── Bosque: v[i] es el padre de i. Raíz: v[i] == i, o negativo (entonces -v[i] es el tamaño) ──
let modos = new Map();
function modo(ctx) {                          // se decide una vez, mirando la traza entera
  const n = ctx.nombre;
  if (modos.has(n)) return modos.get(n);
  let primero = null, ultimo = null, uno = false, sueltoEl0 = true;
  const juntas = new Set();                    // si cada uno es una letra, solo se ven las que se juntan con alguna: se empieza a mirar cuando ya van todas por su cuenta
  let sueltas = false;
  for (const p of ctx.pasos) {
    const v = p.vars[n];
    if (!Array.isArray(v) || !v.length || v === ultimo) continue;
    ultimo = v; primero = primero || v;
    if (v.some((x, i) => i && x === 0) || v[0] > 0) sueltoEl0 = false;
    sueltas = sueltas || v.every((x, i) => x === i || x < 0);
    if (ctx.info.letra && sueltas) v.forEach((x, i) => { if (x !== i && x >= 0 && x < v.length) juntas.add(i).add(x); });
    for (const [k, x] of Object.entries(p.vars)) if (/(^|\.)(n|N|V|nodos)$/.test(k) && x === v.length - 1) uno = true;
  }
  const nadie0 = !!primero && primero.length > 1 && primero.every(x => x === 0);   // padre 0 = "no tiene"
  const m = {nadie0, oculta0: !ctx.info.letra && (nadie0 || uno && sueltoEl0), juntas: ctx.info.letra && juntas.size ? juntas : null};
  modos.set(n, m);
  return m;
}
const esRaiz = (v, i, m) => v[i] === i || !esEntero(v[i]) || v[i] < 0 || v[i] >= v.length || m.nadie0 && v[i] === 0;
function coloca(v, W, m, N) {
  const hijos = v.map(() => []), bloques = [], visto = new Set();
  v.forEach((_, i) => { if (!(m.oculta0 && i === 0) && !esRaiz(v, i, m)) hijos[v[i]].push(i); });
  const ids = v.map((_, i) => i).filter(i => !(m.oculta0 && i === 0) && !(N && i > N && esRaiz(v, i, m) && !hijos[i].length) && !(m.juntas && !m.juntas.has(i)));      // int p[100]: lo que sobra no se dibuja
  const pon = i => { const b = Colocar.arbol(i, k => hijos[k]); for (const k of b.pos.keys()) visto.add(k); if (b.h) b.nota = 48; bloques.push(b); };
  for (const i of ids) if (esRaiz(v, i, m)) pon(i);
  for (const i of ids) if (!visto.has(i)) pon(i);                                  // ciclos (listas "siguiente")
  return {ids, ...Colocar.encajar(bloques, W, {dx: 40, dy: 54, r: 16, maxH: 400, abajo: 8, hueco: 14})};
}
const HERMANAS = {sz: 'tam', size: 'tam', tam: 'tam', cnt: 'tam', rank: 'rango', rk: 'rango', rnk: 'rango'};
Visor.dibujo({id: 'bosque', nombre: 'Bosque (padres, DSU)', entero: true, indices: true,
  alCargar() { modos = new Map(); },
  vale: v => Array.isArray(v) && v.length > 0 && v.every(x => esEntero(x) || x === null),
  alto(v, W, inf, ctx) { return v.length > 150 ? 90 : Math.max(96, coloca(v, W, modo(ctx), ctx.N).alto); },
  pinta(L, v, ctx) {
    if (v.length > 150) return L.aviso('Son ' + v.length + ' nodos: demasiados para dibujarlos.');
    const {hl, vars, nombre} = ctx, m = modo(ctx), {ids, pos, r} = coloca(v, L.W, m, ctx.N), pref = nombre.slice(0, nombre.lastIndexOf('.') + 1), aristas = [];
    const llama = rotulador(ctx.info, null, 0);
    let hermana = null, rotulo = '';
    for (const [k, t] of Object.entries(HERMANAS)) if (Array.isArray(vars[pref + k]) && vars[pref + k].length === v.length) { hermana = vars[pref + k]; rotulo = t; break; }
    for (const i of ids) if (!esRaiz(v, i, m) && pos.has(v[i])) aristas.push({id: i, a: i, b: v[i], flecha: true, color: tienePapel(hl, i, 'updated') ? RC.updated : ARISTA, grosor: tienePapel(hl, i, 'updated') ? 2.8 : 1.6});
    const conHijos = new Set(aristas.map(e => e.b));
    L.red(ids.map(i => {
      const raiz = esRaiz(v, i, m), p = papel(hl, i), t = !raiz ? '' : hermana ? conHijos.has(i) && hermana[i] ? rotulo + ' ' + hermana[i] : '' : v[i] < -1 ? 'tam ' + -v[i] : '';
      return {id: i, ...pos.get(i), r, texto: llama(i), relleno: p ? RC[p] : raiz && conHijos.has(i) ? '#1f6f5c' : BASE, borde: tienePapel(hl, i, 'current') ? '#fff' : raiz ? '#00ff88' : undefined, etiqueta: etiqueta(hl, i), nota: t};
    }), aristas);
  }});
}
