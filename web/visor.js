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
const RP = ['path', 'frontier', 'visited', 'updated', 'current'];     // el primero que aparece, gana: el que espera en la cola ya está visto, pero dice más que esté esperando
const BASE = '#2d2d4e', CELDA = '#00d4d4', GRIS = '#9a9a9a', ARISTA = '#50507c';

// ── Utilidades que también usan los dibujos ───────────────────────────────────
const esEntero = x => typeof x === 'number' && Number.isInteger(x);
const esSimple = x => x === null || typeof x !== 'object';
const esRef = x => x !== null && typeof x === 'object' && !Array.isArray(x) && '@' in x;
const igual = (a, b) => a === b || JSON.stringify(a) === JSON.stringify(b);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const corta = (s, n) => s.length > n ? s.slice(0, Math.max(1, n - 1)) + '…' : s;
const listaDeEnteros = v => Array.isArray(v) && v.length > 0 && v.every(esEntero);
const AVISO = /^(memoria )?liberada$|^→ |^-?\d+…\d+ \(\d+ cifras\)$/;        // lo que hay al otro lado de un puntero, que ya no hay nada, o un número enorme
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
  const m = /^(-?)(?:(1)(0{5,}?)([1-9]\d?)|(\d{1,2}?)(0{5,}))$/.exec(s);      // 1000000006 → 1e9+6, y 68000000 → 68e6. Pero 500000004, que es 1/2 módulo 1e9+7, se conoce así
  return FAMOSOS[s] || (!m ? s : m[2] ? m[1] + '1e' + (m[3] + m[4]).length + (m[1] || '+') + m[4] : m[1] + m[5] + 'e' + m[6].length);
}
const legible = t => t.replace(/"(-?\d{16,})"/g, (_, x) => numero(x));             // f(3) → ["4000000000000000000",0]: un long long enorme, dentro de una lista
function texto(v) {                         // un valor dentro de una celda
  if (typeof v === 'number') return Number.isInteger(v) ? numero(String(v)) : String(+v.toPrecision(4));
  if (typeof v === 'string') return /^-?\d{16,}$/.test(v) ? numero(v) : v.replace(/\0/g, '');
  if (v === null || v === undefined) return '∅';
  if (v === true) return '✓';
  if (v === false) return '·';
  if (Array.isArray(v)) return v.map(x => Array.isArray(x) && x.length > 1 ? '(' + texto(x) + ')' : texto(x)).join(',');      // 5,(0,1)
  if (typeof v === 'object') return '@' in v ? porFuera(v) : Object.values(v).map(texto).join(',');
  return String(v);
}
/** Un puntero dentro de una celda: a quién lleva, con lo primero que hay en ese nodo. */
let AHORA = null;                           // el paso que se está pintando
function porFuera(ref) {
  const n = !Cuentas.esIterador(ref) && AHORA && AHORA.nodos[ref['@']], x = n ? Object.values(n.c).find(y => y !== null && typeof y !== 'object') : undefined;
  return x === undefined ? '•' : '→' + corta(texto(x), 6);
}
/** Una tupla que puede llevar otras dentro: {d, {i, j}}. */
const esTupla = x => Array.isArray(x) && (x.every(esSimple) || x.length < 6 && x.every(y => esSimple(y) || Array.isArray(y) && y.length < 5 && y.every(esSimple)));
function papel(hl, clave) {                 // papel que manda en una celda o nodo
  for (const r of RP) for (const k of hl[r] || []) if (String(k) === String(clave)) return r;
  return null;
}
/** ['i-1', 'j'] → ['i', 'j'] */
const nombresDe = expresiones => [...new Set(expresiones.flatMap(e => e.match(/[A-Za-z_]\w*/g) || []))];
/** Cómo se rotula la posición k: el número, la letra que representa (cnt[c - 'a']) o sus bits (dp[mask]). `dim`: 0 filas, 1 columnas. */
function rotulador(inf, infoDe, largo, dim) {
  if (inf.casillas && dim === undefined) return k => String(inf.casillas[k]);
  const letra = dim === 0 ? inf.letra_fila : inf.letra;
  if (letra) return k => { const c = String.fromCharCode(letra.charCodeAt(0) + +k); return (/[/-9]/.test(letra) ? /\d/ : /[A-Za-z]/).test(c) ? c : String(k); };
  const nombres = nombresDe(dim === undefined ? [...Object.keys(inf.indices || {}), ...(inf.accesos || []).map(q => q[0][0])] : [...(inf.pares || []).map(q => q[dim]), ...(inf.accesos || []).map(q => q[0][dim] || '')]);
  if (largo > 1 && largo <= 64 && !(largo & largo - 1) && infoDe && nombres.some(n => infoDe(n).bits)) { const n = Math.log2(largo); return k => k.toString(2).padStart(n, '0'); }
  return String;
}
/** Las letras que caben en el rótulo de la casilla `k` sin pisar al de al lado. `hay(k)`: si esa casilla lleva rótulo. */
function sitioRotulo(k, ancho, desde, hasta, hay) {
  const libre = i => i < desde ? i >= desde - 1 : i >= hasta ? i <= hasta : !hay(i);       // por los extremos puede salirse un poco
  let a = 1, b = 1;
  while (a < 4 && libre(k - a)) a++;
  while (b < 4 && libre(k + b)) b++;
  return Math.max(1, Math.floor((2 * Math.min(a, b) - 1) * ancho / 7.4));
}
const tienePapel = (hl, clave, r) => (hl[r] || []).some(k => String(k) === String(clave));
const etiqueta = (hl, clave) => (hl.labels && hl.labels[String(clave)]) || '';

// ── Lienzo: un SVG que reutiliza sus elementos entre pasos ────────────────────
// pon() crea o actualiza el elemento `id`. Lo que no se vuelve a pintar en un paso
// desaparece al terminar, así ningún dibujo tiene que borrar nada a mano.
let ANIMAR = false;
class Lienzo {
  constructor(svg) { this.svg = svg; this.els = new Map(); this.pos = new Map(); this.reloj = 0; }
  empezar(ancho, alto) { this.W = ancho; this.H = alto; this.usados = new Set(); this.focos = []; cancelAnimationFrame(this.reloj); }      // `focos`: a qué altura está lo que se señala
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
    if (mas.stroke === RC.frontier || relleno === RC.updated) this.focos.push({de: y, a: y + h, va: mas.stroke === RC.frontier});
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
    const por = new Map(nodos.map(n => [n.id, n])), desde = new Map(), rotulada = new Set(aristas.filter(e => e.texto && !e.curva).map(e => e.b)), rotulos = [];
    // Si encima ya está la letra de la arista, el nombre va al lado: a la derecha o, si no cabe, a la izquierda. [lado, desde dónde, letras que caben]
    const ladoDe = n => {
      if (n.sitio === 'i' || n.sitio === 'd') return [n.sitio === 'i' ? -1 : 1, 0, Infinity];
      if (!n.lado || !n.etiqueta || !rotulada.has(n.id)) return [0, 0, Infinity];
      const nota = n.nota ? 7.4 * String(n.nota).length + 5 : 0, cerca = nodos.filter(q => q !== n && Math.abs(q.y - n.y) < (q.r || q.h / 2) + 8);
      const caben = s => Math.floor((Math.min(s > 0 ? this.W - n.x : n.x, ...cerca.filter(q => (q.x - n.x) * s > 0).map(q => Math.abs(q.x - n.x) - (q.r || q.w / 2) - 3)) - n.r - 6 - (s > 0 ? nota : 0)) / 7.4);
      const d = caben(1), i = caben(-1), s = d >= String(n.etiqueta).length || d >= i ? 1 : -1;
      return [s, s > 0 ? nota : 0, Math.max(2, s > 0 ? d : i)];
    };
    // Un nombre va encima de su nodo. Si ahí pisa otro nombre, una arista o un nodo, debajo; y si no, a un lado. Cada trozo ocupado, [x0, y0, x1, y1].
    const pisa = (p, q) => p[0] < q[2] && q[0] < p[2] && p[1] < q[3] && q[1] < p[3], ocupa = n => { const w = n.w ? n.w / 2 : n.r, h = n.w ? n.h / 2 : n.r; return [n.x - w, n.y - h, n.x + w, n.y + h]; };
    const cruzada = q => aristas.some(e => {
      const A = por.get(e.a), B = por.get(e.b);
      if (!A || !B || A === B || e.curva) return false;
      for (let t = 0; t <= 1; t += .04) { const x = A.x + (B.x - A.x) * t, y = A.y + (B.y - A.y) * t; if (x > q[0] && x < q[2] && y > q[1] && y < q[3]) return true; }
      return false;
    });
    const sitioDe = n => {
      const alto = n.w ? n.h / 2 : n.r, medio = n.w ? n.w / 2 : n.r, w = String(n.etiqueta).length * 7.4 + 4;
      const caja = ([x, y, ancla]) => { const x0 = n.x + x - (ancla === 'middle' ? w / 2 : ancla === 'end' ? w : 0); return [x0, n.y + y - 11, x0 + w, n.y + y + 2]; };
      const sitios = [[0, -alto - 6, 'middle'], [0, alto + 15, 'middle'], ...n.nota ? [] : [[medio + 5, 4, 'start']], [-medio - 5, 4, 'end'], [0, -alto - 20, 'middle']], libre = s => !rotulos.some(q => pisa(q, caja(s)));
      const bueno = s => { const q = caja(s); return q[0] >= 0 && q[2] <= this.W && q[1] >= 0 && q[3] <= this.H && !cruzada(q) && !nodos.some(m => m !== n && pisa(ocupa(m), q)); };
      const s = sitios.find(s => libre(s) && bueno(s)) || sitios.find(s => s[2] === 'middle' && libre(s)) || sitios[0];
      rotulos.push(caja(s));
      return s;
    };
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
        const tam = n.w ? Math.max(8.5, Math.min(i ? 11 : 13, (n.w - 6) / (.6 * Math.max(1, String(t).length)))) : i ? 11 : Math.max(9, Math.min(13, 2.1 * n.r / Math.max(1.6, String(t).length * 0.62)));
        this.pon('text', id + 't' + i, {x: 0, y: (i - (filas.length - 1) / 2) * 14 + 4.5, 'text-anchor': 'middle', 'font-size': tam, fill: color, 'font-weight': i ? 400 : 700}, t, g);
      });
      const [lado, mas, caben] = ladoDe(n), [ex, ey, ancla] = !n.etiqueta ? [] : lado ? [lado * ((n.w ? n.w / 2 : n.r) + 5 + mas), 4, lado > 0 ? 'start' : 'end'] : sitioDe(n);
      if (n.etiqueta) this.pon('text', id + 'e', {x: ex, y: ey, 'text-anchor': ancla, 'font-size': 12, fill: RC.frontier, 'font-weight': 700, class: 'halo'}, corta(String(n.etiqueta), caben), g);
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
// Los que son `entero` van a todo lo ancho, salvo que quepan dos en una fila: `pide(m, ancho)` dice cuánto necesita para verse bien, si le basta con menos.
// En `m` están su `ctx`, sin paso, y en `van` los valores que toma, cada uno con su paso.
/** Para `pide`: unos cuantos de los valores que toma, del primero al último. */
const unos = ({van}, n = 12) => van.length <= n ? van : Array.from({length: n}, (_, i) => van[Math.round(i * (van.length - 1) / (n - 1))]);
/** Para `pide`: lo más estrecho en lo que `mide(v, ancho, paso)`, que da {f, alto}, casi no encoge ni se pone mucho más alto. */
function estrecho(m, W, mide) {
  const van = unos(m), altos = van.map(([v, p]) => mide(v, W, p).alto);
  for (let w = 140; w < W; w += 20) if (van.every(([v, p], i) => { const E = mide(v, w, p); return (E.f ?? 1) >= .84 && E.alto <= 1.3 * altos[i]; })) return w;
  return Infinity;
}
const DIBUJOS = new Map();
const dibujo = d => { DIBUJOS.set(d.id, d); };

