/* Árboles guardados en listas: binario (hijo izquierdo y derecho) y bosque (el padre de cada uno). */
{
const {RC, BASE, ARISTA, esEntero, papel, tienePapel, etiqueta, texto, corta, rotulador, estrecho} = Visor.util;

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
  pide: (m, W) => estrecho(m, W, (v, w) => encaja(modelo(v), w)),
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
  const nadie0 = !!primero && primero.length > 1 && (primero.every(x => x === 0) || (ctx.info.senales || []).includes('padres') && primero[0] === 0 && primero[1] === 0);   // padre 0 = "no tiene"
  const m = {nadie0, oculta0: !ctx.info.letra && (nadie0 || uno && sueltoEl0), juntas: ctx.info.letra && juntas.size ? juntas : null};
  modos.set(n, m);
  return m;
}
const esRaiz = (v, i, m) => v[i] === i || !esEntero(v[i]) || v[i] < 0 || v[i] >= v.length || m.nadie0 && v[i] === 0;
const esPareja = x => Array.isArray(x) && x.length > 1 && x.every(y => esEntero(y) || typeof y === 'string');
/** Con nombres en vez de números, {ana: luis, luis: luis}, o con casillas, {(0, 1): (0, 0)}: la misma lista de padres, y cómo se llama cada uno. */
function numerados(v) {
  if (Array.isArray(v)) return {padres: v, claves: null};
  const como = x => Array.isArray(x) ? Cuentas.clave(v, x) || texto(x) : String(x);
  const claves = [...new Set([...Object.keys(v), ...Object.values(v).filter(x => typeof x === 'string' || esEntero(x) && x >= 0 || esPareja(x)).map(como)])], puesto = new Map(claves.map((k, i) => [k, i]));
  return {claves, padres: claves.map((k, i) => { const x = k in v ? v[k] : k; return puesto.has(como(x)) ? puesto.get(como(x)) : esEntero(x) ? x : i; })};
}
function coloca(v, claves, W, m, N) {
  const hijos = v.map(() => []), bloques = [], visto = new Set(), letras = claves ? Math.max(...claves.map(k => Math.min(k.length, 12))) : 0, w = letras > 3 ? 14 + 7.6 * letras : 0;
  v.forEach((_, i) => { if (!(m.oculta0 && i === 0) && !esRaiz(v, i, m)) hijos[v[i]].push(i); });
  const ids = v.map((_, i) => i).filter(i => !(m.oculta0 && i === 0) && !(N && !claves && i > N && esRaiz(v, i, m) && !hijos[i].length) && !(m.juntas && !m.juntas.has(i)));      // int p[100]: lo que sobra no se dibuja
  const pon = i => { const b = Colocar.arbol(i, k => hijos[k]); for (const k of b.pos.keys()) visto.add(k); if (b.h) b.nota = 48; bloques.push(b); };
  for (const i of ids) if (esRaiz(v, i, m)) pon(i);
  for (const i of ids) if (!visto.has(i)) pon(i);                                  // ciclos (listas "siguiente")
  return {ids, w, ...Colocar.encajar(bloques, W, w ? {dx: w + 12, dy: 54, r: w / 2, fijo: true, maxH: 400, arriba: 30 - w / 2, abajo: 18 - w / 2, hueco: 14} : {dx: 40, dy: 54, r: 16, maxH: 400, abajo: 8, hueco: 14})};
}
const HERMANAS = {sz: 'tam', size: 'tam', tam: 'tam', cnt: 'tam', rank: 'rango', rk: 'rango', rnk: 'rango'};
Visor.dibujo({id: 'bosque', nombre: 'Bosque (padres, DSU)', entero: true, indices: true,
  alCargar() { modos = new Map(); },
  vale: (v, inf) => Array.isArray(v) ? v.length > 0 && v.every(x => esEntero(x) || x === null) : !!v && typeof v === 'object' && !('@' in v) && (inf.senales || []).includes('busca_raiz') && Object.values(v).every(x => esEntero(x) || typeof x === 'string' || esPareja(x)),
  pide: (m, W) => estrecho(m, W, (v, w) => { const {padres, claves} = numerados(v); return coloca(padres, claves, w, modo(m.ctx), m.ctx.N); }),
  alto(v, W, inf, ctx) { const {padres, claves} = numerados(v); return padres.length > 150 ? 90 : Math.max(96, coloca(padres, claves, W, modo(ctx), ctx.N).alto); },
  pinta(L, valor, ctx) {
    const {padres: v, claves} = numerados(valor);
    if (v.length > 150) return L.aviso('Son ' + v.length + ' nodos: demasiados para dibujarlos.');
    if (!v.length) return L.aviso('[ vacío ]');
    const {hl, vars, nombre} = ctx, m = modo(ctx), {ids, pos, r, w} = coloca(v, claves, L.W, m, ctx.N), pref = nombre.slice(0, nombre.lastIndexOf('.') + 1), aristas = [], es = claves ? i => claves[i] : i => i;
    const llama = claves ? i => corta(Cuentas.escribeClave(claves[i]), 12) : rotulador(ctx.info, null, 0);
    let hermana = null, rotulo = '';
    for (const [k, t] of Object.entries(HERMANAS)) { const x = vars[pref + k]; if (x && typeof x === 'object' && Array.isArray(x) === !claves && (claves || x.length === v.length)) { hermana = x; rotulo = t; break; } }
    for (const i of ids) if (!esRaiz(v, i, m) && pos.has(v[i])) aristas.push({id: es(i), a: es(i), b: es(v[i]), flecha: true, color: tienePapel(hl, es(i), 'updated') ? RC.updated : ARISTA, grosor: tienePapel(hl, es(i), 'updated') ? 2.8 : 1.6});
    const conHijos = new Set(aristas.map(e => e.b));
    L.red(ids.map(i => {
      const k = es(i), raiz = esRaiz(v, i, m), p = papel(hl, k), t = !raiz ? '' : hermana ? conHijos.has(k) && hermana[k] ? rotulo + ' ' + hermana[k] : '' : v[i] < -1 ? 'tam ' + -v[i] : '';
      return {id: k, ...pos.get(i), ...w ? {w, h: 28} : {r}, texto: llama(i), relleno: p ? RC[p] : raiz && conHijos.has(k) ? '#1f6f5c' : BASE, borde: tienePapel(hl, k, 'current') ? '#fff' : raiz ? '#00ff88' : undefined, etiqueta: etiqueta(hl, k), nota: t};
    }), aristas);
  }});
}
