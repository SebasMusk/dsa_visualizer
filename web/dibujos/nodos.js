/* Nodos unidos por punteros (listas enlazadas, árboles, treaps, tries) y tries guardados en una matriz. */
{
const {RC, BASE, ARISTA, igual, texto, corta} = Visor.util;
const VUELTA = /^(p|pa|par|parent|padre|father|up|prev|ant|anterior|link|fail|suf|suffix|sufl|enlace|back)$/i;     // no marcan la forma del dibujo
const IZQ = /^(l|lc|left|izq|izquierda|hi)$/i, DER = /^(r|rc|right|der|derecha|hd)$/i;
const DATO = ['val', 'value', 'valor', 'key', 'clave', 'x', 'v', 'data', 'dato', 'info', 'ch', 'c', 'name', 'nombre', 'id', 'num'];
const deDict = n => n.t === 'dict';                      // trie hecho con diccionarios: cada clave es una letra
const esRef = x => x !== null && typeof x === 'object' && !Array.isArray(x) && '@' in x;

function campos(n) {                          // separa los datos de los punteros de un nodo
  const datos = [], hijos = [], vuelta = [];
  for (const [k, v] of Object.entries(n.c)) {            // hijo: [rótulo, nodo, ¿es un campo suelto (l, r, next)?]
    if (esRef(v) && deDict(n)) hijos.push([k, String(v['@']), false]);
    else if (esRef(v)) (VUELTA.test(k) ? vuelta : hijos).push([k, String(v['@']), true]);
    else if (v === null) { if (!VUELTA.test(k)) hijos.push([k, null, true]); }
    else if (Array.isArray(v) && v.some(x => esRef(x) || x === null) && v.every(x => esRef(x) || x === null)) v.forEach((x, i) => { if (x) hijos.push([v.length === 26 ? String.fromCharCode(97 + i) : v.length === 2 ? String(i) : k + i, String(x['@'])]); });
    else if (typeof v === 'object' && !Array.isArray(v) && Object.values(v).length && Object.values(v).every(esRef)) for (const [i, x] of Object.entries(v)) hijos.push([i, String(x['@'])]);
    else if (typeof v !== 'object' || Array.isArray(v) && v.length && v.length <= 6 && v.every(x => typeof x !== 'object')) datos.push([k, v]);
  }
  datos.sort((a, b) => (DATO.indexOf(a[0]) + 1 || 99) - (DATO.indexOf(b[0]) + 1 || 99));
  return {datos, hijos, vuelta};
}

function disposicion(nodos, vars, W) {
  const ids = Object.keys(nodos).sort((a, b) => a - b), C = Object.fromEntries(ids.map(i => [i, campos(nodos[i])]));
  const ref = {}, entrantes = new Set(), simples = new Set(), binario = new Set();
  let multiple = false;
  for (const i of ids) {
    for (const [k, h, campo] of C[i].hijos) {
      if (h !== null && h !== i) entrantes.add(h);
      if (!campo) multiple = true;                       // hijos en un map o en un array: es un trie o similar
      else if (IZQ.test(k) || DER.test(k)) binario.add(k); else simples.add(k);
    }
    if (C[i].hijos.filter(h => h[1] !== null).length > 1) multiple = true;
  }
  for (const [n, v] of Object.entries(vars)) if (esRef(v) && nodos[v['@']]) (ref[v['@']] = ref[v['@']] || []).push(n);
  const enlazada = !multiple && !binario.size && simples.size <= 1;
  const cajas = {};
  let w = 34, filas = 1;
  for (const i of ids) {
    const [p, ...o] = C[i].datos, L = [p ? (typeof p[1] === 'boolean' ? p[1] ? '✓' : '·' : corta(texto(p[1]), 8)) : '·', ...o.slice(0, 3).map(([k, v]) => corta(k, 5) + ' ' + corta(texto(v), 6))];
    cajas[i] = L; filas = Math.max(filas, L.length); w = Math.max(w, ...L.map((t, j) => 14 + t.length * (j ? 6.8 : 8)));
  }
  const h = 14 * filas + 14, hijosDe = i => C[i].hijos.map(x => x[1]).filter(x => x !== null && nodos[x]);
  let raices = ids.filter(i => !entrantes.has(i));
  const bloques = [], visto = new Set();
  const pon = i => {
    const b = binario.size ? Colocar.binario(i, k => (C[k].hijos.find(x => IZQ.test(x[0])) || [])[1], k => (C[k].hijos.find(x => DER.test(x[0])) || [])[1]) : Colocar.arbol(i, hijosDe);
    const nuevos = [...b.pos.keys()].filter(k => !visto.has(k)).sort((p, q) => b.pos.get(p).y - b.pos.get(q).y);
    if (!nuevos.length) return;
    if (enlazada) { const m = Math.max(2, Math.floor((W - 20) / (w + 34))); nuevos.forEach((k, j) => b.pos.set(k, {x: j % m, y: Math.floor(j / m)})); b.w = Math.min(m, nuevos.length) - 1; b.h = Math.floor((nuevos.length - 1) / m); }
    for (const k of [...b.pos.keys()]) if (visto.has(k)) b.pos.delete(k); else visto.add(k);
    bloques.push(b);
  };
  raices.forEach(pon);
  for (const i of ids) if (!visto.has(i)) pon(i);
  const E = Colocar.encajar(bloques, W, {dx: enlazada ? w + 34 : binario.size ? w * .62 + 12 : w + 14, dy: h + (enlazada ? 34 : 30), r: w / 2, maxH: 460, arriba: 22, abajo: h / 2 - w / 2 + 14, hueco: enlazada ? 46 : 20, minimo: .5});
  return {ids, C, ref, cajas, w, h, E, enlazada, binario: binario.size > 0};
}

Visor.dibujo({id: 'nodos', nombre: 'Nodos', entero: true, interno: true, vale: () => false,
  alto(v, W, inf, ctx) { return Object.keys(v).length > 90 ? 90 : Math.max(96, disposicion(v, ctx.vars, W).E.alto); },
  pinta(L, v, {vars, prev}) {
    if (Object.keys(v).length > 90) return L.aviso('Son ' + Object.keys(v).length + ' nodos: demasiados para dibujarlos.');
    const {ids, C, ref, cajas, w, h, E, enlazada, binario} = disposicion(v, vars, L.W), aristas = [], ida = new Set();
    for (const i of ids) for (const [k, x, campo] of C[i].hijos) if (x !== null && v[x]) { ida.add(x + '>' + i); aristas.push({id: i + k + x, a: i, b: x, flecha: true, texto: campo && (enlazada || binario) ? '' : k}); }
    for (const i of ids) for (const [k, x] of C[i].vuelta) if (v[x] && !ida.has(i + '>' + x)) aristas.push({id: i + k + x, a: i, b: x, flecha: true, tenue: true, curva: 26});
    L.red(ids.map(i => {
      const a = prev && prev.nodos[i], cambia = prev && (!a || a !== v[i] && !igual(a, v[i]));
      return {id: i, ...E.pos.get(i), w, h, lineas: cajas[i], relleno: cambia ? RC.updated : BASE, borde: ref[i] ? RC.frontier : undefined, etiqueta: (ref[i] || []).join(', '), lado: true};
    }), aristas);
  }});

// ── Trie en una matriz: v[nodo][letra] = siguiente nodo (0 o -1 si no hay) ────
function trie(v) {
  const hijos = v.map(f => f.map((x, c) => [c, x]).filter(([, x]) => Number.isInteger(x) && x > 0 && x < v.length)), visto = new Set(), n = v[0].length;
  const raiz = !hijos[0].length && hijos.length > 1 && hijos[1].length ? 1 : 0, letra = c => n === 26 ? String.fromCharCode(97 + c) : n === 52 ? String.fromCharCode(c < 26 ? 97 + c : 39 + c) : n > 64 ? String.fromCharCode(c) : String(c);
  const b = Colocar.arbol(raiz, i => hijos[i].map(x => x[1]));
  for (const k of b.pos.keys()) visto.add(k);
  return {hijos, letra, bloque: b, ids: [...visto]};
}
Visor.dibujo({id: 'trie', nombre: 'Trie', entero: true, indices: true,
  vale: v => Array.isArray(v) && v.length > 0 && Array.isArray(v[0]) && v[0].length >= 2 && v.every(f => Array.isArray(f) && f.length === v[0].length && f.every(Number.isInteger)),
  alto(v, W) { const t = trie(v); return t.ids.length > 90 ? 90 : Math.max(96, Colocar.encajar([t.bloque], W, {dx: 44, dy: 56, r: 14}).alto); },
  pinta(L, v, {hl}) {
    const t = trie(v);
    if (t.ids.length > 90) return L.aviso('Son ' + t.ids.length + ' nodos: demasiados para dibujarlos.');
    const {pos, r} = Colocar.encajar([t.bloque], L.W, {dx: 44, dy: 56, r: 14}), aristas = [];
    for (const i of t.ids) for (const [c, x] of t.hijos[i]) if (pos.has(x) && pos.get(x).y > pos.get(i).y) aristas.push({id: i + '-' + c, a: i, b: x, texto: t.letra(c), color: ARISTA});
    const {papel, etiqueta, tienePapel} = Visor.util;
    L.red(t.ids.map(i => ({id: i, ...pos.get(i), r, texto: i, relleno: papel(hl, i) ? RC[papel(hl, i)] : BASE, borde: tienePapel(hl, i, 'current') ? '#fff' : undefined, etiqueta: etiqueta(hl, i), lado: true})), aristas);
  }});
}