// ── Estado ────────────────────────────────────────────────────────────────────
let T = null, PASOS = [], cur = 0, INFO = {}, CON_CODIGO = false, ELEGIDAS = {}, RANGO = [], HAY_LLAMADAS = false, HAY_PANELES = false;
let N = 0, FILAS_LLAMADAS = 0, AVISOS = {}, tocando = false, reloj = null, velocidad = 1, SEGUIA = false, LEIDO = 0;

/** «por(a, b)» → «por(a=r, b=base)», si es lo que se le ha dado. También en lugar de «a=list[2]», «a=Mat» o «a={2,…}», que dicen menos. */
const conNombres = (texto, son) => Object.entries(son || {}).reduce((t, [n, v]) => t.replace(new RegExp('([(,] ?)' + n.replace(/\W/g, '\\$&') + '(?:=(?:(?:list|dict|set|deque)\\[\\d+\\]|\\{[^{}()]*\\}|[A-Z]\\w*))?(?=[,)])'), (_, a) => a + n + '=' + v), texto);
// La traza solo guarda lo que cambia en cada paso: aquí se reconstruye el estado completo.
function expandir(t) {
  const orden = new Map();
  let vars = {}, nodos = {};
  const py = t.lenguaje !== 'cpp', previos = [], sones = [];             // el último paso de cada llamada abierta, y qué es en cada una lo que recibe
  const entradas = [], quienes = [], alguno = (de, k) => { while (k >= 0 && de[k] === undefined) k--; return k < 0 ? -1 : de[k]; };      // el paso en el que entró cada una, y el último de quien la llamó
  const conMapas = Object.entries(t.variables || {}).filter(([, d]) => d.mapas).map(([n]) => n);      // en map<int, int> g[N], g[a][b] es lo que hay en la clave b
  const enormes = Object.entries(t.variables || {}).filter(([, d]) => d.n);      // de las que solo ha viajado una parte: cuánto miden y, si no son las primeras, qué casillas son
  return t.pasos.map((p, i) => {
    for (const [n, d] of p.cambia ? enormes : []) if (p.cambia[n] && typeof p.cambia[n] === 'object') Object.defineProperties(p.cambia[n], {largo: {value: (p.mide || {})[n] ?? d.n, configurable: true}, casillas: {value: d.casillas, configurable: true}});
    for (const n of p.cambia ? conMapas : []) for (const f of Object.values(p.cambia[n] || {})) if (Array.isArray(f)) Object.defineProperty(f, 'mapa', {value: true, configurable: true});
    for (const [n, claves] of Object.entries(p.orden || {})) if (p.cambia[n]) Object.defineProperty(p.cambia[n], 'orden', {value: claves, configurable: true});      // JavaScript pondría los números de menor a mayor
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
    const nivel = p.nivel || 0, linea = p.linea || 0, previo = p.llamada && p.llamada.tipo === 'entra' ? -1 : previos[nivel] ?? -1;
    const llama = p.llamada && p.llamada.tipo === 'entra' && previos[nivel - 1] === i - 1 ? i - 1 : -1;
    if (p.llamada && p.llamada.tipo === 'entra') { quienes.length = Math.min(quienes.length, nivel); quienes[nivel] = alguno(previos, nivel - 1); }
    previos.length = nivel; previos[nivel] = i;
    const fuera = p.llamada ? alguno(entradas, nivel - 1) : -1;
    entradas.length = Math.min(entradas.length, p.llamada ? nivel : nivel + 1);
    if (p.llamada && p.llamada.tipo === 'entra') entradas[nivel] = i;
    const son = sones[i] = p.son ? Object.fromEntries(Object.entries({...sones[previo], ...p.son}).filter(([, x]) => x !== null)) : sones[previo] || null;      // null: ya no es la que recibió
    // `aqui`: la línea de la que habla el paso, que es la que acaba de correr. `linea`: la siguiente. `previo`: el paso anterior de esta misma llamada.
    // `llama`: si acaba de entrar en una función, el último de la que la llama. `abre`: en qué paso entró la llamada que está sin acabar más adentro, o -1.
    // `fuera`: al entrar en una o salir de ella, lo mismo de la que la llama. Así se va de una a otra hasta main. `quien`: el último paso de quien la llamó.
    return {i, linea, aqui: p.llamada ? linea : p.tras || (p.salta || [linea])[0], previo, llama, abre: p.llamada && p.llamada.tipo === 'sale' ? fuera : alguno(entradas, nivel), fuera, quien: quienes[nivel] ?? -1, py, nivel, son, salida: p.salida || 0, vars, nodos, vueltas: p.vueltas || [], tipoDe: n => info(n).tipo,
            llamada: p.llamada ? {...p.llamada, de: son && (son.this || son.self), texto: conNombres(legible(p.llamada.texto), son), ...typeof p.llamada.valor === 'string' ? {valor: legible(p.llamada.valor)} : {}} : null, resalta: p.resalta || {}, extra: p.extra || null, tras: p.tras || 0, salta: p.salta ? p.salta[1] : 0,      // cuántas vueltas del bucle han pasado de golpe
            sinCambio: new Set([...p.vuelven || [], ...p.llamada && p.llamada.args || []]),      // se vuelven a ver, o acaban de nacer
            fin: !!p.fin, error: p.error || null};
  });
}
/** Cómo estaba todo justo antes de que corriera la línea de `p`. Casi siempre, como en el paso anterior de la misma llamada; pero si entre medias
 * ha corrido otra función, lo que ella haya cambiado y esta línea no, ya vale lo de ahora. */
function justoAntes(p) {
  const a = PASOS[p.previo];
  if (!a || p.previo === p.i - 1) return a;
  if (!p.antes) {
    const q = T.pasos[p.i], vars = {...p.vars}, nodos = {...p.nodos}, vuelve = (en, de, k) => { if (k in de) en[k] = de[k]; else delete en[k]; };
    for (const n of Object.keys(q.cambia || {})) if (!p.sinCambio.has(n)) vuelve(vars, a.vars, n);
    for (const id of Object.keys(q.nodos || {})) vuelve(nodos, a.nodos, id);
    p.antes = {...a, vars, nodos};
  }
  return p.antes;
}
const info = n => INFO[n] || (INFO[n] = {});
/** De las listas que guardan nodos, si se van quitando de ellas, como en una cola: lo que hay dentro ya lo dice el panel de los nodos. */
function listasDeNodos(t) {
  const largo = {}, lleva = x => esRef(x) || Array.isArray(x) && x.some(esRef);
  for (const p of t.pasos) for (const [n, v] of Object.entries(p.cambia || {})) if (Array.isArray(v)) {
    if (v.some(lleva)) info(n).deNodos = info(n).deNodos || {mengua: false};
    if (info(n).deNodos && v.length < largo[n]) info(n).deNodos.mengua = true;
    largo[n] = v.length;
  }
}
/** Lo que se sabe de una estructura en ese paso. Si unas funciones la reciben con un nombre y otras con otro, o si es de uno de los objetos de una clase, solo cuenta lo que
 * se hace con ella en esta llamada: mientras un método trabaja con un árbol, en el otro no pasa nada. */
