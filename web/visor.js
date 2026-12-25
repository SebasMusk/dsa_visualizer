/* visor.js — carga una traza, la recorre paso a paso y reparte cada variable a su dibujo.
 *
 * Los dibujos viven en web/dibujos/*.js y se apuntan solos con Visor.dibujo({...}).
 * El formato de la traza está en docs/formato_traza.md. No hay dependencias ni paso de compilación.
 */
const Visor = (() => {
'use strict';
const SVG = 'http://www.w3.org/2000/svg';

// ── Colores por papel ─────────────────────────────────────────────────────────
const RC = {current:'#f92672', frontier:'#ff8c00', visited:'#00cc66', path:'#a6e22e', updated:'#e6db74'};
const RP = ['path', 'visited', 'frontier', 'updated', 'current'];     // el primero que aparece, gana
const BASE = '#2d2d4e', CELDA = '#00d4d4', GRIS = '#9a9a9a', ARISTA = '#50507c';

// ── Utilidades que también usan los dibujos ───────────────────────────────────
const esEntero = x => typeof x === 'number' && Number.isInteger(x);
const esSimple = x => x === null || typeof x !== 'object';
const igual = (a, b) => a === b || JSON.stringify(a) === JSON.stringify(b);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const corta = (s, n) => s.length > n ? s.slice(0, Math.max(1, n - 1)) + '…' : s;
const listaDeEnteros = v => Array.isArray(v) && v.length > 0 && v.every(esEntero);
const NADA = '¿?';                          // así llega de C++ una variable sin inicializar
const $ = id => document.getElementById(id);

// Texto oscuro sobre rellenos claros y claro sobre oscuros.
function tinta(fondo) {
  const n = parseInt(fondo.slice(1), 16);
  return 0.299 * (n >> 16) + 0.587 * (n >> 8 & 255) + 0.114 * (n & 255) > 118 ? '#111' : '#fff';
}
// 1000000000 → 1e9: los "infinitos" de los concursos no caben en una celda.
const FAMOSOS = {'2147483647': 'INT_MAX', '-2147483648': 'INT_MIN', '1061109567': '0x3f…', '9223372036854775807': 'LL_MAX', '-9223372036854775808': 'LL_MIN', '4557430888798830399': '0x3f…'};
function numero(s) {
  if (s.length < 6) return s;
  const m = /^(-?\d{1,2}?)(0{5,})$/.exec(s);
  return FAMOSOS[s] || (m ? m[1] + 'e' + m[2].length : s);
}
function texto(v) {                         // un valor dentro de una celda
  if (typeof v === 'number') return numero(String(v));
  if (typeof v === 'string') return /^-?\d{16,}$/.test(v) ? numero(v) : v;
  if (v === null || v === undefined) return '∅';
  if (v === true) return '✓';
  if (v === false) return '·';
  if (Array.isArray(v)) return v.map(texto).join(',');
  if (typeof v === 'object') return '@' in v ? '•' : Object.values(v).map(texto).join(',');
  return String(v);
}
function papel(hl, clave) {                 // papel que manda en una celda o nodo
  for (const r of RP) for (const k of hl[r] || []) if (String(k) === String(clave)) return r;
  return null;
}
/** Cómo se rotula la posición k: el número, la letra que representa (cnt[c - 'a']) o sus bits (dp[mask]). `dim`: 0 filas, 1 columnas. */
function rotulador(inf, infoDe, largo, dim) {
  if (inf.letra && dim !== 0) return k => k < (/\d/.test(inf.letra) ? 10 : 26) ? String.fromCharCode(inf.letra.charCodeAt(0) + k) : String(k);
  const nombres = dim === undefined ? Object.keys(inf.indices || {}) : (inf.pares || []).map(q => q[dim]);
  if (largo > 1 && largo <= 64 && !(largo & largo - 1) && infoDe && nombres.some(n => infoDe(n).bits)) { const n = Math.log2(largo); return k => k.toString(2).padStart(n, '0'); }
  return String;
}
const tienePapel = (hl, clave, r) => (hl[r] || []).some(k => String(k) === String(clave));
const etiqueta = (hl, clave) => (hl.labels && hl.labels[String(clave)]) || '';

// ── Lienzo: un SVG que reutiliza sus elementos entre pasos ────────────────────
// pon() crea o actualiza el elemento `id`. Lo que no se vuelve a pintar en un paso
// desaparece al terminar, así ningún dibujo tiene que borrar nada a mano.
let ANIMAR = false;
class Lienzo {
  constructor(svg) { this.svg = svg; this.els = new Map(); this.pos = new Map(); this.reloj = 0; }
  empezar(ancho, alto) { this.W = ancho; this.H = alto; this.usados = new Set(); cancelAnimationFrame(this.reloj); }
  pon(tag, id, attrs, txt, capa) {
    let el = this.els.get(id);
    if (el && el.tagName !== tag) { el.remove(); el = null; }
    if (!el) {
      el = document.createElementNS(SVG, tag);
      this.els.set(id, el);
      (capa || this.svg).appendChild(el);
    }
    this.usados.add(id);
    for (const [k, v] of Object.entries(attrs)) if (el.getAttribute(k) !== String(v)) el.setAttribute(k, v);
    if (txt !== undefined && el.textContent !== String(txt)) el.textContent = txt;
    return el;
  }
  rect(id, x, y, w, h, relleno, mas = {}) {
    return this.pon('rect', id, {x, y, width: Math.max(1, w), height: h, rx: 4, fill: relleno, stroke: 'none', 'stroke-width': 0, class: 'suave', ...mas});
  }
  texto(id, x, y, txt, color, mas = {}) {
    return this.pon('text', id, {x, y, fill: color, 'text-anchor': 'middle', 'font-size': 12, ...mas}, txt);
  }
  linea(id, x1, y1, x2, y2, color, mas = {}) {
    return this.pon('line', id, {x1, y1, x2, y2, stroke: color, 'stroke-width': 1.5, 'stroke-linecap': 'round', ...mas});
  }
  capa(id) { return this.pon('g', id, {}); }
  aviso(txt) { this.texto('aviso', this.W / 2, this.H / 2 + 4, txt, GRIS, {'font-size': 13}); }
  terminar() {
    for (const [id, el] of this.els) if (!this.usados.has(id)) { el.remove(); this.els.delete(id); this.pos.delete(id); }
  }

  // Nodos unidos por aristas (grafos, árboles, bosques, punteros). Si un nodo cambia de
  // sitio respecto al paso anterior, se desliza hasta el nuevo y arrastra sus aristas.
  //   nodo:   {id, x, y, r | w,h, texto, relleno, borde, lineas, etiqueta, nota}
  //   arista: {id, a, b, texto, color, grosor, flecha, tenue, curva}
  red(nodos, aristas) {
    const cA = this.capa('capa-a'), cT = this.capa('capa-t'), cN = this.capa('capa-n');
    const por = new Map(nodos.map(n => [n.id, n])), desde = new Map(), rotulada = new Set(aristas.filter(e => e.texto && !e.curva).map(e => e.b));
    let mueve = false;
    for (const n of nodos) {
      const antes = this.pos.get('n' + n.id);
      desde.set(n.id, antes || {x: n.x, y: n.y});
      if (antes && (Math.abs(antes.x - n.x) > 1 || Math.abs(antes.y - n.y) > 1)) mueve = true;
      const g = this.pon('g', 'n' + n.id, {}, undefined, cN), id = 'n' + n.id + ':';
      const borde = n.borde || (n.relleno === BASE ? '#6a6a9a' : n.relleno);
      if (n.w) this.pon('rect', id + 'f', {x: -n.w / 2, y: -n.h / 2, width: n.w, height: n.h, rx: 6, fill: n.relleno, stroke: borde, 'stroke-width': 2, class: 'suave'}, undefined, g);
      else this.pon('circle', id + 'f', {r: n.r, fill: n.relleno, stroke: borde, 'stroke-width': 2, class: 'suave'}, undefined, g);
      const color = tinta(n.relleno), filas = n.lineas || [n.texto];
      filas.forEach((t, i) => {
        const tam = i ? 11 : n.w ? 13 : Math.max(9, Math.min(13, 2.1 * n.r / Math.max(1.6, String(t).length * 0.62)));
        this.pon('text', id + 't' + i, {x: 0, y: (i - (filas.length - 1) / 2) * 14 + 4.5, 'text-anchor': 'middle', 'font-size': tam, fill: color, 'font-weight': i ? 400 : 700}, t, g);
      });
      const alto = n.w ? n.h / 2 : n.r;
      const lado = n.sitio === 'i' ? -1 : n.sitio === 'd' || n.lado && rotulada.has(n.id) ? 1 : 0;      // encima ya está la letra de la arista
      if (n.etiqueta) this.pon('text', id + 'e', {x: lado * ((n.w ? n.w / 2 : n.r) + 5), y: lado ? 4 : -alto - 6, 'text-anchor': lado ? lado > 0 ? 'start' : 'end' : 'middle', 'font-size': 12, fill: RC.frontier, 'font-weight': 700, class: 'halo'}, n.etiqueta, g);
      if (n.nota) this.pon('text', id + 'q', {x: (n.w ? n.w / 2 : n.r) + 5, y: 4, 'font-size': 12, fill: '#b9b9b9', class: 'halo'}, n.nota, g);
    }
    aristas = aristas.filter(e => por.has(e.a) && por.has(e.b));
    for (const e of aristas) {
      this.pon('path', 'a' + e.id, {fill: 'none', stroke: e.color || ARISTA, 'stroke-width': e.grosor || 1.6, 'stroke-linecap': 'round', 'stroke-dasharray': e.tenue ? '4 4' : 'none', class: 'suave'}, undefined, cA);
      if (e.flecha) this.pon('path', 'f' + e.id, {fill: e.color || ARISTA, class: 'suave'}, undefined, cA);
      if (e.texto !== undefined && e.texto !== '') this.pon('text', 'w' + e.id, {'text-anchor': 'middle', 'font-size': 12, fill: '#e6db74', 'font-weight': 700, class: 'halo'}, e.texto, cT);
    }
    const borde = (n, p, dx, dy) => {        // distancia del centro al borde en la dirección (dx,dy)
      if (!n.w) return n.r + 1;
      return Math.min(n.w / 2 / Math.max(Math.abs(dx), 1e-6), n.h / 2 / Math.max(Math.abs(dy), 1e-6)) + 1;
    };
    const coloca = t => {
      const ahora = new Map();
      for (const n of nodos) {
        const d = desde.get(n.id), p = {x: d.x + (n.x - d.x) * t, y: d.y + (n.y - d.y) * t};
        ahora.set(n.id, p); this.pos.set('n' + n.id, p);
        this.els.get('n' + n.id).setAttribute('transform', 'translate(' + p.x.toFixed(1) + ' ' + p.y.toFixed(1) + ')');
      }
      const puestas = [];
      for (const e of aristas) {
        const A = ahora.get(e.a), B = ahora.get(e.b), na = por.get(e.a), nb = por.get(e.b);
        const el = this.els.get('a' + e.id);
        if (e.a === e.b) {                   // lazo
          const r = na.r || na.h / 2;
          el.setAttribute('d', `M${A.x - r * .5},${A.y - r * .8} C${A.x - r * 1.6},${A.y - r * 2.6} ${A.x + r * 1.6},${A.y - r * 2.6} ${A.x + r * .5},${A.y - r * .8}`);
          continue;
        }
        const dx = B.x - A.x, dy = B.y - A.y, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
        const c = e.curva || 0, mx = (A.x + B.x) / 2 - uy * c, my = (A.y + B.y) / 2 + ux * c;
        const fx = c ? B.x - mx : dx, fy = c ? B.y - my : dy, F = Math.hypot(fx, fy) || 1, vx = fx / F, vy = fy / F;
        const db = borde(nb, B, vx, vy), px = B.x - vx * db, py = B.y - vy * db;
        const da = borde(na, A, ux, uy), sx = A.x + ux * da, sy = A.y + uy * da;
        el.setAttribute('d', c ? `M${sx.toFixed(1)},${sy.toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${px.toFixed(1)},${py.toFixed(1)}` : `M${sx.toFixed(1)},${sy.toFixed(1)} L${px.toFixed(1)},${py.toFixed(1)}`);
        if (e.flecha) this.els.get('f' + e.id).setAttribute('d', `M${px.toFixed(1)},${py.toFixed(1)} l${(-vx * 9 - vy * 4.5).toFixed(1)},${(-vy * 9 + vx * 4.5).toFixed(1)} l${(vy * 9).toFixed(1)},${(-vx * 9).toFixed(1)} z`);
        const w = this.els.get('w' + e.id);
        if (w) {                             // el peso se corre por la arista hasta no pisar nada
          let x = 0, y = 0;
          for (const s of [.5, .38, .62, .27, .73, .5]) {
            x = A.x + dx * s - uy * (c * .5); y = A.y + dy * s + ux * (c * .5);
            if (!puestas.some(q => Math.abs(q.x - x) < 9 + 4 * (String(e.texto).length + q.n) && Math.abs(q.y - y) < 14) &&
                !nodos.some(n => { const q = ahora.get(n.id); return Math.hypot(q.x - x, q.y - y) < (n.r || n.h / 2) + 8; })) break;
          }
          puestas.push({x, y, n: String(e.texto).length});
          w.setAttribute('x', x.toFixed(1)); w.setAttribute('y', (y + 4).toFixed(1));
        }
      }
    };
    if (!mueve || !ANIMAR) return coloca(1);
    const t0 = performance.now();
    const paso = t => {
      const u = Math.min(1, (t - t0) / 280);
      coloca(u < 0 ? 0 : 1 - Math.pow(1 - u, 3));
      if (u < 1) this.reloj = requestAnimationFrame(paso);
    };
    coloca(0);
    this.reloj = requestAnimationFrame(paso);
  }
}

// ── Registro de dibujos ───────────────────────────────────────────────────────
// {id, nombre, vale(v, info), alto(v, ancho, info), pinta(lienzo, v, ctx), entero, indices, html}
const DIBUJOS = new Map();
const dibujo = d => { DIBUJOS.set(d.id, d); };

// ── Estado ────────────────────────────────────────────────────────────────────
let T = null, PASOS = [], cur = 0, INFO = {}, ELEGIDAS = {}, RANGO = null, HAY_LLAMADAS = false;
let N = 0, FILAS_LLAMADAS = 0, AVISOS = {}, tocando = false, reloj = null, velocidad = 1;

// La traza solo guarda lo que cambia en cada paso: aquí se reconstruye el estado completo.
function expandir(t) {
  const orden = new Map();
  let vars = {}, nodos = {};
  return t.pasos.map((p, i) => {
    if (p.cambia || p.quita) {
      vars = {...vars, ...p.cambia};
      for (const q of p.quita || []) delete vars[q];
      for (const k in p.cambia) if (!orden.has(k)) orden.set(k, orden.size);
      vars = Object.fromEntries(Object.entries(vars).sort((a, b) => orden.get(a[0]) - orden.get(b[0])));
    }
    if (p.nodos) {
      nodos = {...nodos, ...p.nodos};
      for (const k in nodos) if (nodos[k] === null) delete nodos[k];
    }
    return {i, linea: p.linea || 0, nivel: p.nivel || 0, salida: p.salida || 0, vars, nodos,
            llamada: p.llamada || null, resalta: p.resalta || {}, extra: p.extra || null, tras: p.tras || 0,
            sinCambio: new Set([...p.vuelven || [], ...p.llamada && p.llamada.args || []]),      // se vuelven a ver, o acaban de nacer
            fin: !!p.fin, error: p.error || null};
  });
}
const info = n => INFO[n] || (INFO[n] = {});

// ── Qué dibujo le toca a cada variable ────────────────────────────────────────
// 1. lo que ha elegido la persona   2. lo que propone la traza (reglas o modelo)   3. la forma del valor
const COLAS = new Set(['queue', 'q', 'dq', 'deque', 'cola']), PILAS = new Set(['stack', 'st', 'pila']);
const ARBOLES = new Set(['tree', 'children', 'child', 'bt', 'arbol']);
const VALORES = ['val', 'vals', 'value', 'values', 'key', 'keys'];
const ultimo = n => n.split('.').pop().replace(/_*(\[\])?$/, '');       // «vis[]»: la lista, cuando también hay un número «vis»

function pareceAdyacencia(v) {
  if (!v.every(r => r.length === v[0].length)) return true;
  return v.every(r => new Set(r).size === r.length && r.every(n => esEntero(n) && n >= 0 && n <= v.length));
}
function esPonderada(v, inf) {
  if (inf.tipo !== 'weighted_adj') return false;
  const arr = Array.isArray(v), filas = arr ? v : Object.values(v), claves = arr ? null : new Set(Object.keys(v));
  const ok = x => Array.isArray(x) && x.length >= 2 && (claves ? claves.has(String(x[0])) : esEntero(x[0]) && x[0] >= 0 && x[0] < v.length);
  return filas.length > 0 && filas.length <= 300 && filas.every(f => Array.isArray(f) && f.every(ok));
}
function esDictArbol(nombre, v) {
  const vals = Object.values(v);
  if (!vals.length || !vals.every(x => Array.isArray(x) && x.length === 2 && x.every(c => c === null || esEntero(c) || typeof c === 'string'))) return false;
  return vals.some(x => x.includes(null)) || ARBOLES.has(ultimo(nombre));
}
function porForma(nombre, v, inf) {
  const n = ultimo(nombre);
  if (inf.suelta || v === null || v === undefined || typeof v === 'number' || typeof v === 'boolean') return null;
  if (typeof v === 'string') return inf.tipo === 'str' && v.length > 0 && v.length <= 120 ? 'texto' : null;
  if (Array.isArray(v)) {
    if (inf.tipo === 'stack' || PILAS.has(n)) return 'pila';
    if (inf.tipo === 'deque' || COLAS.has(n)) return 'cola';
    if (inf.tipo === 'heap') return 'prioridad';
    if (inf.tipo === 'set') return 'lista';
    if (inf.tipo === 'structs') return 'tabla';
    if (esPonderada(v, inf)) return 'grafo';
    if (!v.length || inf.tipo === 'tuple_list' || v.every(esSimple)) return 'lista';
    if (v.length <= 300 && v.every(x => Array.isArray(x) && x.every(y => typeof y === 'number')) && pareceAdyacencia(v)) return 'grafo';
    return Array.isArray(v[0]) ? 'rejilla' : 'lista';
  }
  if ('@' in v) return null;                                       // puntero: va al panel de nodos
  if (esPonderada(v, inf)) return 'grafo';
  if (esDictArbol(nombre, v)) return 'arbol';
  const vals = Object.values(v);
  if (vals.length && vals.every(esSimple)) return 'mapa';
  if (vals.every(Array.isArray)) return inf.tipo === 'map' && !vals.length ? 'mapa' : 'grafo';
  if (DIBUJOS.get('tabla').vale(v, inf)) return 'tabla';
  return null;
}
function vistaDe(nombre, v) {
  const inf = info(nombre);
  for (const id of [ELEGIDAS[nombre], inf.vista]) {
    if (id === 'oculta') return 'oculta';
    const d = id && DIBUJOS.get(id);
    if (d && d.vale(v, inf)) return id;
  }
  return porForma(nombre, v, inf);
}
const opcionesDe = (nombre, v) => [...DIBUJOS.values()].filter(d => !d.interno && d.vale(v, info(nombre)));

// ── Paneles de un paso ────────────────────────────────────────────────────────
const refNodo = x => x === null || esEntero(x), CELDAS = new Set(['lista', 'rejilla', 'barras', 'cola', 'pila']);
function paneles(p) {
  const res = [], usadas = new Set(), vars = p.vars;
  for (const [a, b] of [['left', 'right'], ['l', 'r'], ['izq', 'der'], ['lc', 'rc']]) {
    const A = vars[a], B = vars[b], baja = [a, b].some(n => !info(n).senales || info(n).senales.includes('salta'));      // si se ha leído el código, tiene que hacer u = izq[u]
    if (baja && Array.isArray(A) && Array.isArray(B) && A.length === B.length && A.length > 1 && A.every(refNodo) && B.every(refNodo) && !ELEGIDAS[a] && !ELEGIDAS[b]) {
      const vals = VALORES.map(n => vars[n]).find(x => Array.isArray(x) && x.length === A.length);
      res.push({nombre: 'arbol_' + a + '_' + b, titulo: 'árbol (' + a + ', ' + b + ')', tipo: 'arbol', valor: {izq: A, der: B, vals: vals || null}, fijo: true, de: [a, b]});
      usadas.add(a).add(b);
      break;
    }
  }
  for (const [nombre, v] of Object.entries(vars)) {
    if (usadas.has(nombre)) continue;
    const tipo = vistaDe(nombre, v);
    if (!tipo || tipo === 'oculta') continue;
    const n = info(nombre).n, visto = Array.isArray(v) ? v.length : typeof v === 'object' ? Object.keys(v).length : 0;
    res.push({nombre, titulo: nombre, tam: n && n > visto && CELDAS.has(tipo) ? 'los ' + visto + ' primeros de ' + n : '', tipo, valor: v});
  }
  if (Object.keys(p.nodos).length) res.push({nombre: '__nodos', titulo: tituloNodos(p.nodos), tipo: 'nodos', valor: p.nodos, fijo: true});
  return res;
}
/** El valor de «e.u», «x.second.first» o «aristas[i][0]» en un paso. */
function evalua(expresion, vars) {
  if (expresion in vars) return vars[expresion];
  let v = vars[/^\w*/.exec(expresion)[0]];
  for (const m of expresion.matchAll(/\.(\w+)|\[(\w+)\]/g)) {
    if (v === null || typeof v !== 'object') return undefined;
    v = v[m[1] === 'first' ? 0 : m[1] === 'second' ? 1 : m[1] || (isNaN(m[2]) ? vars[m[2]] : m[2])];
  }
  return v;
}
const tituloNodos = nodos => [...new Set(Object.values(nodos).map(n => n.t === 'dict' ? 'diccionarios' : n.t))].join(', ');

// ── Resaltados automáticos: cambios, punteros y papeles en los grafos ─────────
const NOM_NODO = ['u', 'v', 'node', 'cur', 'curr', 'nodo', 'start', 'src'];
const NOM_VISITADO = ['visited', 'seen', 'vis', 'visitado', 'visitados', 'used', 'done'];
const NOM_FRONTERA = ['queue', 'q', 'stack', 'st', 'pq', 'frontier', 'heap', 'cola', 'pila'];
const NOM_DIST = ['dist', 'dis', 'd', 'distance', 'distancia', 'level', 'nivel', 'depth'];
const NOM_PADRE = ['parent', 'par', 'prev', 'pre', 'padre', 'from', 'p'];
const PARES = [['r', 'c'], ['nr', 'nc'], ['i', 'j'], ['x', 'y'], ['nx', 'ny'], ['curr_r', 'curr_c']];

const pon = (hl, r, k) => { const a = hl[r] || (hl[r] = []); if (!a.some(x => igual(x, k))) a.push(k); };
function rotula(hl, k, n) {
  const L = hl.labels || (hl.labels = {}), c = String(k), ya = L[c] ? L[c].split(',') : [];
  if (!ya.includes(n)) L[c] = [...ya, n].join(',');
}
function nodosEn(v, tipo, cuantos) {          // nodos que nombra un "visited" o una cola
  if (Array.isArray(v)) {
    if (tipo !== 'set' && tipo !== 'deque' && tipo !== 'stack' && tipo !== 'heap' && v.length) {
      if (v.every(x => typeof x === 'boolean') || v.length >= cuantos && v.every(x => x === 0 || x === 1))
        return v.map((x, i) => x ? String(i) : null).filter(x => x !== null);
    }
    return v.map(x => Array.isArray(x) ? x.length ? String(x[x.length - 1]) : null : String(x)).filter(x => x !== null);
  }
  return v && typeof v === 'object' ? Object.entries(v).filter(([, x]) => x && x !== -1).map(([k]) => k) : [];
}
function nuevos(ahora, antes) {               // posiciones de `ahora` que no estaban (diferencia de multiconjuntos)
  const cuenta = new Map(), res = [];
  for (const x of antes) { const k = JSON.stringify(x); cuenta.set(k, (cuenta.get(k) || 0) + 1); }
  ahora.forEach((x, i) => { const k = JSON.stringify(x), c = cuenta.get(k) || 0; if (c) cuenta.set(k, c - 1); else res.push(i); });
  return res;
}
// Un nombre solo señala una estructura en las líneas donde el código lo usa para indexarla:
// la `i` de un bucle no tiene por qué ser la `i` del siguiente.
const vale = (rangos, linea) => rangos.some(([a, b]) => linea >= a && linea <= b);
const enLinea = (tabla, linea, respaldo) => tabla ? Object.keys(tabla).filter(n => vale(tabla[n], linea)) : respaldo;

function resalta(p, prev, panel) {
  const {nombre, tipo, valor: v} = panel, vars = p.vars, hl = JSON.parse(JSON.stringify(p.resalta[nombre] || {}));
  const antes = prev && nombre in prev.vars && !p.sinCambio.has(nombre) && vistaDe(nombre, prev.vars[nombre]) === tipo ? prev.vars[nombre] : undefined;
  const ent = {};
  for (const [k, x] of Object.entries(vars)) if (esEntero(x)) ent[k] = x;
  const d = DIBUJOS.get(tipo);
  if (d.indices) {                            // todo lo que se dibuja a partir de una lista
    if (antes !== undefined) {
      const a = Array.from(v), b = Array.from(antes), t = info(nombre).tipo;
      if (tipo === 'cola' || tipo === 'prioridad' || t === 'set') for (const i of nuevos(a, b)) pon(hl, 'updated', i);
      else a.forEach((x, i) => { if (i >= b.length || !igual(x, b[i])) pon(hl, 'updated', i); });
    }
    const suyos = enLinea(info(nombre).indices, p.linea, []), primeros = new Set((info(nombre).pares || []).map(q => q[0]));
    for (const n of tipo === 'trie' ? suyos.filter(x => primeros.has(x)) : suyos) if (n in ent && ent[n] >= 0 && ent[n] < v.length) { pon(hl, 'current', ent[n]); rotula(hl, ent[n], n); }
  } else if (tipo === 'mapa') {
    if (antes) for (const [k, x] of Object.entries(v)) if (!(k in antes) || !igual(x, antes[k])) pon(hl, 'updated', k);
    for (const n of enLinea(info(nombre).indices, p.linea, [])) if (n in vars && esSimple(vars[n]) && String(vars[n]) in v) { pon(hl, 'current', String(vars[n])); rotula(hl, vars[n], n); }
  } else if (tipo === 'rejilla') {
    if (antes && antes.length === v.length) v.forEach((f, r) => Array.from(f).forEach((x, c) => { if (!antes[r] || !igual(x, antes[r][c])) pon(hl, 'updated', [r, c]); }));
    const suyos = info(nombre).pares ? info(nombre).pares.filter(q => vale(q[2], p.linea)).map(q => [q[0], q[1]]) : PARES, pares = [...suyos, ...suyos.map(([a, b]) => ['n' + a, 'n' + b])], hay = new Set(suyos.map(q => q.join()));
    for (const [a, b] of pares) {
      const r = ent[a], c = ent[b];
      if (r === undefined || c === undefined || r < 0 || c < 0 || r >= v.length || c >= v[r].length) continue;
      const vecino = a[0] === 'n' && b[0] === 'n' && (hay.has(a.slice(1) + ',' + b.slice(1)) || a.slice(1) in ent && b.slice(1) in ent);
      pon(hl, vecino ? 'frontier' : 'current', [r, c]);
      if (!vecino) { rotula(hl, 'f' + r, a); rotula(hl, 'c' + c, b); }
    }
    const casilla = x => Array.isArray(x) && x.length >= 2 && esEntero(x[0]) && esEntero(x[1]) && x[0] >= 0 && x[0] < v.length && x[1] >= 0 && x[1] < v[x[0]].length;
    for (const [n, x] of Object.entries(vars)) {            // lo visitado y la frontera también se ven en el mapa
      const c = ultimo(n), rol = NOM_VISITADO.includes(c) ? 'visited' : NOM_FRONTERA.includes(c) ? 'frontier' : null;
      if (!rol || !Array.isArray(x) || n === nombre) continue;
      if (info(n).tipo !== 'list' && x.every(casilla)) for (const k of x) pon(hl, rol, [k[0], k[1]]);
      else if (rol === 'visited' && x.length === v.length && x.every((f, r) => Array.isArray(f) && f.length === v[r].length)) x.forEach((f, r) => f.forEach((y, c2) => { if (y === true || y === 1) pon(hl, rol, [r, c2]); }));
    }
  } else if (tipo === 'bipartito') {          // cada nombre está en su lado: el que indexa, a la izquierda, y el vecino, a la derecha
    const claves = new Set(d.nodos(v, info(nombre))), {indices = {}, recorre = {}} = info(nombre);
    for (const n of enLinea(recorre, p.linea, [])) { const k = (n in indices ? 'i' : 'd') + vars[n]; if (esEntero(vars[n]) && claves.has(k)) { pon(hl, 'current', k); rotula(hl, k, n); } }
  } else if (d.nodos) {
    const claves = new Set(d.nodos(v, info(nombre)));
    let visitado = false;
    for (const [n, x] of Object.entries(vars)) {
      const c = ultimo(n);
      if (NOM_VISITADO.includes(c)) { visitado = true; for (const id of nodosEn(x, info(n).tipo, claves.size)) if (claves.has(id)) pon(hl, 'visited', id); }
      if (NOM_FRONTERA.includes(c) && Array.isArray(x)) for (const id of nodosEn(x, info(n).tipo || 'deque', claves.size)) if (claves.has(id)) pon(hl, 'frontier', id);
    }
    if (tipo !== 'arbol') {
      if (!visitado) for (const [n, x] of Object.entries(vars))       // sin "visited": un nodo con distancia ya está alcanzado
        if (NOM_DIST.includes(ultimo(n)) && Array.isArray(x) && x.length >= claves.size) {
          const vacio = x.includes(-1) ? -1 : primerValor(n);      // memset(d, -1, …) en una global que nace a 0
          x.forEach((y, i) => { if (!igual(y, vacio) && !(typeof y === 'number' && y >= 1e9) && claves.has(String(i))) pon(hl, 'visited', String(i)); });
          break;
        }
      if (Array.isArray(vars.path) && vars.path.length > 1) for (const x of vars.path) pon(hl, 'path', String(x));
      for (const [n, x] of Object.entries(vars)) if (NOM_PADRE.includes(ultimo(n)) && info(n).vista !== 'bosque' && Array.isArray(x) && x.length >= claves.size && x.every(refNodo)) hl.padre = x;
    }
    const porIndices = tipo === 'arbol' || tipo === 'matriz' || tipo === 'funcional', tablas = (panel.de || [nombre]).map(x => info(x).recorre || porIndices && info(x).indices).filter(Boolean);
    const nombres = tablas.length ? new Set(tablas.flatMap(t => enLinea(t, p.linea))) : [...NOM_NODO, 'x', ...(tipo === 'arbol' ? ['i', 'idx'] : [])];
    for (const n of tipo === 'aristas' && info(nombre).aristas ? info(nombre).aristas.nombres.filter(n => [...nombres].includes(n)) : nombres) {
      const x = evalua(n, vars);
      if (x !== null && x !== undefined && esSimple(x) && typeof x !== 'boolean' && claves.has(String(x))) { pon(hl, 'current', String(x)); rotula(hl, x, /\W(\d|first|second)\]?$/.test(n) ? '·' : n.replace(/^.*\W(?=\w)/, '')); }
    }
  }
  return {hl, antes};
}
// Valor con el que nace una lista (el "infinito" de dist, por ejemplo).
const PRIMEROS = new Map();
function primerValor(n) {
  if (!PRIMEROS.has(n)) { const s = PASOS.find(q => Array.isArray(q.vars[n]) && q.vars[n].length); PRIMEROS.set(n, s && s.vars[n][s.vars[n].length - 1]); }
  return PRIMEROS.get(n);
}

// ── Variables sueltas ─────────────────────────────────────────────────────────
function valorSuelto(v, tipo) {
  const py = T.lenguaje !== 'cpp';
  if (v === null) return py ? 'None' : 'nullptr';
  if (typeof v === 'boolean') return py ? v ? 'True' : 'False' : String(v);
  if (typeof v === 'string') return v === NADA && tipo !== 'str' ? 'sin inicializar' : "'" + corta(v, 40) + "'";
  if (Array.isArray(v)) return tipo && tipo !== 'tuple' ? corta(JSON.stringify(v), 40) : '(' + v.map(x => typeof x === 'string' ? x : valorSuelto(x)).join(', ') + ')';
  if (typeof v === 'object') return '@' in v ? '→ ' + nombreNodo(v) : corta(JSON.stringify(v), 40);
  return String(v);
}
function nombreNodo(ref) {
  const n = PASOS[cur].nodos[ref['@']];
  if (!n) return 'fuera de la vista';
  const c = Object.values(n.c).find(x => x !== null && typeof x !== 'object');
  return n.t + (c === undefined ? '' : '(' + corta(texto(c), 8) + ')');
}
function pintaVariables(p, prev) {
  const caja = $('scbadges');
  if (!caja) return;
  caja.replaceChildren();
  for (const [k, v] of Object.entries(p.vars)) {
    const t = vistaDe(k, v);
    if (t && t !== 'oculta') continue;
    if (!t && typeof v === 'object' && v && !('@' in v) && !Object.keys(v).length) continue;
    const b = document.createElement('span');
    b.className = 'badge';
    let h = '<span class="bk">' + esc(k) + '</span><span class="beq"> = </span><span class="bv">' + esc(valorSuelto(v, info(k).tipo)) + '</span>' + (info(k).bits && esEntero(v) && v >= 0 ? '<span class="bprev"> = ' + v.toString(2).padStart(4, '0') + '₂</span>' : '');
    if (prev && k in prev.vars && !p.sinCambio.has(k) && !igual(prev.vars[k], v)) {
      b.classList.add('bchg');
      if (prev.vars[k] !== NADA && !(prev.vars[k] && typeof prev.vars[k] === 'object')) h += ' <span class="bprev">(antes <s>' + esc(valorSuelto(prev.vars[k])) + '</s>)</span>';
    }
    b.innerHTML = h;
    caja.appendChild(b);
  }
  const extra = $('metaextra');
  if (extra) extra.innerHTML = Object.entries(p.extra || {}).map(([k, v]) => '<div class="mr"><span class="mk">' + esc(k) + '</span>: <span class="mv">' + esc(corta(JSON.stringify(v), 60)) + '</span></div>').join('');
}

// ── Panel de código (cuando no lo pone el editor) ─────────────────────────────
const PC = {
  python: ['def for if while return in and or not import from class else elif True False None pass break continue lambda yield with as try except finally raise del global nonlocal assert', 'int str list dict set tuple float bool range len print input map sorted enumerate zip min max sum deque defaultdict'],
  cpp: ['alignas auto bool break case catch char class const constexpr continue default delete do double else enum explicit extern false float for friend if inline int long mutable namespace new nullptr operator private protected public return short signed sizeof static struct switch template this throw true try typedef typename union unsigned using virtual void while', 'vector queue deque stack priority_queue set multiset map multimap pair string array bitset tuple unordered_map unordered_set vi vvi pii ll'],
};
function colorea(linea, lenguaje) {
  const [kw, ty] = PC[lenguaje === 'cpp' ? 'cpp' : 'python'].map(s => new Set(s.split(' ')));
  const sp = (c, s) => '<span style="color:' + c + '">' + esc(s) + '</span>';
  if (lenguaje === 'cpp' && /^\s*#/.test(linea)) return sp('#c586c0', linea);
  const re = lenguaje === 'cpp'
    ? /(\/\/.*)|("(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*'?)|(\b\d[\w.]*)|([A-Za-z_]\w*)|([^\w"'/]+|.)/g
    : /(#.*)|("(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*'?)|(\b\d[\w.]*)|([A-Za-z_]\w*)|([^\w"'#]+|.)/g;
  return linea.replace(re, (m, cm, st, nu, id) => cm ? sp('#6a9955', cm) : st ? sp('#ce9178', st) : nu ? sp('#b5cea8', nu)
    : id ? kw.has(id) ? sp('#569cd6', id) : ty.has(id) ? sp('#4ec9b0', id) : esc(id) : esc(m));
}
function pintaCodigo() {
  const caja = $('code-wrap');
  if (!caja) return;
  caja.innerHTML = T.codigo.map((l, i) => '<div class="cl" id="cl' + (i + 1) + '"><span class="ln">' + (i + 1) + '</span><span class="ls">' + colorea(l, T.lenguaje) + '</span><span class="valores"></span></div>').join('');
  for (const h of T.marcadas || []) { const el = $('cl' + h); if (el) el.classList.add('hot'); }
}
function marcaLinea(n) {
  const caja = $('code-wrap');
  if (!caja) return;
  caja.querySelectorAll('.cl.act').forEach(e => e.classList.remove('act'));
  const el = n && $('cl' + n);
  if (!el) return;
  el.classList.add('act');
  const arriba = el.offsetTop;                             // solo se mueve el panel, nunca la página
  if (arriba < caja.scrollTop + 20) caja.scrollTop = arriba - 40;
  else if (arriba + el.offsetHeight > caja.scrollTop + caja.clientHeight - 20) caja.scrollTop = arriba - caja.clientHeight + 60;
}

// ── Valores junto al código ───────────────────────────────────────────────────
// Los calcula valores.js. Los pinta el editor o, si no hay editor, van detrás de cada línea del panel de código.
let LINEAS = null, MODO = 'todas', LETRA = 0;
const POCO = 14;                            // si no caben ni estas letras, los valores tapan el final de la línea
function pintaValores(p) {
  if (MODO !== 'no' && !LINEAS) LINEAS = Valores.apunta(T, PASOS, info, numero);
  const caja = $('code-wrap'), res = new Map();
  if (!LETRA && caja) {
    const m = document.createElement('span');
    m.className = 'ls'; m.textContent = '0'.repeat(50); m.style.position = 'absolute'; caja.appendChild(m); LETRA = m.getBoundingClientRect().width / 50 || 7.8; m.remove();
  }
  const sitio = l => Math.floor((caja.clientWidth - 76) / LETRA - (T.codigo[l - 1] || '').length), hueco = AVISOS.hueco || (l => Math.max(POCO, sitio(l)));
  for (const [l, ev] of MODO === 'no' ? [] : LINEAS) {
    if (MODO === 'linea' && l !== p.linea && l !== p.tras) continue;
    const h = Valores.html(ev, cur, hueco(l), T.codigo[l - 1] || '');
    if (h) res.set(l, h);
  }
  if (AVISOS.alValorar) return AVISOS.alValorar(res);
  if (caja) for (const el of caja.children) {
    const v = el.lastChild, l = +el.id.slice(2), h = res.get(l) || '';
    if (v.dataset.h !== h) { v.innerHTML = h; v.dataset.h = h; }
    v.classList.toggle('encima', !!h && sitio(l) < POCO);
  }
}
/** 'todas', 'linea' (la que ha corrido y la que va a correr) o 'no'. */
function modoValores(m) { MODO = ['todas', 'linea', 'no'].includes(m) ? m : 'todas'; if (PASOS.length) pintaValores(PASOS[cur]); }

// ── Panel de rango: búsqueda binaria sobre la respuesta ───────────────────────
// Solo si lo/hi no indexan ninguna estructura: si la indexan, ya salen como punteros.
const RANGOS = [['lo', 'hi'], ['low', 'high'], ['l', 'r'], ['left', 'right']], MEDIOS = ['mid', 'm', 'medio'], RESP = ['ans', 'res', 'result', 'best'];
function configuraRango() {
  const idx = new Set(Object.values(INFO).flatMap(x => Object.keys(x.indices || {})));
  for (const [lo, hi] of RANGOS) {
    if (!PASOS.some(s => esEntero(s.vars[lo]) && esEntero(s.vars[hi]))) continue;
    const mid = MEDIOS.find(m => PASOS.some(s => esEntero(s.vars[m]) && esEntero(s.vars[lo]))) || null;
    if (idx.has(lo) || idx.has(hi) || mid && idx.has(mid)) return null;
    if (T.lenguaje === 'cpp' && !mid) return null;         // l, r sueltos en C++ casi nunca son una búsqueda
    let dentro = 0, cambios = 0, a = null;                 // en una búsqueda el rango se va cerrando; al ordenar por mezcla salta de un lado a otro
    for (const p of PASOS) {
      const b = [p.vars[lo], p.vars[hi]];
      if (!b.every(esEntero) || a && igual(a, b)) continue;
      if (a) { cambios++; if (b[0] >= a[0] && b[1] <= a[1]) dentro++; }
      a = b;
    }
    if (dentro < .6 * cambios) return null;
    return {lo, hi, mid};
  }
  return null;
}
function estadoRango(hasta) {                              // solo mira los pasos 0..hasta: nunca enseña el futuro
  const c = RANGO;
  if (!c) return null;
  let L0 = null, H0 = null, pl, ph, pm = null, act = null, ans = null;
  const filas = [], sale = (n, v, mid, s) => v === mid + s ? n + '=' + c.mid + (s > 0 ? '+1' : '-1') : v === mid ? n + '=' + c.mid : n + '=' + v;
  for (let i = 0; i <= hasta; i++) {
    const v = PASOS[i].vars;
    for (const a of RESP) if (a in v) { const x = v[a]; ans = typeof x === 'number' && x !== -1 ? x : null; break; }
    const lo = v[c.lo], hi = v[c.hi];
    if (!esEntero(lo) || !esEntero(hi)) continue;
    const mid = c.mid && esEntero(v[c.mid]) ? v[c.mid] : null;
    if (L0 === null) { L0 = lo; H0 = hi; }
    const mueve = pl !== undefined && (lo !== pl || hi !== ph), ult = filas[filas.length - 1];
    if (c.mid) {
      if (mueve && ult && ult.out === null && ult.mid !== null) ult.out = lo !== pl ? sale(c.lo, lo, ult.mid, 1) : sale(c.hi, hi, ult.mid, -1);
      if (mid !== null && mid !== pm) filas.push({lo, hi, mid, out: null});
    } else if (pl === undefined || mueve) filas.push({lo, hi, mid: null, out: null});
    pl = lo; ph = hi; pm = mid; act = {lo, hi, mid};
  }
  return L0 === null ? null : {cfg: c, L0, H0, act, ans, filas};
}

// ── Llamadas a funciones ──────────────────────────────────────────────────────
function estadoLlamadas(hasta) {
  const hechas = [], abiertas = [];
  for (let i = 0; i <= hasta; i++) {
    const c = PASOS[i].llamada, d = PASOS[i].nivel;
    if (!c) continue;
    if (c.tipo === 'entra') abiertas.push({texto: c.texto, d});
    else { while (abiertas.length && abiertas[abiertas.length - 1].d >= d) abiertas.pop(); hechas.push(c); }
  }
  return {hechas: hechas.slice(-4), abiertas: abiertas.slice(-4), nivel: abiertas.length, filas: FILAS_LLAMADAS};
}

/** El árbol de llamadas de todo el programa, o null si no hay recursión o no cabe. Solo se enseña lo que ya ha pasado. */
let ARBOL = null;
function arbolDeLlamadas() {
  const nodos = [], abiertas = [], recursivas = new Set(), nombreDe = t => t.slice(0, t.indexOf('('));
  PASOS.forEach((p, i) => {
    const c = p.llamada;
    if (!c) return;
    while (abiertas.length && abiertas[abiertas.length - 1].nivel >= p.nivel + (c.tipo === 'sale')) abiertas.pop();
    if (c.tipo === 'entra') {
      const n = {id: nodos.length, f: nombreDe(c.texto), args: argumentos(c.texto), nivel: p.nivel, padre: abiertas.length ? abiertas[abiertas.length - 1].id : null, entra: i, sale: Infinity, valor: null};
      if (abiertas.some(a => a.f === n.f)) recursivas.add(n.f);
      nodos.push(n); abiertas.push(n);
    } else if (abiertas.length && abiertas[abiertas.length - 1].nivel === p.nivel) { const n = abiertas.pop(); n.sale = i; n.valor = c.valor === undefined ? null : c.valor; }
  });
  if (!recursivas.size || nodos.length > 90) return null;
  // De los argumentos, solo los que cambian de una llamada a otra: el vector y la n se dan por sabidos.
  for (const f of new Set(nodos.map(n => n.f))) {
    const suyos = nodos.filter(n => n.f === f), cambian = suyos[0].args.map((_, k) => new Set(suyos.map(n => (n.args[k] || [])[1])).size > 1);
    for (const n of suyos) n.texto = (recursivas.size === 1 && recursivas.has(f) ? '' : f + ' ') + n.args.filter((a, k) => cambian[k] && a[1] !== undefined).map(a => a[1]).join(',') || f;
  }
  return nodos;
}
/** 'f(x=3, a, s="a, b")' → [['x', '3'], ['a', undefined], ['s', '"a, b"']] */
function argumentos(t) {
  const res = [];
  let prof = 0, comillas = '', trozo = '';
  for (const c of t.slice(t.indexOf('(') + 1, t.lastIndexOf(')')) + ',') {
    if (comillas) { if (c === comillas) comillas = ''; } else if (c === '"' || c === "'") comillas = c;
    else if ('([{'.includes(c)) prof++; else if (')]}'.includes(c)) prof--;
    if (c === ',' && !prof && !comillas) { if (trozo.trim()) { const [n, ...v] = trozo.trim().split('='); res.push([n, v.length ? v.join('=') : undefined]); } trozo = ''; } else trozo += c;
  }
  return res;
}

// ── Vuelta a vuelta ───────────────────────────────────────────────────────────
// Si el programa solo tiene números sueltos, su dibujo es la tabla que se haría a mano: una fila por vuelta del bucle.
let TABLA = null;
function tablaDeVueltas() {
  const veces = new Map(), suelta = v => v !== NADA && (esSimple(v) || Array.isArray(v) && v.length < 5 && v.every(esSimple));
  T.pasos.forEach(p => { if (p.tras && Object.entries(p.cambia || {}).some(([n, v]) => suelta(v) && !(p.vuelven || []).includes(n))) veces.set(p.tras, (veces.get(p.tras) || 0) + 1); });
  const linea = [...veces].sort((a, b) => b[1] - a[1] || b[0] - a[0])[0];
  if (!linea || linea[1] < 2) return null;
  const filas = PASOS.filter(p => p.tras === linea[0]), nombres = [];
  for (const p of filas) for (const [n, v] of Object.entries(p.vars)) if (suelta(v) && !nombres.includes(n)) nombres.push(n);
  const cambian = nombres.filter(n => new Set(filas.map(p => JSON.stringify(p.vars[n]))).size > 1), antes = PASOS[filas[0].i - 1];
  if (antes && cambian.every(n => n in antes.vars && suelta(antes.vars[n]))) filas.unshift(antes);      // cómo estaba todo al empezar
  return cambian.length ? {filas, nombres: cambian} : null;
}

// ── Panel derecho ─────────────────────────────────────────────────────────────
const lienzos = new Map();
let claveAnterior = null;
function caja(p, d) {
  const w = document.createElement('div');
  w.className = 'vwrap'; w.dataset.panel = p.nombre;
  const cab = document.createElement('div');
  cab.className = 'vtitle';
  cab.innerHTML = '<span class="vnom">' + esc(p.titulo) + '</span><span class="vtam"></span>';
  w.appendChild(cab);
  if (!p.fijo && !d.interno || p.opciones) {
    const s = document.createElement('select');
    s.className = 'vcomo'; s.title = 'Ver como…'; s.setAttribute('aria-label', 'Ver ' + p.titulo + ' como');
    s.onchange = () => elige(p.nombre, s.value);
    cab.appendChild(s);
  }
  const lienzo = d.html ? document.createElement('div') : document.createElementNS(SVG, 'svg');
  lienzo.setAttribute('class', d.html ? 'vhtml' : 'vsvg');
  w.appendChild(lienzo);
  lienzos.set(p.nombre, {tipo: p.tipo, el: lienzo, L: d.html ? null : new Lienzo(lienzo), alto: 0, caja: w});
  return w;
}
function elige(nombre, id) {
  const inf = info(nombre);
  if (id === (inf.vista || '')) delete ELEGIDAS[nombre]; else ELEGIDAS[nombre] = id;
  ir(cur);
  if (AVISOS.alElegir) AVISOS.alElegir(nombre, id);
}
/** Todo lo que un dibujo puede necesitar saber del paso, además del valor que pinta. */
function contexto(p, q, W) {
  const prev = p.i ? PASOS[p.i - 1] : null, {hl, antes} = q.interno ? {hl: {}, antes: undefined} : resalta(p, prev, q);
  return {W, hl, antes, info: info(q.nombre), nombre: q.nombre, vars: p.vars, nodos: p.nodos, prev, paso: p, pasos: PASOS, N, infoDe: info, enLinea: (tabla, linea) => enLinea(tabla, linea, [])};
}
function pintaPaneles(p, prev, lista) {
  const der = $('right'), clave = lista.map(q => q.nombre + ':' + q.tipo).join('|');
  if (clave !== claveAnterior) {
    claveAnterior = clave;
    der.replaceChildren(); lienzos.clear();
    const enteros = lista.filter(q => DIBUJOS.get(q.tipo).entero), medios = lista.filter(q => !DIBUJOS.get(q.tipo).entero);
    for (const q of enteros) der.appendChild(caja(q, DIBUJOS.get(q.tipo)));
    if (medios.length) {
      const g = document.createElement('div');
      g.id = 'secondary-grid'; g.className = medios.length === 1 ? 'uno' : '';
      for (const q of medios) g.appendChild(caja(q, DIBUJOS.get(q.tipo)));
      der.appendChild(g);
    }
    if (!lista.length) der.innerHTML = '<div class="nodata">' + esc(AVISOS.vacio || 'En este paso todavía no hay nada que dibujar.') + '</div>';
  }
  for (const q of lista) {
    const d = DIBUJOS.get(q.tipo), z = lienzos.get(q.nombre), W = z.el.clientWidth || 400, inf = info(q.nombre);
    const ctx = contexto(p, q, W);
    z.caja.querySelector('.vtam').textContent = q.tam || '';
    const s = z.caja.querySelector('.vcomo');
    if (s && document.activeElement !== s) {
      s.innerHTML = q.opciones ? q.opciones.map(([id, n]) => '<option value="' + id + '"' + (id === q.tipo ? ' selected' : '') + '>' + n + '</option>').join('') : opcionesDe(q.nombre, q.valor).map(o => '<option value="' + o.id + '"' + (o.id === q.tipo ? ' selected' : '') + '>' + esc(o.nombre) + '</option>').join('') + '<option value="oculta">No mostrar</option>';
      s.classList.toggle('mano', q.nombre in ELEGIDAS);
    }
    if (d.html) { d.pinta(z.el, q.valor, ctx); continue; }
    z.alto = Math.max(z.alto, Math.round(d.alto(q.valor, W, inf, ctx)));      // crece, pero no da saltos al volver atrás
    z.el.style.height = z.alto + 'px';
    z.L.empezar(W, z.alto);
    d.pinta(z.L, q.valor, ctx);
    z.L.terminar();
  }
}

// ── Salida del programa y rótulo del paso ─────────────────────────────────────
function pintaSalida(p, prev) {
  const caja = $('outwrap'), pre = $('outtext');
  if (!pre) return;
  const S = T.salida || '', n = Math.min(S.length, p.salida), a = prev ? Math.min(n, prev.salida) : 0, mal = p.fin && p.error;
  caja.classList.toggle('fin', p.fin && !mal); caja.classList.toggle('finerr', !!mal);
  let h = n > 0 ? '<span class="oold">' + esc(S.slice(0, a)) + '</span><span class="onew">' + esc(S.slice(a, n)) + '</span>' : mal ? '' : '<span class="oph">' + (p.fin ? '(el programa no ha escrito nada)' : '(sin salida todavía)') + '</span>';
  if (mal) h += (n > 0 && !S.slice(0, n).endsWith('\n') ? '\n' : '') + '<span class="oerr">✖ ' + esc(p.error) + '</span>';
  pre.innerHTML = h; pre.scrollTop = pre.scrollHeight;
}
function pintaRotulo(p) {
  const b = $('badge');
  if (!b) return;
  b.classList.toggle('bfin', p.fin && !p.error); b.classList.toggle('berr', p.fin && !!p.error);
  const src = (T.codigo[p.linea - 1] || '').trim();
  b.textContent = p.fin ? 'Fin del programa' + (p.error ? ': ' + p.error : '')
    : p.llamada && p.llamada.tipo === 'sale' ? 'Paso ' + (p.i + 1) + ' ↩ ' + p.llamada.texto
    : p.llamada ? 'Paso ' + (p.i + 1) + ' → llamada ' + p.llamada.texto
    : 'Paso ' + (p.i + 1) + ' → ' + (src || '—');
}

// ── Moverse por la traza ──────────────────────────────────────────────────────
/** Los paneles de un paso: los de las variables y, delante, los que no salen de ninguna. */
function todos(i, W) {
  const lista = paneles(PASOS[i]), r = estadoRango(i), propio = {fijo: true, interno: true};
  if (!lista.length && !HAY_LLAMADAS && TABLA) lista.push({nombre: '__vueltas', titulo: 'Vuelta a vuelta', tipo: 'vueltas', valor: {...TABLA, cur: i}, ...propio});
  if (HAY_LLAMADAS) {
    const tipo = ARBOL && ELEGIDAS.__llamadas !== 'llamadas' && DIBUJOS.get('recursion').cabe(ARBOL, W) ? 'recursion' : 'llamadas';
    lista.unshift({nombre: '__llamadas', titulo: 'Llamadas', tipo, valor: tipo === 'recursion' ? {nodos: ARBOL, cur: i} : estadoLlamadas(i), opciones: ARBOL ? [['llamadas', 'Lista'], ['recursion', 'Árbol']] : null, ...propio});
  }
  if (r) lista.unshift({nombre: '__rango', titulo: 'Rango de búsqueda: ' + [r.cfg.lo, r.cfg.hi, r.cfg.mid].filter(Boolean).join(', '), tipo: 'rango', valor: r, ...propio});
  return lista;
}
function ir(i, animado) {
  if (!PASOS.length) return;
  cur = Math.max(0, Math.min(PASOS.length - 1, i));
  ANIMAR = !!animado && !matchMedia('(prefers-reduced-motion: reduce)').matches;
  const p = PASOS[cur], prev = cur ? PASOS[cur - 1] : null, lista = todos(cur, $('right').clientWidth);
  pintaRotulo(p); pintaSalida(p, prev); marcaLinea(p.linea); pintaVariables(p, prev); pintaPaneles(p, prev, lista); pintaValores(p);
  const s = $('slider');
  if (s) { s.max = PASOS.length - 1; s.value = cur; $('counter').textContent = (cur + 1) + ' / ' + PASOS.length; $('bout').disabled = p.nivel === 0; }
  ANIMAR = false;
  if (AVISOS.alPintar) AVISOS.alPintar(p, cur, PASOS.length);
}
function para() { tocando = false; clearInterval(reloj); reloj = null; if ($('bplay')) $('bplay').textContent = '▶'; }
function toca() {
  tocando = true; $('bplay').textContent = '⏸'; clearInterval(reloj);
  reloj = setInterval(() => { if (cur >= PASOS.length - 1) para(); else ir(cur + 1, true); }, 600 / velocidad);
}
function sobre() { para(); const d = PASOS[cur].nivel; let j = cur + 1; while (j < PASOS.length - 1 && PASOS[j].nivel > d) j++; ir(j, true); }
function fuera() { para(); const d = PASOS[cur].nivel; if (!d) return; let j = cur + 1; while (j < PASOS.length - 1 && PASOS[j].nivel >= d) j++; ir(j, true); }
function ocultaCodigo() {
  const izq = $('left'), b = $('btoggle'), oculto = izq.hidden;
  izq.hidden = !oculto; $('main').classList.toggle('sin-codigo', !oculto);
  b.textContent = oculto ? '⟨ Ocultar código' : '⟩ Ver código';
  ir(cur);
}

/** Conecta los controles de la página. `avisos`: {alPintar(paso,i,total), alElegir(variable,vista), vacio}. */
function montar(avisos) {
  AVISOS = avisos || {};
  $('bprev').onclick = () => { para(); ir(cur - 1, true); };
  $('bnext').onclick = () => { para(); ir(cur + 1, true); };
  $('bplay').onclick = () => { if (tocando) return para(); if (cur >= PASOS.length - 1) ir(0); toca(); };
  $('bover').onclick = sobre; $('bout').onclick = fuera;
  $('slider').oninput = e => { para(); ir(+e.target.value); };
  $('speed').onchange = e => { velocidad = parseFloat(e.target.value) || 1; if (tocando) toca(); };
  if ($('btoggle')) $('btoggle').onclick = ocultaCodigo;
  const v = $('bvalores');
  if (v) {
    try { v.value = localStorage.getItem('viz.valores') || 'todas'; } catch (e) { /* sin memoria, el de siempre */ }
    v.onchange = () => { modoValores(v.value); try { localStorage.setItem('viz.valores', v.value); } catch (e) { /* modo privado */ } };
    modoValores(v.value);
  }
  document.addEventListener('keydown', e => {
    if (e.target.closest && e.target.closest('input,textarea,select,dialog,.CodeMirror')) return;
    if (e.key === 'ArrowRight') { e.preventDefault(); if (e.shiftKey) sobre(); else { para(); ir(cur + 1, true); } }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); para(); ir(cur - 1, true); }
  });
  let espera;
  addEventListener('resize', () => { clearTimeout(espera); espera = setTimeout(() => { LETRA = 0; ir(cur); }, 120); });
}
function prepara(traza, elegidas) {
  T = traza; INFO = traza.variables || {}; ELEGIDAS = elegidas || {}; PASOS = expandir(traza);
  PRIMEROS.clear(); claveAnterior = null; LINEAS = null;
  N = Math.max(0, ...PASOS.flatMap(p => [p.vars.n, p.vars.N]).filter(esEntero));      // int g[100]: cuánto se usa de verdad
  for (const d of DIBUJOS.values()) if (d.alCargar) d.alCargar(PASOS);
}
/** Lo que solo se sabe mirando la traza entera: si hay una búsqueda binaria, recursión o un bucle de números sueltos. */
function mira() {
  RANGO = configuraRango(); HAY_LLAMADAS = PASOS.some(p => p.llamada); ARBOL = HAY_LLAMADAS ? arbolDeLlamadas() : null; TABLA = tablaDeVueltas();
  const hondo = Math.max(0, ...PASOS.map(p => p.nivel));
  FILAS_LLAMADAS = Math.min(4, PASOS.filter(p => p.llamada && p.llamada.tipo === 'sale').length) + Math.min(4, hondo) + (hondo > 4 ? 1 : 0);
}
/** Carga una traza. `donde`: 'inicio' (por defecto), 'final' o un número de paso. */
function cargar(traza, donde, elegidas) {
  para();
  prepara(traza, elegidas);
  mira();
  pintaCodigo();
  ir(donde === 'final' ? PASOS.length - 1 : esEntero(donde) ? donde : 0);
}
/** Dibujo con el que se ve cada estructura de la traza: lo que se guarda en una contribución. */
function vistas() {
  const res = {};
  for (const p of PASOS) for (const [n, v] of Object.entries(p.vars)) { const t = vistaDe(n, v); if (t && !(n in res && Array.isArray(v) && !v.length)) res[n] = t; }
  return res;
}

// Para las pruebas: qué paneles y qué resaltados tiene un paso, sin pintar nada (ver tests/visor.js).
const examina = (i, W) => todos(i, W).map(q => ({...q, ctx: contexto(PASOS[i], q, W)}));

/** Lo que se lee junto a cada línea en el paso `i`: {línea: texto}. Para las pruebas. */
function valores(i, hueco = 60) {
  const ev = Valores.apunta(T, PASOS, info, numero);
  return Object.fromEntries([...ev].map(([l, e]) => [l, Valores.texto(Valores.html(e, i, hueco, T.codigo[l - 1] || ''))]).filter(x => x[1]));
}
/** El siguiente paso en el que corre una línea (dando la vuelta), o -1. */
function pasoEn(l) {
  const toca = i => PASOS[i].tras === l || PASOS[i].linea === l && !PASOS[i].fin;
  for (let k = 1; k <= PASOS.length; k++) { const i = (cur + k) % PASOS.length; if (toca(i)) return i; }
  return -1;
}

/** Dibujos que admite una variable en algún paso, más «oculta». */
function opciones(n) {
  const res = new Set();
  for (const p of PASOS) if (n in p.vars) for (const d of opcionesDe(n, p.vars[n])) res.add(d.id);
  return [...res, 'oculta'];
}

/** Pinta en `svg` el panel principal de una traza, en su paso más completo. Para la galería. */
function miniatura(traza, svg, W) {
  const antes = [T, PASOS, INFO, ELEGIDAS, cur, N];
  prepara(traza, {});
  let mejor = null;
  for (const f of [.62, .8, .95, .4]) {
    const i = Math.floor((PASOS.length - 1) * f), lista = paneles(PASOS[i]).filter(q => !DIBUJOS.get(q.tipo).html);
    const q = lista.find(x => DIBUJOS.get(x.tipo).entero) || lista.sort((a, b) => JSON.stringify(b.valor).length - JSON.stringify(a.valor).length)[0];
    if (q && (!mejor || DIBUJOS.get(q.tipo).entero && !DIBUJOS.get(mejor.q.tipo).entero)) mejor = {i, q};
  }
  if (mejor) {
    const {i, q} = mejor, d = DIBUJOS.get(q.tipo), p = PASOS[i], inf = info(q.nombre), ctx = contexto(p, q, W), L = new Lienzo(svg), H = Math.ceil(d.alto(q.valor, W, inf, ctx));
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    L.empezar(W, H); d.pinta(L, q.valor, ctx); L.terminar();
  }
  [T, PASOS, INFO, ELEGIDAS, cur, N] = antes;
  return !!mejor;
}

return {dibujo, montar, prepara, mira, cargar, ir, vistas, opciones, miniatura, parar: para, colorea, examina, valores, modoValores, pasoEn,
        elegidas: () => ({...ELEGIDAS}), cargarElegidas: e => { ELEGIDAS = {...e}; ir(cur); }, paso: () => cur, pasos: () => PASOS, dibujos: () => [...DIBUJOS.values()],
        util: {RC, BASE, CELDA, GRIS, ARISTA, esEntero, esSimple, igual, esc, corta, listaDeEnteros, tinta, texto, papel, tienePapel, etiqueta, esPonderada, evalua, rotulador}};
})();