function infoEn(n, p) {
  const inf = info(n);
  if (!inf.segun) return inf;
  inf.pasos = inf.pasos || new Map();
  if (!inf.pasos.has(p.i)) inf.pasos.set(p.i, enEstaLlamada(n.replace(/\[\]$/, ''), inf, p));
  return inf.pasos.get(p.i);
}
const DE_LA_CASA = ['ancho', 'celda', 'filas', 'tope', 'min', 'max'];          // lo que apuntan los dibujos para no cambiar de tamaño de un paso a otro
function enEstaLlamada(n, inf, p) {
  const nombres = Object.keys(inf.segun).filter(Boolean), llama = (q, k) => Cuentas.enLlamada(q.son, k), es = (q, k) => (llama(q, k) || '').replace(/\[\]$/, '') === n;
  const suyo = !(p.son && n in p.son) && inf.segun[''], van = nombres.filter(k => es(p, k)), enTraza = (q, l) => llama(q, l) ?? l;
  // `ajena`: aquí se está trabajando con otra como ella
  const junta = {...inf, indices: {}, recorre: {}, pares: [], accesos: [], vueltas: [], llaman: [], trozos: [], ajena: !van.length && (nombres.some(k => llama(p, k) !== undefined) || !suyo)};
  for (const c of DE_LA_CASA) Object.defineProperty(junta, c, {get: () => inf[c], set: x => { inf[c] = x; }});
  for (const c of ['visto', 'vistos', 'esperan', 'grupo']) delete junta[c];
  for (const d of [suyo || {}, ...van.map(k => inf.segun[k])]) {
    for (const c of ['indices', 'recorre']) for (const [x, r] of Object.entries(d[c] || {})) junta[c][x] = [...junta[c][x] || [], ...r];
    for (const c of ['pares', 'accesos', 'vueltas', 'llaman', 'trozos']) junta[c].push(...d[c] || []);
    if (d.esperan) junta.esperan = {...junta.esperan, ...Object.fromEntries(Object.entries(d.esperan).map(([l, x]) => [enTraza(p, l), x]))};
  }
  for (const c of ['recorre', 'pares', 'accesos', 'vueltas', 'llaman', 'trozos']) if (!inf[c]) delete junta[c];
  const apunta = (d, q) => {                  // en qué lista se ha apuntado por dónde se ha pasado, como se llama en la traza
    const suya = x => ({...x, lista: enTraza(q, x.lista), ...x.tambien && {tambien: x.tambien.map(l => enTraza(q, l))}});
    if (d.visto) junta.visto = suya(d.visto);
    if (d.vistos) junta.vistos = d.vistos.map(suya);
    if (d.grupo) junta.grupo = enTraza(q, d.grupo);
  };
  if (suyo) apunta(suyo, p);
  for (const k of van) apunta(inf.segun[k], p);
  if (!van.length && inf.visto && !junta.visto) {      // si aquí no se la recibe, en la de la última vez que se la recibió, mientras no la use otra
    const ultima = vale => { for (let i = p.i; i >= 0; i--) if (PASOS[i].son && vale(PASOS[i])) return PASOS[i]; return null; };
    const q = ultima(q => nombres.some(k => es(q, k))), nadieMas = q === ultima(q => nombres.some(k => llama(q, k) !== undefined));
    for (const k of q ? nombres.filter(k => es(q, k)) : []) {
      const l = llama(q, (inf.segun[k].visto || {}).lista || '');
      if (nadieMas || l !== undefined && ultima(q => Object.values(q.son).includes(l)) === q) apunta(inf.segun[k], q);
    }
  }
  return junta;
}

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
  if (inf.tipo !== 'weighted_adj' && !(inf.senales || []).includes('vecinos')) return false;      // vector<array<int, 2>> g[N]: no lo dice el tipo, lo dice el código
  const arr = Array.isArray(v), filas = arr ? v : Object.values(v), claves = arr ? null : new Set(Object.keys(v));
  const k = esEntero(inf.campo) ? inf.campo : 0, hay = Math.max(v.length, inf.n || 0);      // de g[100005] no llega la fila del último vértice, si de él no sale nada
  const ok = x => Array.isArray(x) && x.length >= 2 && (claves ? esSimple(x[k]) && x[k] !== null && (claves.has(String(x[k])) || (inf.senales || []).includes('vecinos')) : esEntero(x[k]) && x[k] >= 0 && x[k] < hay);      // en un diccionario, uno del que no sale nada puede no estar
  return filas.length > 0 && filas.length <= 300 && filas.every(f => Array.isArray(f) && f.every(ok));
}
function esDictArbol(nombre, v) {
  const vals = Object.values(v);
  if (!vals.length || !vals.every(x => Array.isArray(x) && x.length === 2 && x.every(c => c === null || esEntero(c) || typeof c === 'string'))) return false;
  return vals.some(x => x.includes(null)) || ARBOLES.has(ultimo(nombre));
}
/** Structs que solo guardan un puntero, y alguno lleva a un nodo: la tabla ya sale en el panel de nodos. */
const soloPunteros = v => v.length > 1 && v.some(x => x && Object.values(x).some(esRef)) && v.every(x => x && Object.values(x).length === 1 && Object.values(x).every(y => y === null || esRef(y)));
function porForma(nombre, v, inf) {
  const n = ultimo(nombre);
  if (inf.suelta || v === null || v === undefined || typeof v === 'number' || typeof v === 'boolean') return null;
  if (typeof v === 'string') return inf.tipo === 'str' && v.length > 0 && v.length <= 120 ? 'texto' : null;
  if (Array.isArray(v)) {
    if (v.some(esRef) && v.every(x => x === null || esRef(x)) || !v.length && inf.deNodos) return null;      // punteros: sus nombres van en el panel de nodos
    if (inf.tipo === 'structs') return soloPunteros(v) ? null : 'tabla';
    const mengua = !CON_CODIGO || (inf.senales || []).includes('mengua');       // si se ha leído el código, llamarse «st» no basta
    if (inf.tipo === 'heap') return 'prioridad';
    if (inf.tipo === 'set') return 'lista';
    if (inf.tipo === 'stack' || PILAS.has(n) && mengua) return 'pila';
    if (inf.tipo === 'deque' || COLAS.has(n) && mengua) return 'cola';
    if (esPonderada(v, inf)) return 'grafo';
    if (!v.length || inf.tipo === 'tuple_list' || v.every(esSimple)) return 'lista';
    if (v.length <= 300 && v.every(x => Array.isArray(x) && x.every(y => typeof y === 'number')) && pareceAdyacencia(v) && (!inf.senales || inf.senales.some(s => ['vecinos', 'fila_crece', 'recorre_fila', 'weighted_adj'].includes(s)))) return 'grafo';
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
/** Una tabla que no llega como tal (`malla`): una lista con una fila detrás de otra, X[i*m + j], o un mapa con claves (i, j). Da sus filas, siempre
 * las mismas para el mismo valor, o null si no se puede. `desde`: cómo se llaman la primera fila y la primera columna. `sitio`: en qué casilla cae un índice. */
let MONTADAS = new Map();
function enFilas(nombre, v, p) {
  const m = info(nombre).malla;
  if (!m || v === null || v.casillas) return null;
  const hechas = MONTADAS.get(nombre) || MONTADAS.set(nombre, new Map()).get(nombre);
  let filas, sitio, w = 0;
  if (m.filas) {
    if (typeof v !== 'object' || Array.isArray(v) || '@' in v) return null;
    if (hechas.has(v)) return hechas.get(v);
    const [a, b] = m.filas, [c, d] = m.columnas;
    sitio = k => { const q = Cuentas.enFila(k); return q && q[0] >= a && q[0] <= b && q[1] >= c && q[1] <= d ? [q[0] - a, q[1] - c] : null; };
    filas = Array.from({length: b - a + 1}, () => Array(d - c + 1).fill(undefined));
    for (const [k, x] of Object.entries(v)) { const q = sitio((k.match(/-?\d+/g) || []).map(Number)); if (q) filas[q[0]][q[1]] = x; }
  } else {
    if (!Array.isArray(v) && typeof v !== 'string') return null;
    if (m.ancho === undefined) {                // si la m no está siempre a la vista, vale lo que valía la última vez; y al principio, lo que va a valer
      let ya = 0;
      m.ancho = PASOS.map(q => { const x = evalua(m.columnas, q); return ya = esEntero(x) && x > 1 ? x : ya; });
      ya = m.ancho.find(x => x) || 0;
      m.ancho = m.ancho.map(x => x || ya);
    }
    w = m.ancho[p.i];
    if (!w || v.length <= w) return null;
    if (hechas.has(v) && hechas.get(v).ancho === w) return hechas.get(v);
    filas = [];
    for (let k = m.base || 0; k < v.length; k += w) filas.push(v.slice(k, k + w));
    sitio = k => { k -= m.base || 0; const f = Math.floor(k / w); return esEntero(k) && k >= 0 && f < filas.length && k % w < filas[f].length ? [f, k % w] : null; };
  }
  Object.defineProperties(filas, {desde: {value: m.filas ? [m.filas[0], m.columnas[0]] : m.desde || [0, 0]}, sitio: {value: sitio}, ancho: {value: w}});
  hechas.set(v, filas);
  return filas;
}
/** Lo que pinta ese dibujo de esa variable en el paso `p`, si la sabe pintar: su valor, o las filas de la tabla que guarda. */
function loQuePinta(id, nombre, v, p) {
  const d = DIBUJOS.get(id), filas = id === 'rejilla' ? enFilas(nombre, v, p) : null;
  return d && d.vale(filas || v, info(nombre)) ? filas || v : undefined;
}
function vistaDe(nombre, v, p) {
  const inf = info(nombre);
  for (const id of [ELEGIDAS[nombre], inf.vista]) {
    if (id === 'oculta') return 'oculta';
    if (id && loQuePinta(id, nombre, v, p) !== undefined) return id;
  }
  return porForma(nombre, v, inf);
}
const opcionesDe = (nombre, v, p) => [...DIBUJOS.values()].filter(d => !d.interno && loQuePinta(d.id, nombre, v, p) !== undefined);

// ── Paneles de un paso ────────────────────────────────────────────────────────
const refNodo = x => x === null || esEntero(x), CELDAS = new Set(['lista', 'rejilla', 'barras', 'cola', 'pila']);
function paneles(p) {
  const res = [], usadas = new Set(), vars = p.vars;
  for (const [a, b] of [['left', 'right'], ['l', 'r'], ['izq', 'der'], ['lc', 'rc']]) {
    const A = vars[a], B = vars[b], baja = [a, b].some(n => !info(n).senales || info(n).senales.includes('salta'));      // si se ha leído el código, tiene que hacer u = izq[u]
    if (baja && info(a).vista !== 'oculta' && Array.isArray(A) && Array.isArray(B) && A.length === B.length && A.length > 1 && A.every(refNodo) && B.every(refNodo) && !ELEGIDAS[a] && !ELEGIDAS[b]) {
      const vals = VALORES.map(n => vars[n]).find(x => Array.isArray(x) && x.length === A.length);
      res.push({nombre: 'arbol_' + a + '_' + b, titulo: 'árbol (' + a + ', ' + b + ')', tipo: 'arbol', valor: {izq: A, der: B, vals: vals || null}, fijo: true, de: [a, b]});
      usadas.add(a).add(b);
      break;
    }
  }
  for (const [nombre, v] of Object.entries(vars)) {
    if (usadas.has(nombre)) continue;
    const tipo = vistaDe(nombre, v, p);
    if (!tipo || tipo === 'oculta') continue;
    const n = v && v.largo, visto = Array.isArray(v) ? v.length : typeof v === 'object' ? Object.keys(v).length : 0;
    res.push({nombre, titulo: info(nombre).recuerda ? 'Lo que recuerda ' + info(nombre).recuerda : /^(this|self)\./.test(nombre) ? deQuien(nombre, p) : nombre, tam: n && n > visto && CELDAS.has(tipo) ? info(nombre).casillas ? visto + ' de sus ' + n + ' casillas' : 'los ' + visto + ' primeros de ' + n : '', tipo, valor: loQuePinta(tipo, nombre, v, p) || v, crudo: v, ancho: !!info(nombre).recuerda});
  }
  if (Object.keys(p.nodos).length) res.push({nombre: '__nodos', titulo: tituloNodos(p.nodos), tipo: 'nodos', valor: p.nodos, fijo: true});
  const plano = T.giros && !Object.values(INFO).some(d => d.vista === 'puntos') && DIBUJOS.get('puntos').sueltos(p, PASOS, T.giros);
  if (plano) res.push({nombre: '__plano', titulo: 'En el plano', tipo: 'puntos', valor: plano, fijo: true});
  return res;
}
/** El valor de «e.u», «aristas[i][0]» o «i - peso» en un paso. */
const evalua = (expresion, p) => expresion in p.vars ? p.vars[expresion] : Cuentas.valor(expresion, p, T.lenguaje !== 'cpp');
// Un nombre solo señala una estructura donde el código lo usa para eso: la `i` de un bucle no tiene por qué ser
// la `i` del siguiente. Cuentan la línea que acaba de correr y la que viene.
const dentro = (rangos, l) => rangos.some(([a, b]) => l >= a && l <= b);
const sangria = l => /\S/.test(T.codigo[l - 1] || '') ? T.codigo[l - 1].search(/\S/) : Infinity;
/** ¿Usa alguno de los nombres que la línea que viene va a estrenar? Antes de entrar en «for (int i = 1; …)», lo que valga i es de otro bucle. */
function estrena(p, expresiones) {
  if (!p.estrena) {
    const l = p.linea, m = p.fin || p.aqui === l || p.nivel !== (PASOS[p.i + 1] || p).nivel ? null : /^\s*for\b\s*\(?(.*)$/.exec(T.codigo[l - 1] || '');
    let vuelve = p.aqui > l;                   // ¿viene del final del propio bucle?
    for (let k = l + 1; vuelve && k <= p.aqui; k++) vuelve = sangria(k) > sangria(l);
    p.estrena = new Set(!m || vuelve ? [] : p.py ? nombresDe([m[1].split(/\bin\b/)[0]]) : [...m[1].split(';')[0].matchAll(/([A-Za-z_]\w*)\s*(?:=(?!=)|:(?!:))/g)].map(x => x[1]));
  }
  return p.estrena.size > 0 && nombresDe(expresiones).some(n => p.estrena.has(n));
}
/** De una tabla {nombre: [[desde, hasta], …]}, los nombres que valen en este paso. */
const activos = (tabla, p) => Object.keys(tabla || {}).filter(n => dentro(tabla[n], p.aqui) || dentro(tabla[n], p.linea) && !estrena(p, [n]));
/** this.p, si se sabe de qué objeto es: d[1].p */
function deQuien(n, p) { for (let q = p; q; q = PASOS[q.quien]) { const x = Cuentas.enLlamada(q.son, n); if (x) return x; } return n; }
const tituloNodos = nodos => [...new Set(Object.values(nodos).map(n => n.t === 'dict' ? 'diccionarios' : n.t))].join(', ');

// ── Variables sueltas ─────────────────────────────────────────────────────────
function valorSuelto(v, tipo) {
  const py = T.lenguaje !== 'cpp';
  if (v === null) return py ? 'None' : 'nullptr';
  if (typeof v === 'boolean') return py ? v ? 'True' : 'False' : String(v);
  if (typeof v === 'string') v = v.replace(/\0/g, '');
  if (typeof v === 'string' && tipo !== 'str' && /^-?\d{16,}$/.test(v)) return v;             // un long long que no cabe en un número de JavaScript
  if (typeof v === 'string') return tipo === 'str' ? "'" + corta(v, 40) + "'" : v === NADA ? 'sin inicializar' : AVISO.test(v) ? v : "'" + corta(v, 40) + "'";
  if (Array.isArray(v)) return tipo && tipo !== 'tuple' ? corta(JSON.stringify(v), 40) : '(' + v.map(x => typeof x === 'string' ? x : valorSuelto(x)).join(', ') + ')';
  if (typeof v === 'object') return '@' in v ? '→ ' + nombreNodo(v) : corta(JSON.stringify(v), 40);
  return String(v);
}
function nombreNodo(ref) {
  if (Cuentas.esIterador(ref)) {
    const a = Cuentas.apuntado(ref, PASOS[cur].vars), en = ref['@'][0];
    return a.fin ? a.donde : (a.clave === undefined ? '' : Cuentas.escribeClave(a.clave) + ': ') + corta(texto(a.valor), 24) + ' en ' + (a.clave !== undefined || info(en).tipo === 'set' ? en : a.donde);
  }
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
    const t = vistaDe(k, v, p);
    if (t && t !== 'oculta' || Array.isArray(v) && (v.some(esRef) || soloPunteros(v))) continue;
    if (!t && typeof v === 'object' && v && !('@' in v) && !Object.keys(v).length) continue;
    const b = document.createElement('span');
    b.className = 'badge';
    let h = '<span class="bk">' + esc(k) + '</span><span class="beq">' + (esRef(v) ? ' → ' : typeof v === 'string' && v.startsWith('→ ') && info(k).tipo !== 'str' ? ' ' : ' = ') + '</span><span class="bv">' + esc(esRef(v) ? nombreNodo(v) : valorSuelto(v, info(k).tipo)) + '</span>' + (info(k).bits && esEntero(v) && v >= 0 ? '<span class="bprev"> = ' + v.toString(2).padStart(4, '0') + '₂</span>' : '');
    if (prev && k in prev.vars && v !== NADA && !p.sinCambio.has(k) && !igual(prev.vars[k], v)) {
      b.classList.add('bchg');
      if (prev.vars[k] !== NADA && !(prev.vars[k] && typeof prev.vars[k] === 'object')) h += ' <span class="bprev">(antes <s>' + esc(valorSuelto(prev.vars[k])) + '</s>)</span>';
    }
    b.innerHTML = h;
    if (t === 'oculta') { b.classList.add('boculta'); b.title = 'Dibujarla'; b.onclick = () => elige(k, porForma(k, v, {...info(k), suelta: false}) || (opcionesDe(k, v, p)[0] || {id: 'lista'}).id); }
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
/** Se destaca la línea que acaba de correr, y una flecha señala la que viene. */
function marcaLinea(p) {
  const caja = $('code-wrap');
  if (!caja) return;
  caja.querySelectorAll('.cl.act,.cl.sig').forEach(e => e.classList.remove('act', 'sig'));
  const el = p.aqui && $('cl' + p.aqui), otra = !p.fin && p.linea !== p.aqui && $('cl' + p.linea);
  if (otra) otra.classList.add('sig');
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
    const h = Valores.html(ev, cur, hueco(l), T.codigo[l - 1] || '', e => intenta(() => decision(l, e.i), () => ''));
    if (h) res.set(l, h);
  }
  if (AVISOS.alValorar) return AVISOS.alValorar(res);
  if (caja) for (const el of caja.children) {
    const v = el.lastChild, l = +el.id.slice(2), h = res.get(l) || '';
    if (v.dataset.h !== h) { v.innerHTML = h; v.dataset.h = h; }
    v.classList.toggle('encima', !!h && sitio(l) < Math.max(POCO, Valores.texto(h).length - 1));      // un nombre largo puede no caber ni con un solo valor
  }
}
/** 'todas', 'linea' (la que ha corrido y la que va a correr) o 'no'. */
function modoValores(m) { MODO = ['todas', 'linea', 'no'].includes(m) ? m : 'todas'; if (PASOS.length) pintaValores(PASOS[cur]); }

// ── Panel de rango: búsqueda binaria sobre la respuesta ───────────────────────
// Entre qué dos se busca y con cuál se prueba lo dice el código (`busquedas`). Si la traza no trae nada del código, por el nombre, y solo si no indexan ninguna estructura.
const RANGOS = [['lo', 'hi'], ['low', 'high'], ['l', 'r'], ['left', 'right']], MEDIOS = ['mid', 'm', 'medio'], RESP = ['ans', 'res', 'result', 'best'];
function configuraRango() {
  if (T.busquedas) return T.busquedas.map(c => {           // en m = (r + l) / 2, con l = m y r = m, el código no dice cuál es la de abajo: lo dicen los valores
    const pares = PASOS.filter(p => !c.salto && p.linea >= c.lineas[0] && p.linea <= c.lineas[1]).map(p => p.vars[c.hi] - p.vars[c.lo]);
    return pares.filter(x => x < 0).length > pares.filter(x => x > 0).length ? {...c, lo: c.hi, hi: c.lo} : c;
  });
  if (Object.values(INFO).some(x => x.senales)) return [];      // se ha leído, y no hay ninguna
  const idx = new Set(Object.values(INFO).flatMap(x => nombresDe([...Object.keys(x.indices || {}), ...(x.pares || []).flatMap(q => [q[0], q[1]]), ...(x.accesos || []).flatMap(q => q[0])])));
  for (const [lo, hi] of RANGOS) {
    if (!PASOS.some(s => esEntero(s.vars[lo]) && esEntero(s.vars[hi]))) continue;
    const mid = MEDIOS.find(m => PASOS.some(s => esEntero(s.vars[m]) && esEntero(s.vars[lo]))) || null;
    if (idx.has(lo) || idx.has(hi) || mid && idx.has(mid)) return [];
    if (T.lenguaje === 'cpp' && !mid) return [];           // l, r sueltos en C++ casi nunca son una búsqueda
    let dentro = 0, cambios = 0, a = null;                 // en una búsqueda el rango se va cerrando; al ordenar por mezcla salta de un lado a otro
    for (const p of PASOS) {
      const b = [p.vars[lo], p.vars[hi]];
      if (!b.every(esEntero) || a && igual(a, b)) continue;
      if (a) { cambios++; if (b[0] >= a[0] && b[1] <= a[1]) dentro++; }
      a = b;
    }
    return dentro < .6 * cambios ? [] : [{lo, hi, mid: mid ? [mid] : [], guarda: RESP.find(n => PASOS.some(s => n in s.vars))}];
  }
  return [];
}
/** La búsqueda que se está haciendo o, si ya ha acabado, la última. Solo mira los pasos 0..hasta: nunca enseña el futuro. */
function estadoRango(hasta) {
  const num = x => typeof x === 'number' && isFinite(x);
  let e = null;
  for (let i = 0; i <= hasta; i++) for (const c of RANGO) {
    const p = PASOS[i], dentro = l => l >= c.lineas[0] && l <= c.lineas[1];
    if (c.lineas && !dentro(p.aqui) && !dentro(p.linea)) continue;             // está preguntando si vale: cabe(m)
    const lo = evalua(c.lo, p);
    let hi = evalua(c.hi, p);
    if (!num(lo) || !num(hi) || e && e.cfg === c && p.nivel < e.nivel && !(p.llamada && p.llamada.tipo === 'entra')) continue;      // si es recursiva, al volver ya se sabe
    if (!e || e.cfg !== c || lo < e.act.lo || hi > e.act.hi && !c.salto) e = {cfg: c, L0: lo, H0: hi, act: {lo, hi, mids: null}, ans: null, filas: []};      // otra búsqueda, o la misma otra vez
    e.nivel = p.nivel;
    if (c.salto) hi = Math.min(hi, e.act.hi);
    const a = e.act, ult = e.filas[e.filas.length - 1], van = c.mid.map(m => evalua(m, p)), mids = van.length && van.every(num) ? van : null;
    if (ult && ult.sale === null && (lo !== a.lo || hi !== a.hi)) {            // qué ha pasado con el que se ha probado
      const [n, v] = lo !== a.lo ? [c.lo, lo] : [c.hi, hi], k = !ult.mids ? -1 : ult.mids.includes(v) ? ult.mids.indexOf(v) : ult.mids.findIndex(m => esEntero(v) && Math.abs(v - m) === 1);
      ult.sale = c.salto ? lo !== a.lo ? c.lo + '=' + texto(lo) : 'no' : n + '=' + (k < 0 ? texto(v) : c.mid[k] + (v === ult.mids[k] ? '' : v > ult.mids[k] ? '+1' : '-1'));
    }
    if (mids && mids.length > 1 && ult && ult.sale === null && ult.lo === lo && ult.hi === hi) ult.mids = mids;      // en una ternaria, primero se calcula uno y luego el otro
    else if (mids ? !igual(mids, a.mids) && mids.every(m => m >= lo && (m < hi || m === hi && (!c.salto || c.repite))) : !c.mid.length && (!ult || lo !== a.lo || hi !== a.hi)) e.filas.push({lo, hi, mids, sale: null});
    const g = c.guarda && p.vars[c.guarda];
    e.ans = num(g) && g !== -1 ? g : null;
    e.act = {lo, hi, mids};
  }
  return e;
}

// ── Llamadas a funciones ──────────────────────────────────────────────────────
function estadoLlamadas(hasta) {
  const hechas = [], abiertas = [];
  for (let i = 0; i <= hasta; i++) {
    const c = PASOS[i].llamada, d = PASOS[i].nivel;
    if (!c) continue;
    if (c.tipo === 'entra') abiertas.push({texto: seLee(c), d});
    else { while (abiertas.length && abiertas[abiertas.length - 1].d >= d) abiertas.pop(); hechas.push({...c, texto: seLee(c)}); }
  }
  return {hechas: hechas.slice(-4), abiertas: abiertas.slice(-4), nivel: abiertas.length, filas: FILAS_LLAMADAS};
}

/** Una llamada, como se escribe en el programa: «DSU.une(a=1, b=2)» de rojo es «rojo.une(a=1, b=2)», y «Mat.operator*(o=b)» de res, «res * b». */
const SIGNOS = {add: '+', sub: '-', mul: '*', matmul: '@', truediv: '/', floordiv: '//', mod: '%', pow: '**', and: '&', or: '|', xor: '^'};
function seLee({texto: t, de}) {
  const m = /^(?:[\w:]+\.)?(?:operator([-+*/%^&|]=?)|__(i?)([a-z]+)__)\(/.exec(t), signo = m && (m[1] || SIGNOS[m[2] + m[3]] || SIGNOS[m[3]] && SIGNOS[m[3]] + '=');
  if (signo) {
    const acaba = / → .*$/.exec(t), van = argumentos(acaba ? t.slice(0, acaba.index) : t).map(([n, v]) => v || n), dos = van.length === 1 && de ? [de, van[0]] : van;
    if (dos.length === 2) return dos.join(' ' + signo + ' ') + (acaba ? acaba[0] : '');
  }
  return de ? t.replace(/^[\w:]+\.(?=\w+\()/, de + '.') : t;
}

/** recorre(nodo) → recorre(nodo→7): de un puntero, lo que interesa es a qué nodo lleva. */
function nombraNodos() {
  const abiertas = [];                      // [como lo cuenta el programa, como se enseña] de cada llamada sin acabar
  for (const p of PASOS) {
    const c = p.llamada;
    if (!c) continue;
    if (c.tipo === 'entra') {
      const mal = !c.texto.endsWith(')') || c.texto.includes('…'), como = mal ? [] : argumentos(c.texto).map(([n, v]) => {
        const x = p.vars[n], nodo = x && esRef(x) && !Cuentas.esIterador(x) && p.nodos[x['@']], dice = nodo && Object.values(nodo.c).find(y => y !== null && typeof y !== 'object');
        return nodo && dice !== undefined ? n + '→' + corta(texto(dice), 8) : x === null && !v ? n + '→∅' : v === undefined ? n : n + '=' + v;
      });
      abiertas[p.nivel] = [c.texto, mal ? c.texto : c.texto.slice(0, c.texto.indexOf('(') + 1) + como.join(', ') + ')'];
      p.llamada = {...c, texto: abiertas[p.nivel][1]};
    } else {
      const [era, es] = abiertas[p.nivel] || ['', ''];
      if (era && c.texto.startsWith(era)) p.llamada = {...c, texto: es + c.texto.slice(era.length)};
    }
  }
}
/** El árbol de llamadas de todo el programa, o null si no hay recursión o no cabe. Solo se enseña lo que ya ha pasado. */
let ARBOL = null;
function arbolDeLlamadas() {
  const nodos = [], abiertas = [], recursivas = new Set(), nombreDe = t => t.slice(0, t.indexOf('(')), ultimo = [], ramas = T.ramas || {};
  const sinDecir = v => v !== undefined && /^\w+\[\d+\]$/.test(v);          // «dict[2]»: un diccionario con dos cosas no dice cuál es
  PASOS.forEach((p, i) => {
    const c = p.llamada;
    ultimo.length = Math.min(ultimo.length, p.nivel + 1); ultimo[p.nivel] = p;
    if (!c) return;
    while (abiertas.length && abiertas[abiertas.length - 1].nivel >= p.nivel + (c.tipo === 'sale')) abiertas.pop();
    if (c.tipo === 'entra') {
      const n = {id: nodos.length, f: nombreDe(c.texto), args: argumentos(c.texto).map(([n, v]) => [n.replace(/→.*/, ''), n.includes('→') ? n.slice(n.indexOf('→') + 1) : v]), nivel: p.nivel, padre: abiertas.length ? abiertas[abiertas.length - 1].id : null, entra: i, sale: Infinity, valor: null};
      const de = ultimo[p.nivel - 1], por = de && ramas[de.linea] || [];      // por dónde va el «for» que la llama
      if (por.length && n.padre !== null && nodos[n.padre].f === n.f && por.every(x => x in de.vars && esSimple(de.vars[x]))) Object.assign(n, {por, rama: por.map(x => texto(de.vars[x])).join(',')});
      if (abiertas.some(a => a.f === n.f)) recursivas.add(n.f);
      nodos.push(n); abiertas.push(n);
    } else if (abiertas.length && abiertas[abiertas.length - 1].nivel === p.nivel) { const n = abiertas.pop(); n.sale = i; n.valor = c.valor === undefined ? null : c.valor; }
  });
  if (!recursivas.size || nodos.length > 90) return null;
  // De los argumentos, solo los que cambian de una llamada a otra: el vector y la n se dan por sabidos.
  for (const f of new Set(nodos.map(n => n.f))) {
    const suyos = nodos.filter(n => n.f === f), cambian = suyos[0].args.map((_, k) => new Set(suyos.map(n => (n.args[k] || [])[1])).size > 1);
    const dice = n => n.args.filter((a, k) => cambian[k] && a[1] !== undefined && !(sinDecir(a[1]) && n.rama !== undefined)).map(a => a[1]).join(','), van = new Map();
    for (const n of suyos) if (n.rama !== undefined) van.set(n.padre, [...van.get(n.padre) || [], dice(n)]);
    // Si con lo que reciben no se distinguen unas de otras, sigue() y sigue(), se distinguen por lo que elige cada una: la x de «for x in …».
    const iguales = [...van.values()].some(v => new Set(v).size < v.length), solas = suyos.every(n => n.rama === undefined || !dice(n));
    if (van.size && (solas || iguales)) nodos.dice = (solas ? 'cada una, con su ' : 'en cada flecha, su ') + suyos.find(n => n.rama !== undefined).por.join(',');
    for (const n of suyos) {
      const pone = recursivas.size === 1 && recursivas.has(f) ? '' : f.split('.').pop() + ' ';
      n.texto = pone + (solas && n.rama !== undefined ? n.rama : dice(n)) || f;
      if (solas || !iguales) delete n.rama;
    }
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
// Si el programa solo tiene números sueltos, o casi, su dibujo es la tabla que se haría a mano: una fila por vuelta del bucle.
let TABLA = null;
function tablaDeVueltas() {                  // si hay funciones, la del bucle que mueve más variables: el de main o el de dentro de una
  const niveles = [...new Set(PASOS.map(p => p.nivel))].sort((a, b) => a - b).slice(0, 12), tablas = niveles.map(tablaDelNivel).filter(Boolean);
  return tablas.reduce((a, b) => !a || b.nombres.length > a.nombres.length || b.nombres.length === a.nombres.length && b.filas.length > a.filas.length ? b : a, null);
}
function tablaDelNivel(nivel) {
  const sigue = ([l, si]) => si || !/^\s*(?:\}\s*)?while\b/.test(T.codigo[l - 1] || '');      // cuando la condición del while ya no se cumple, no empieza otra vuelta
  const veces = new Map(), suelta = v => v !== NADA && (esSimple(v) || Array.isArray(v) && v.length < 5 && v.every(esSimple));
  // La línea que corre en todas las vueltas: la primera de las que más se repiten, aunque sea un if o solo escriba.
  T.pasos.forEach((p, i) => {
    if ((p.nivel || 0) !== nivel) return;
    const hace = p.tras && (p.salida > (i ? T.pasos[i - 1].salida : 0) || Object.entries(p.cambia || {}).some(([n, v]) => suelta(v) && !(p.vuelven || []).includes(n)));
    for (const l of new Set([...hace ? [p.tras] : [], ...(p.si || []).filter(sigue).map(x => x[0])])) veces.set(l, (veces.get(l) || 0) + 1);
  });
  const linea = [...veces].sort((a, b) => b[1] - a[1] || a[0] - b[0])[0];
  if (!linea || linea[1] < 2 || linea[1] <= PASOS.filter(p => p.nivel === nivel && p.llamada && p.llamada.tipo === 'entra').length) return null;      // se repite porque se la llama muchas veces, no por un bucle
  const empieza = p => p.nivel === nivel && (p.tras === linea[0] || (T.pasos[p.i].si || []).some(x => x[0] === linea[0] && sigue(x)));
  // De cada vuelta, el último momento en que se ven todas sus variables: las que nacen dentro del bucle desaparecen al acabar.
  const filas = [], cuantas = p => Object.values(p.vars).filter(suelta).length, nombres = [];
  for (const p of PASOS) {
    const u = filas.length - 1;
    if (empieza(p) || p.salta && u >= 0 && p.nivel === nivel && p.aqui <= linea[0]) filas.push(p);
    else if (u >= 0 && p.nivel === filas[u].nivel && !p.fin && cuantas(p) >= cuantas(filas[u])) filas[u] = filas[u].salta ? {...p, salta: filas[u].salta} : p;
  }
  if (filas.length > 2 && !filas[filas.length - 1].salta && cuantas(filas[filas.length - 1]) < Math.min(...filas.slice(0, -1).map(cuantas))) filas.pop();      // la última vez que se mira el while, y ya no se entra
  for (const p of filas) for (const [n, v] of Object.entries(p.vars)) if (suelta(v) && !nombres.includes(n)) nombres.push(n);
  const cambian = nombres.filter(n => new Set(filas.map(p => JSON.stringify(p.vars[n]))).size > 1), antes = PASOS[PASOS.find(empieza).i - 1];
  const antesDe = antes && antes.nivel === nivel && cambian.every(n => n in antes.vars && suelta(antes.vars[n]));      // cómo estaba todo al empezar
  if (antesDe) filas.unshift(antes);
  return cambian.length ? {filas, nombres: cambian, desde: antesDe ? 0 : 1, empieza, nivel} : null;
}
/** La vuelta en la que está el paso i, si aún no ha acabado. */
function vueltaEnCurso(i) {
  const {filas, empieza, nivel} = TABLA, ya = filas.filter(p => p.i <= i).length, van = PASOS.slice(ya ? filas[ya - 1].i + 1 : 0, i + 1);
  return ya < filas.length && van.some(empieza) ? van.reverse().find(p => p.nivel === nivel && !(p.llamada && p.llamada.tipo === 'entra')) || null : null;      // si se está dentro de otra función, como estaba al llamarla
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
  const rueda = ['lista', 'cola', 'prioridad', 'texto', 'mapa'].includes(p.tipo) ? document.createElement('div') : null;       // una larga se puede quedar en unas filas (ver encaja)
  if (rueda) { rueda.className = 'vrueda'; rueda.appendChild(lienzo); }
  w.appendChild(rueda || lienzo);
  lienzos.set(p.nombre, {tipo: p.tipo, el: lienzo, L: d.html ? null : new Lienzo(lienzo), alto: 0, caja: w, rueda});
  return w;
}
function elige(nombre, id) {
  const inf = info(nombre);
  if (id === (inf.vista || '')) delete ELEGIDAS[nombre]; else ELEGIDAS[nombre] = id;
  miraAnchos();
  ir(cur);
  if (AVISOS.alElegir) AVISOS.alElegir(nombre, id);
}
/** Todo lo que un dibujo puede necesitar saber del paso, además del valor que pinta. */
function contexto(p, q, W) {
  AHORA = p;
  const prev = p.i ? PASOS[p.i - 1] : null, {nombre} = q, seVeia = !q.interno && prev && nombre in prev.vars && !p.sinCambio.has(nombre) && vistaDe(nombre, prev.vars[nombre], prev) === q.tipo;
  const antes = seVeia ? loQuePinta(q.tipo, nombre, prev.vars[nombre], prev) || prev.vars[nombre] : undefined, hl = q.interno ? {} : Marcas.de(q, p, antes, DIBUJOS.get(q.tipo), PASOS, infoEn);
  return {W, H: (globalThis.innerHeight || 650) - 250, celda: q.celda, hl, antes, info: infoEn(q.nombre, p), nombre: q.nombre, vars: p.vars, nodos: p.nodos, prev, paso: p, marca: PASOS[hl.de] || p, pasos: PASOS, N, infoDe: info, letras: T.letras, giros: T.giros};
}
// De los dibujos que van a todo lo ancho, dos que quepan en una fila van juntos, y así se ven a la vez: el laberinto y sus distancias, el grafo y su recursión.
// Se decide con la ejecución entera, para que ninguno cambie de sitio a mitad.
let ANCHOS = new Map(), LLENO = 0, PAREJAS = {W: 0};      // nombre → {q: su panel, ctx, veces: en cuántos pasos está, con: y en cuántos a la vez que cada uno de los otros}; el paso en el que hay más
const TITULO = 240;                          // para que quepan su nombre y con qué dibujo se ve
const vaEntero = q => q.ancho || !!DIBUJOS.get(q.tipo).entero;
function apuntaAnchos(van, p) {
  const suyos = van.filter(vaEntero);
  for (const q of suyos) {
    const d = DIBUJOS.get(q.tipo), m = ANCHOS.get(q.nombre) || {q, ctx: {nombre: q.nombre, info: infoEn(q.nombre, p), infoDe: info, pasos: PASOS, N, letras: T.letras, giros: T.giros}, van: [], veces: 0, con: new Map()};
    ANCHOS.set(q.nombre, m); m.veces++;
    if (d.pide && m.q.tipo === q.tipo && m.visto !== (q.crudo ?? q.valor)) { m.visto = q.crudo ?? q.valor; m.van.push([q.valor, p]); }      // si en ese paso se ve con otro dibujo, lo que lleva no es para este
    for (const o of suyos) if (o !== q) m.con.set(o.nombre, (m.con.get(o.nombre) || 0) + 1);
  }
  if (suyos.length > LLENO.n) LLENO = {n: suyos.length, i: p.i};
}
function miraAnchos() {                      // en cuántos pasos no hay ninguna estructura
  ANCHOS = new Map(); LLENO = {n: -1, i: 0}; PAREJAS = {W: 0};
  return PASOS.filter(p => { const van = paneles(p); apuntaAnchos(van, p); return !van.length; }).length;
}
/** nombre → la fila que comparte: {de: los dos, en su orden, columnas: cuánto se lleva cada uno, celda: lo que miden las casillas, si son rejillas}. */
function parejas(W) {
  if (PAREJAS.W === W) return PAREJAS.de;
  const de = new Map(), hay = todos(LLENO.i, W).filter(vaEntero), suyo = q => ANCHOS.get(q.nombre) || {q, veces: PASOS.length, con: null};
  const pide = q => { const d = DIBUJOS.get(q.tipo), m = suyo(q); return Math.max(TITULO, 16 + (q.ancho || !d.pide || m.q.tipo !== q.tipo ? Infinity : intenta(() => d.pide(m, W - 16)) ?? Infinity)); }, piden = new Map(hay.map(q => [q, pide(q)]));
  const seVen = (a, b) => (a.con ? a.con.get(b.q.nombre) || (b.con ? 0 : a.veces) : b.veces) >= .5 * Math.max(a.con ? a.veces : 0, b.con ? b.veces : 0);      // las llamadas están siempre
  hay.forEach((q, i) => {
    const otro = !de.has(q.nombre) && hay.slice(i + 1).find(o => !de.has(o.nombre) && piden.get(q) + piden.get(o) + 8 <= W && seVen(suyo(q), suyo(o)));
    if (!otro) return;
    const a = piden.get(q), b = piden.get(otro), igual = Math.max(a, b) <= (W - 8) / 2, fila = {de: [q.nombre, otro.nombre], columnas: igual ? '1fr 1fr' : Math.round(a) + 'fr ' + Math.round(b) + 'fr', igual};
    de.set(q.nombre, fila); de.set(otro.nombre, fila);
  });
  const rejas = hay.filter(q => suyo(q).celda && (de.get(q.nombre) || {}).igual), celda = Math.max(0, ...rejas.map(q => suyo(q).celda));      // iguales en todas, si caben
  if (rejas.every(q => 16 + DIBUJOS.get(q.tipo).pide({...suyo(q), celda}) <= (W - 8) / 2)) for (const q of rejas) de.get(q.nombre).celda = celda;
  PAREJAS = {W, de, piden: new Map([...piden].map(([q, x]) => [q.nombre, x]))};
  return de;
}
/** Que un fallo al pintar una parte no deje sin ver las demás. Se queja en la consola, y ahí lo ven las pruebas. */
function intenta(f, siFalla) { try { return f(); } catch (e) { console.error(e + '\n' + (e && e.stack || '')); return siFalla && siFalla(); } }      // en Firefox, la pila no dice qué ha pasado

function pintaPaneles(p, prev, lista) {
  const der = $('right'), W = der.offsetWidth - 17, filas = parejas(W), enteros = lista.filter(vaEntero), medios = lista.filter(q => !vaEntero(q));      // sin contar la barra de desplazamiento, que va y viene
  // Si hay parejas y otro se queda solo, comparte fila con lo pequeño.
  const solo = filas.size && medios.length ? enteros.filter(q => !filas.has(q.nombre)).pop() : null, cabe = !!solo && PAREJAS.piden.get(solo.nombre) <= (W - 8) / 2;
  if (cabe) medios.unshift(...enteros.splice(enteros.indexOf(solo), 1));
  const clave = lista.map(q => q.nombre + ':' + q.tipo + ':' + q.titulo + ':' + (filas.has(q.nombre) ? filas.get(q.nombre).columnas : cabe && q === solo)).join('|');
  if (clave !== claveAnterior) {
    claveAnterior = clave;
    der.replaceChildren(); lienzos.clear();
    const hechas = new Set();
    for (const q of enteros) {
      const f = filas.get(q.nombre);
      if (!f) der.appendChild(caja(q, DIBUJOS.get(q.tipo)));
      else if (!hechas.has(f)) {
        const dos = document.createElement('div');
        dos.className = 'juntas'; dos.style.gridTemplateColumns = f.columnas.replace(/\S+/g, 'minmax(0,$&)');
        for (const n of f.de) { const o = enteros.find(x => x.nombre === n); dos.appendChild(o ? caja(o, DIBUJOS.get(o.tipo)) : document.createElement('div')); }      // si aún no ha nacido, se le guarda el sitio
        der.appendChild(dos); hechas.add(f);
      }
    }
    if (medios.length) {
      const g = document.createElement('div');
      g.id = 'secondary-grid'; g.classList.toggle('uno', medios.length === 1); g.classList.toggle('dos', cabe);
      for (const q of medios) g.appendChild(caja(q, DIBUJOS.get(q.tipo)));
      der.appendChild(g);
    }
    if (!lista.length) der.innerHTML = '<div class="nodata">' + esc(!HAY_PANELES && PASOS.some(q => Object.keys(q.vars).length) ? 'Aquí no hay ninguna estructura que dibujar: lo que vale cada variable está junto a su línea.' : !HAY_PANELES && AVISOS.vacio || 'En este paso todavía no hay nada que dibujar.') + '</div>';
  }
  for (const q of lista) {
    const z = lienzos.get(q.nombre), aviso = z.caja.querySelector('.sindibujo');
    if (aviso) { aviso.remove(); z.el.style.display = ''; }
    q.celda = (filas.get(q.nombre) || {}).celda;
    intenta(() => pintaPanel(p, q, z), () => enTexto(q, z));
  }
  intenta(() => encaja(der, lista.map(q => lienzos.get(q.nombre)).filter(z => z.rueda)));
}
/** Si no cabe todo, las listas largas se quedan en unas filas, con la que señala el programa siempre a la vista. */
let encajadas = '';
function encaja(der, listas) {
  const como = [claveAnterior, der.clientHeight, ...listas.map(z => z.alto)].join();
  if (como !== encajadas) {
    encajadas = como;
    const H = der.clientHeight, limita = tope => { for (const z of listas) z.rueda.style.maxHeight = z.alto > tope * 1.15 ? tope + 'px' : ''; };
    for (const parte of [Infinity, .85, .75, .65, .55, .45]) {       // lo más altas que se pueda sin que haya que bajar para verlo todo
      limita(Math.max(250, Math.round(H * parte)));
      if (der.scrollHeight <= H + 4) break;
    }
  }
  for (const {rueda, L} of listas) {
    const van = L.focos.some(f => f.va) ? L.focos.filter(f => f.va) : L.focos, alto = rueda.clientHeight;
    if (!rueda.style.maxHeight || !van.length) continue;
    const de = Math.min(...van.map(f => f.de)) - 20, a = Math.max(...van.map(f => f.a)) + 24;       // con su índice encima y su nombre debajo
    if (de < rueda.scrollTop || a > rueda.scrollTop + alto) rueda.scrollTop = a - de > alto ? de : (de + a - alto) / 2;
  }
}
function pintaPanel(p, q, z) {
  const d = DIBUJOS.get(q.tipo), W = z.el.clientWidth || 400, inf = info(q.nombre);
  z.caja.querySelector('.vtam').textContent = q.tam || '';
  const s = z.caja.querySelector('.vcomo');
  if (s && document.activeElement !== s) {
    s.innerHTML = q.opciones ? q.opciones.map(([id, n]) => '<option value="' + id + '"' + (id === q.tipo ? ' selected' : '') + '>' + n + '</option>').join('') : [...new Set([...opcionesDe(q.nombre, q.crudo, p), d])].map(o => '<option value="' + o.id + '"' + (o.id === q.tipo ? ' selected' : '') + '>' + esc(o.nombre) + '</option>').join('') + '<option value="oculta">No mostrar</option>';
    s.classList.toggle('mano', q.nombre in ELEGIDAS);
  }
  const ctx = contexto(p, q, W);
  if (d.html) return void d.pinta(z.el, q.valor, ctx);
  z.alto = Math.max(z.alto, Math.round(d.alto(q.valor, W, inf, ctx)));        // crece, pero no da saltos al volver atrás
  z.el.style.height = z.alto + 'px';
  z.L.empezar(W, z.alto);
  d.pinta(z.L, q.valor, ctx);
  z.L.terminar();
}
/** Un dibujo que falla se cambia por su valor escrito: menos vistoso, pero se puede seguir. */
function enTexto(q, z) {
  z.el.style.display = 'none';
  const t = document.createElement('pre');
  t.className = 'sindibujo'; t.textContent = q.nombre.startsWith('__') ? 'Este dibujo ha fallado.' : corta(JSON.stringify(q.valor), 2000);
  z.caja.appendChild(t);
}

// ── Salida del programa y rótulo del paso ─────────────────────────────────────
function pintaSalida(p, prev) {
  const caja = $('outwrap'), pre = $('outtext');
  if (!pre) return;
  const S = T.salida || '', n = Math.min(S.length, p.salida), a = prev ? Math.min(n, prev.salida) : 0, juez = T.juez, mal = p.fin && (p.error || juez && juez.mal && 'Al juez no le vale: ' + juez.mal);
  caja.classList.toggle('fin', p.fin && !mal); caja.classList.toggle('finerr', !!mal);
  let h = '', i = 0;
  const suyo = hasta => { h += i < a ? '<span class="oold">' + esc(S.slice(i, Math.min(a, hasta))) + '</span>' : ''; h += hasta > a ? '<span class="onew">' + esc(S.slice(Math.max(i, a), hasta)) + '</span>' : ''; i = hasta; };
  for (const [o, dice] of (juez && juez.dice) || []) if (o <= n) { suyo(o); h += '<span class="ojuez">' + esc(dice.replace(/^(?=.)/gm, '← ')) + '</span>'; }      // un problema interactivo: lo que le contestan
  suyo(n);
  if (!n && !h.includes('ojuez')) h = mal ? '' : '<span class="oph">' + (p.fin ? '(el programa no ha escrito nada)' : '(sin salida todavía)') + '</span>';
  if (mal) h += (n > 0 && !S.slice(0, n).endsWith('\n') ? '\n' : '') + '<span class="oerr">✖ ' + esc(mal) + '</span>';
  pre.innerHTML = h; pre.scrollTop = pre.scrollHeight;
}
/** Cómo se llama en la traza lo que el código llama `n` en el paso `p`. `antes`: cómo estaba todo. */
function enTraza(n, p, antes) {
  const dicho = Cuentas.enLlamada(p.son, n);
  if (dicho !== undefined) return dicho;
  if (n in antes.vars) return n;
  for (const de of ['this.', 'self.']) { const suyo = Cuentas.enLlamada(p.son, de + n); if (suyo in antes.vars) return suyo; }
  const van = Object.keys(antes.vars).filter(x => (info(x).alias || []).includes(n));
  return van.length === 1 ? van[0] : n;
}
/** Cómo estaba todo cuando corrió lo que cuenta el paso `p`, y cómo se llama ahí cada cosa: [antes, alias]. Al entrar en una función, lo último que corrió fue de la que llama. */
function alCorrer(p) {
  const antes = p.llama >= 0 ? PASOS[p.llama] : p.previo >= 0 ? justoAntes(p) : null;
  return antes ? [antes, n => enTraza(n, p.llama >= 0 ? antes : p, antes)] : null;
}
/** La línea `l`, con lo que valía cada cosa antes del paso `p` (ver lupa.js). null si no hay cuentas que enseñar. `si`: lo que decidió, si es un if. */
function miraLinea(p, l, si) {
  const [antes, alias] = l && alCorrer(p) || [];
  if (!antes) return null;
  const cambian = Object.keys(T.pasos[p.i].cambia || {}), cambia = n => !!T.pasos[p.i].nodos || cambian.some(k => [n, alias(n)].includes(k.replace(/\[\]$/, '')) || k.endsWith('.' + n) || k.startsWith(n + '.'));
  let enBits = false;                          // lo que queda se escribe en binario si en la cuenta había algo así
  const breve = (v, t, queda) => {
    if (info(alias(t)).bits && Number.isInteger(v) && v >= 0 && (enBits || !queda)) { enBits = true; return v.toString(2) + '₂'; }
    return Valores.breve(v, {py: p.py, nodos: antes.nodos, vars: antes.vars, numero}, 14);
  };
  return Lupa.mira(T.codigo[l - 1] || '', antes, p, {py: p.py, alias, breve, cambia, si, empieza: (T.pasos[p.i].vueltas || []).some(v => v[0] === l)});
}
/** La que acaba de correr. Si en ella hay varios if, lo que se sabe es del primero. */
const lupa = p => p.llamada || p.fin || p.salta ? null : miraLinea(p, p.tras, ((T.pasos[p.i].si || []).find(x => x[0] === p.tras) || [])[1]);
/** Con qué números ha decidido la línea `l` en el paso `i`: «5 + 2 < 9». */
function decision(l, i) {
  const q = miraLinea(PASOS[i], l, null);
  return q ? Lupa.seguido(q.trozos) : '';
}
/** Una línea del programa y, si `l` trae sus cuentas, lo que valía cada cosa justo debajo. `delante`: lo que va antes del código. */
function conCuentas(delante, linea, l) {
  const codigo = Lupa.sinComentario(T.codigo[linea - 1] || '', T.lenguaje !== 'cpp').trimEnd();
  return '<div><span class="delante">' + esc(delante) + '</span>' + esc(codigo.trim() || '—') + '</div>' + (l ? '<div class="lupa"><span>' + ' '.repeat(delante.length) + Lupa.escribe(l.trozos, codigo.length - codigo.trimStart().length, esc, (t, c) => '<b class="' + c + '">' + t + '</b>') + '</span>' +
    (l.fin ? '<b>' + esc(l.fin) + '</b>' : '') + '</div>' : '');
}
function pintaRotulo(p) {
  const b = $('badge');
  if (!b || OCUPADO) return;                 // ahí se está preguntando algo
  b.className = p.fin ? p.error ? 'berr' : 'bfin' : '';
  const paso = 'Paso ' + (p.i + 1);
  b.innerHTML = p.fin ? '<div>' + esc('Fin del programa' + (p.error ? ': ' + p.error : '') + (EXAMEN && EXAMEN.total ? '. Has acertado ' + EXAMEN.bien + ' de ' + EXAMEN.total : '')) + '</div>'
    : p.salta ? conCuentas(paso + ' → ', p.aqui) + '<div class="lupa"><b>' + esc('⋯ ' + Valores.cuantas(p.salta) + ' más, de golpe') + '</b></div>'
    : p.llamada ? '<div>' + esc(paso + (p.llamada.tipo === 'sale' ? ' ↩ ' : ' → llamada ') + seLee(p.llamada)) + '</div>'
    : conCuentas(paso + ' → ', p.aqui, intenta(() => lupa(p)));
}

// ── Moverse por la traza ──────────────────────────────────────────────────────
/** Los paneles de un paso: los de las variables y, delante, los que no salen de ninguna. */
function todos(i, W) {
  let lista = paneles(PASOS[i]);
  const aparte = new Set(lista.map(q => info(q.nombre).aristas_en)), r = estadoRango(i), propio = {fijo: true, interno: true};
  lista = [...lista.filter(q => !aparte.has(q.nombre)), ...lista.filter(q => aparte.has(q.nombre))];      // las aristas de un grafo, detrás: ya se ven en él
  if (TABLA && (!lista.length || HAY_PANELES)) lista.push({nombre: '__vueltas', titulo: 'Vuelta a vuelta', tipo: 'vueltas', valor: {...TABLA, cur: i, ahora: vueltaEnCurso(i)}, ancho: TABLA.nombres.length > 4, ...propio});
  if (HAY_LLAMADAS) {
    const tipo = ARBOL && ELEGIDAS.__llamadas !== 'llamadas' && DIBUJOS.get('recursion').cabe(ARBOL, W) ? 'recursion' : 'llamadas';
    const entero = q => DIBUJOS.get(q.tipo).entero || q.tipo === 'vueltas' || info(q.nombre).recuerda, suyo = lista.findIndex(q => entero(q) && (info(q.nombre).llaman || []).length);
    const tras = (suyo < 0 ? lista.findIndex(entero) : suyo) + 1;               // detrás del grafo, el árbol o el tablero que recorren
    lista.splice(tras, 0, {nombre: '__llamadas', titulo: 'Llamadas', tam: tipo === 'recursion' ? ARBOL.dice : '', tipo, valor: tipo === 'recursion' ? {nodos: ARBOL, cur: i} : estadoLlamadas(i), opciones: ARBOL ? [['llamadas', 'Lista'], ['recursion', 'Árbol']] : null, ...propio});
  }
  if (r) lista.unshift({nombre: '__rango', titulo: 'Rango de búsqueda: ' + (r.cfg.salto ? [r.cfg.lo, r.cfg.salto] : [r.cfg.lo, r.cfg.hi, ...r.cfg.mid]).join(', '), tipo: 'rango', valor: r, ...propio});
  return lista;
}
function ir(i, animado) {
  if (!PASOS.length) return;
  const estaba = cur;
  cur = Math.max(0, Math.min(PASOS.length - 1, i));
  if (cur !== estaba) { DUDA = null; OCUPADO = false; }
  $('app').classList.toggle('examen', !!EXAMEN); $('app').classList.toggle('dudando', !!DUDA);
  ANIMAR = !!animado && !matchMedia('(prefers-reduced-motion: reduce)').matches;
  const p = PASOS[cur], prev = cur ? PASOS[cur - 1] : null, lista = todos(cur, $('right').clientWidth), mirada = DUDA ? {...p, aqui: DUDA.linea, linea: DUDA.linea, fin: false} : p;
  for (const pinta of [() => pintaRotulo(p), () => pintaSalida(p, prev), () => marcaLinea(mirada), () => pintaVariables(p, prev), () => pintaPaneles(p, prev, lista), () => pintaValores(p)]) intenta(pinta);
  const s = $('slider');
  if (s) { s.max = PASOS.length - 1; s.value = cur; $('counter').textContent = (cur + 1) + ' / ' + PASOS.length; $('bout').disabled = p.nivel === 0; }
  ANIMAR = false;
  if (AVISOS.alPintar) AVISOS.alPintar(mirada, cur, PASOS.length);
}
/** Un paso adelante. Si antes hay algo que preguntar, se queda donde está y lo pregunta; y si ya lo estaba preguntando, sigue sin respuesta. */
function avanza() {
  const q = EXAMEN && !DUDA && !(cur >= PASOS.length - 1) && EXAMEN.antesDe(cur + 1);
  if (q) return pregunta(q);
  if (DUDA) EXAMEN.pasa(DUDA);
  ir(cur + 1, true);
}
function para() { tocando = false; clearTimeout(reloj); reloj = null; if ($('bplay')) $('bplay').textContent = '▶'; }
function toca() {
  const espera = () => { reloj = setTimeout(() => { if (cur >= PASOS.length - 1) return para(); avanza(); if (tocando) espera(); }, (cur < LEIDO ? 150 : 600) / velocidad); };
  tocando = true; $('bplay').textContent = '⏸'; clearTimeout(reloj); espera();
}
function sobre() { para(); if (!PASOS.length) return; const d = PASOS[cur].nivel; let j = cur + 1; while (j < PASOS.length - 1 && PASOS[j].nivel > d) j++; ir(j, true); }
function fuera() { para(); const d = PASOS.length && PASOS[cur].nivel; if (!d) return; let j = cur + 1; while (j < PASOS.length - 1 && PASOS[j].nivel >= d) j++; ir(j, true); }
function ocultaCodigo() {
  const izq = $('left'), b = $('btoggle'), oculto = izq.hidden;
  izq.hidden = !oculto; $('main').classList.toggle('sin-codigo', !oculto);
  b.textContent = oculto ? '⟨ Ocultar código' : '⟩ Ver código';
  ir(cur);
}

// ── Pregúntame ────────────────────────────────────────────────────────────────
// La animación se para antes de una línea y hay que decir qué va a pasar. Qué se pregunta lo decide preguntas.js; se pregunta donde va el rótulo.
let EXAMEN = null, DUDA = null, OCUPADO = false;                            // OCUPADO: en el rótulo hay una pregunta, o lo que se ha contestado
const examen = () => Preguntas.examen({pasos: T.pasos, estados: PASOS, codigo: T.codigo, py: T.lenguaje !== 'cpp', bits: n => !!info(n).bits,
  mira: (p, l, si) => intenta(() => miraLinea(p, l, si)), ve: (p, n) => { const [antes, alias] = alCorrer(p) || []; return !!antes && Cuentas.busca(antes.vars, alias(n)) !== undefined; }});
function preguntame() {
  const b = $('bpregunta');
  para(); DUDA = null; OCUPADO = false;
  if (!PASOS.length) return;
  if (EXAMEN) EXAMEN = null;
  else {
    EXAMEN = examen();
    const i = EXAMEN.primero();
    if (i < 0) EXAMEN = null;
    else if (cur >= PASOS.length - 1 || cur < i - 2) ir(Math.max(0, i - 2));
    if (i < 0) { ocupa('', '<div>En este programa no hay cuentas ni decisiones por las que preguntar</div>'); return; }
  }
  b.setAttribute('aria-pressed', String(!!EXAMEN));
  ir(cur);
  if (EXAMEN) toca();
}
function ocupa(clase, html) { const b = $('badge'); OCUPADO = true; b.className = clase; b.innerHTML = html; return b; }
function pregunta(q) {
  const numeros = q.vale.every(v => typeof v === 'number'), si = typeof q.vale[0] === 'boolean', opciones = q.tipo === 'si' ? ['Sí', 'No'] : T.lenguaje === 'cpp' ? ['true', 'false'] : ['True', 'False'];
  const dice = {si: '¿Se cumple?', vale: (numeros ? '¿Cuánto va' : '¿Qué va') + (q.vale.length > 1 ? 'n' : '') + ' a valer ' + q.que + '?', saca: '¿Qué sale de ' + q.que + '?', devuelve: '¿Qué va a devolver ' + q.que + '?'}[q.tipo];
  SEGUIA = tocando; para(); DUDA = q;
  const b = ocupa('duda', '<div class="dtexto"><div>' + esc(dice) + '</div><div class="dlinea">' + esc(Lupa.sinComentario(T.codigo[q.linea - 1] || '', q.py).trim()) + '</div></div><form>' +
    (si ? opciones.map((t, k) => '<button type="button" value="' + (k ? 'no' : 'si') + '">' + t + '</button>').join('') : '<input autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="' + esc(dice) + '"><button>Comprobar</button>') + '<button type="button" value="nose">No lo sé</button></form>');
  ir(cur);
  const f = b.querySelector('form'), caja = f.querySelector('input');
  f.onsubmit = e => { e.preventDefault(); if (caja && caja.value.trim()) contesta(caja.value); };
  f.onclick = e => { const v = e.target.value; if (e.target.type === 'button') contesta(v === 'nose' ? '' : v === 'si'); };
  (caja || f.querySelector('button')).focus({preventScroll: true});
}
function contesta(r) {
  const q = DUDA, bien = EXAMEN.contesta(q, r), si = q.tipo === 'si', sigue = SEGUIA;
  const era = q.vale.map(v => si ? v ? 'Sí se cumple' : 'No se cumple' : typeof v === 'string' ? "'" + v + "'" : valorSuelto(v) + (q.bits ? ' (' + v.toString(2) + '₂)' : '')).join(', ');
  ir(cur + 1, true);
  const p = PASOS[cur], l = q.tipo === 'saca' || q.tipo === 'devuelve' ? null : intenta(() => miraLinea(p, q.linea, si ? q.vale[0] : ((T.pasos[cur].si || []).find(x => x[0] === q.linea) || [])[1]));
  const b = ocupa(bien ? 'bien' : r === '' ? 'dicho' : 'fallo', '<div class="dtexto">' + conCuentas((bien ? '✓ ' : r === '' ? '' : '✗ ') + (bien || si ? '' : 'Era ') + era + '   ', q.linea, l) + '</div><button type="button">Seguir</button>').querySelector('button');
  b.onclick = () => { if (p.fin) { OCUPADO = false; ir(cur); } else if (sigue) toca(); else { para(); avanza(); } };
  b.focus({preventScroll: true});
}

/** Conecta los controles de la página. `avisos`: {alPintar(paso,i,total), alElegir(variable,vista), vacio}. */
function montar(avisos) {
  AVISOS = avisos || {};
  $('bprev').onclick = () => { para(); ir(cur - 1, true); };
  $('bnext').onclick = () => { para(); avanza(); };
  $('bpregunta').onclick = preguntame;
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
    if (DUDA && typeof DUDA.vale[0] === 'boolean' && /^[svtnf]$/i.test(e.key) && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); return contesta(/[svt]/i.test(e.key)); }
    if (e.key === 'ArrowRight') { e.preventDefault(); if (e.shiftKey) sobre(); else { para(); avanza(); } }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); para(); ir(cur - 1, true); }
  });
  let espera;
  addEventListener('resize', () => { clearTimeout(espera); espera = setTimeout(() => { LETRA = 0; ir(cur); }, 120); });
}
function prepara(traza, elegidas) {
  T = traza; INFO = traza.variables || {}; CON_CODIGO = Object.values(INFO).some(d => d.indices); ELEGIDAS = elegidas || {}; PASOS = expandir(traza); listasDeNodos(traza);
  Cuentas.conFijas(traza.constantes); MONTADAS = new Map();
  Marcas.alCargar(); claveAnterior = null; LINEAS = null;
  N = Math.max(0, ...PASOS.flatMap(p => [p.vars.n, p.vars.N]).filter(esEntero));      // int g[100]: cuánto se usa de verdad
  for (const d of DIBUJOS.values()) if (d.alCargar) d.alCargar(PASOS);
}
/** Hasta qué paso se está leyendo la entrada: al reproducir, eso pasa deprisa. Si se va leyendo mientras se calcula, 0. */
function lectura() {
  const lee = T.codigo.map(l => /\b(?:cin|scanf|getline|getchar|input|read\w*|stdin)\b/.test(l));
  let i = PASOS.length - 1;
  while (i > 0 && !lee[PASOS[i].tras - 1]) i--;
  return i < .6 * PASOS.length ? i : 0;
}
/** Lo que solo se sabe mirando la traza entera: si hay una búsqueda binaria, recursión o un bucle de números sueltos. */
function mira() {
  const nada = () => null;                  // si algo de esto falla, se sigue sin ello
  HAY_LLAMADAS = PASOS.some(p => p.llamada);
  if (HAY_LLAMADAS) intenta(nombraNodos, nada);
  LEIDO = lectura();
  RANGO = intenta(configuraRango, () => []); ARBOL = HAY_LLAMADAS ? intenta(arbolDeLlamadas, nada) : null;
  const sin = miraAnchos();
  HAY_PANELES = sin < PASOS.length; TABLA = ARBOL || sin < .4 * PASOS.length ? null : intenta(tablaDeVueltas, nada);
  const hondo = Math.max(0, ...PASOS.map(p => p.nivel));
  FILAS_LLAMADAS = Math.min(4, PASOS.filter(p => p.llamada && p.llamada.tipo === 'sale').length) + Math.min(4, hondo) + (hondo > 4 ? 1 : 0);
}
/** Carga una traza. `donde`: 'inicio' (por defecto), 'final' o un número de paso. */
function cargar(traza, donde, elegidas) {
  para();
  EXAMEN = DUDA = null; OCUPADO = false; $('bpregunta').setAttribute('aria-pressed', 'false');
  prepara(traza, elegidas);
  mira();
  pintaCodigo();
  ir(donde === 'final' ? PASOS.length - 1 : esEntero(donde) ? donde : 0);
}
/** Dibujo con el que se ve cada estructura de la traza: lo que se guarda en una contribución. */
function vistas() {
  const res = {};
  for (const p of PASOS) for (const [n, v] of Object.entries(p.vars)) { const t = vistaDe(n, v, p); if (t && !(n in res && Array.isArray(v) && !v.length)) res[n] = t; }
  return res;
}

// Para las pruebas: qué paneles y qué resaltados tiene un paso, sin pintar nada (ver tests/visor.js).
const examina = (i, W) => todos(i, W).map(q => ({...q, ctx: contexto(PASOS[i], q, W)}));

/** Lo que se lee junto a cada línea en el paso `i`: {línea: texto}. Para las pruebas. */
function valores(i, hueco = 60, conNumeros = false) {
  const ev = Valores.apunta(T, PASOS, info, numero);
  return Object.fromEntries([...ev].map(([l, e]) => [l, Valores.texto(Valores.html(e, i, hueco, T.codigo[l - 1] || '', conNumeros && (e => decision(l, e.i))))]).filter(x => x[1]));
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
  for (const p of PASOS) if (n in p.vars) for (const d of opcionesDe(n, p.vars[n], p)) res.add(d.id);
  return [...res, 'oculta'];
}

/** La miniatura de un programa que solo tiene números: su árbol de llamadas o unas vueltas de su bucle. */
function sinEstructuras(L, svg, W) {
  const arbol = arbolDeLlamadas(), tabla = tablaDeVueltas(), d = DIBUJOS.get('recursion'), mide = H => { svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); L.empezar(W, H); };
  if (arbol && d.cabe(arbol, W)) {
    const v = {nodos: arbol, cur: PASOS.length - 1};
    mide(Math.ceil(d.alto(v, W, {}, {}))); d.pinta(L, v, {hl: {}, info: {}, W});
  } else if (tabla) {
    const cols = tabla.nombres.slice(0, 5), filas = tabla.filas.slice(0, 6), w = Math.min(96, (W - 16) / cols.length), x0 = (W - w * cols.length) / 2;
    mide(30 + 26 * filas.length);
    cols.forEach((n, c) => {
      L.texto('c' + c, x0 + (c + .5) * w, 18, corta(n, Math.floor(w / 8)), GRIS, {'font-size': 14});
      filas.forEach((p, f) => { const v = p.vars[n], nuevo = f && !igual(filas[f - 1].vars[n], v); L.texto('v' + f + '-' + c, x0 + (c + .5) * w, 44 + 26 * f, v === undefined ? '' : corta(texto(v), Math.floor(w / 9)), nuevo ? RC.updated : '#d4d4d4', {'font-size': 15, 'font-weight': nuevo ? 700 : 400}); });
    });
  } else return null;
  L.terminar();
  return true;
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
  } else mejor = sinEstructuras(new Lienzo(svg), svg, W);
  [T, PASOS, INFO, ELEGIDAS, cur, N] = antes;
  return !!mejor;
}

return {dibujo, montar, prepara, mira, cargar, ir, vistas, opciones, miniatura, parar: para, colorea, examina, valores, modoValores, pasoEn,
        examen, lupa: p => { const l = lupa(p); return l && [Lupa.escribe(l.trozos, 0, String, String), l.fin]; }, decision,
        elegidas: () => ({...ELEGIDAS}), cargarElegidas: e => { ELEGIDAS = {...e}; miraAnchos(); ir(cur); }, paso: () => cur, pasos: () => PASOS, dibujos: () => [...DIBUJOS.values()],
        util: {RC, BASE, CELDA, GRIS, ARISTA, esEntero, esSimple, esTupla, igual, esc, corta, listaDeEnteros, tinta, texto, papel, tienePapel, etiqueta, esPonderada, evalua, activos, estrena, justoAntes, rotulador, sitioRotulo, seLee, estrecho, unos}};
})();
