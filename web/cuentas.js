/* cuentas.js — cuánto vale una expresión del programa en un paso: «i - 1», «x - monedas[i]», «c - 'a'».
 *
 * Sirve para marcar la casilla exacta que toca una línea. Entiende cuentas con enteros y letras, casillas,
 * campos y unas pocas funciones (len, min, max…). Si hay algo más, no adivina: devuelve undefined.
 */
const Cuentas = (() => {
'use strict';
const PIEZA = /\s*(?:(\d+)[uUlL]*(?![\w.])|'(\\?.)'|"([^"]*)"|'([^']*)'|([A-Za-z_]\w*)|(\+\+|--|<<|>>|\/\/|->|[-+*\/%&|^~()[\]{}.,]))/y;
const MOLDES = new Set(['int', 'long', 'char', 'size_t', 'll', 'unsigned', 'short']);
const FUNCIONES = {len: v => typeof v === 'string' || Array.isArray(v) ? v.length : undefined, ord: v => v, int: Math.trunc, abs: Math.abs, min: Math.min, max: Math.max};
const METODOS = {size: v => v.length, length: v => v.length, front: v => v[0], back: v => v[v.length - 1], top: (v, tipo) => v[tipo === 'heap' ? 0 : v.length - 1]};      // un heap llega en el orden en que sale
const FUERZA = {'|': 1, '^': 2, '&': 3, '<<': 4, '>>': 4, '+': 5, '-': 5, '*': 6, '/': 6, '//': 6, '%': 6};
const PAREJAS = /^(?:make_pair|make_tuple|pair|tuple|p[il]{2})$/;      // make_pair(i, j): como (i, j) en Python y {i, j} en C++
const enCorto = x => Math.abs(x) < 2 ** 31;                // con más bits, JavaScript no opera bien
const CUENTA = {
  '+': (a, b) => a + b, '-': (a, b) => a - b, '*': (a, b) => a * b,
  '/': (a, b) => b ? Math.trunc(a / b) : undefined, '//': (a, b) => b ? Math.floor(a / b) : undefined,
  '%': (a, b, py) => b ? py ? a - b * Math.floor(a / b) : a % b : undefined,
  '<<': (a, b) => a * 2 ** b, '>>': (a, b) => Math.floor(a / 2 ** b),
  '&': (a, b) => enCorto(a) && enCorto(b) ? a & b : undefined, '|': (a, b) => enCorto(a) && enCorto(b) ? a | b : undefined, '^': (a, b) => enCorto(a) && enCorto(b) ? a ^ b : undefined,
};
/** En una cuenta, una letra vale su código y un booleano, 0 o 1. */
const num = v => typeof v === 'number' ? v : typeof v === 'boolean' ? +v : typeof v === 'string' && v.length === 1 ? v.charCodeAt(0) : undefined;
const esObjeto = v => v !== null && typeof v === 'object';

let FIJAS = new Map();                                     // las constantes del programa: no van en los pasos, porque siempre valen lo mismo
/** Cómo se llama en la traza lo que una llamada conoce como `n`, con lo que `son` dice de ella: si this es bit, this.t es bit.t. undefined si no lo dice. */
function enLlamada(son, n) {
  if (!son || n in son) return son ? son[n] : undefined;
  for (let i = n.lastIndexOf('.'); i > 0; i = n.lastIndexOf('.', i - 1)) if (n.slice(0, i) in son) return son[n.slice(0, i)] + n.slice(i);
}
/** x, si de él solo se ven los campos, x.f y x.c: con ellos se vuelve a montar. */
function montado(vars, n) {
  let x;
  for (const k in vars) if (k.startsWith(n + '.')) {
    const c = k.slice(n.length + 1).split('.'), ultimo = c.pop();
    let y = x = x || {};
    for (const q of c) y = esObjeto(y[q]) ? y[q] : y[q] = {};
    y[ultimo] = vars[k];
  }
  return x;
}
/** `n` puede ser el campo de un objeto que solo se ve por fuera: dentro del método se llama `n`, y en la traza `arbol.n`. Si hay varios objetos con ese campo, `son` dice de cuál es. */
function busca(vars, n, son) {
  const otro = son ? enLlamada(son, n) : undefined;        // en f(b, a), con «void f(int* a, int* b)», la a de dentro es la b de fuera
  if (otro in vars) return vars[otro];
  if (n in vars) return vars[n];
  const i = n.indexOf('[].'), lista = i > 0 && busca(vars, n.slice(0, i), son);      // red[].vista: ese campo de cada uno
  if (i > 0) return Array.isArray(lista) ? lista.map(x => x ? x[n.slice(i + 3)] : undefined) : undefined;
  for (const x of son ? [n, 'this.' + n, 'self.' + n] : []) { const suyo = enLlamada(son, x); if (suyo in vars) return vars[suyo]; }
  const x = montado(vars, n), k = x ? [] : Object.keys(vars).filter(x => x.endsWith('.' + n));
  return x || (k.length === 1 ? vars[k[0]] : FIJAS.get(n));
}
/** Dónde está en `v` la casilla `k` del programa, o -1. Si `v` es un mapa que ha llegado como parejas, donde está esa clave. De una lista enorme solo hay algunas: `v.largo` es lo que mide de verdad y `v.casillas`, cuáles son. */
function sitio(v, k, py) {
  if (v.mapa) return v.findIndex(x => String(x[0]) === String(k));
  if (py && k < 0) k += v.largo || v.length;
  return v.casillas ? v.casillas.indexOf(k) : k >= 0 && k < v.length ? k : -1;
}
/** La clave de un mapa, como está en la traza. La de una pareja es un texto: «(1, 2)» en Python y «[1,2]» en C++. */
const deParejas = k => ['(' + k.map(x => typeof x === 'string' ? "'" + x + "'" : String(x)).join(', ') + ')', JSON.stringify(k)];
const enFila = k => k === null || typeof k !== 'object' || '@' in k ? null : Array.isArray(k) ? k : Object.values(k);      // un struct {f, c}, como una pareja
const clave = (v, k) => { const f = enFila(k); return f ? deParejas(f).find(x => x in v) : k; };
/** Qué vértice es `x`, de los que hay en `claves`: un número, un nombre o, si son casillas, la suya. undefined si no es ninguno. */
const vertice = (claves, x) => { const f = enFila(x); return (f ? deParejas(f) : [String(x)]).find(k => claves.has(k)); };
/** Y cómo se escribe en el programa: «{1,2}». La del trazador de Python ya va como en Python. */
const escribeClave = k => /^\[.*\]$/.test(k) ? '{' + k.slice(1, -1).replace(/"/g, '') + '}' : k;
const esIterador = v => esObjeto(v) && Array.isArray(v['@']);
/** A qué apunta un iterador, {'@': ['v', 2]}: dónde, qué valor hay y, en un mapa, con qué clave. `fin`: es v.end(). */
function apuntado(ref, vars) {
  const [en, k] = ref['@'], c = vars[en];
  if (k === null) return {fin: true, donde: en + '.end()'};
  return {fin: false, donde: en + '[' + k + ']', valor: c === undefined || c === null ? undefined : c[k], clave: esObjeto(c) && !Array.isArray(c) ? k : undefined};
}
function campo(v, k, p) {
  if (esIterador(v)) { const a = apuntado(v, p.vars); if (a.clave !== undefined) return {first: a.clave, second: a.valor}[k]; v = a.valor; }
  if (esObjeto(v) && '@' in v) v = p.nodos && p.nodos[v['@']] && p.nodos[v['@']].c;
  if (!esObjeto(v)) return undefined;
  return Array.isArray(v) ? v[{first: 0, second: 1}[k]] : v[k];
}

/** *it y *p: lo que hay ahí. Un puntero a una variable suelta llega como «→ 7». */
function alOtroLado(v, p) {
  if (esIterador(v)) { const a = apuntado(v, p.vars); return a.clave === undefined ? a.valor : undefined; }
  const t = typeof v === 'string' && v.startsWith('→ ') ? v.slice(2) : '¿?';
  return t === '¿?' || t === 'end()' ? undefined : /^-?\d{1,15}$/.test(t) ? +t : t;
}
/** El texto → una función (paso, ¿es Python?) → valor; null si hay algo que no entiende. */
function lee(texto) {
  const P = [];
  PIEZA.lastIndex = 0;
  while (PIEZA.lastIndex < texto.length) {
    const m = PIEZA.exec(texto);
    if (!m) return null;
    P.push(m[1] !== undefined ? {vale: +m[1]} : m[2] !== undefined ? {vale: m[2]} : m[3] !== undefined || m[4] !== undefined ? {vale: m[3] ?? m[4]} : m[5] !== undefined ? {id: m[5]} : {t: m[6]});
  }
  let i = 0;
  const hay = t => i < P.length && P[i].t === t, pide = t => { if (!hay(t)) throw SyntaxError(texto); i++; };
  function pieza() {
    const q = P[i++];
    if (!q) throw SyntaxError(texto);
    if ('vale' in q) return () => q.vale;
    if (q.t === '(') {
      if (P[i] && MOLDES.has(P[i].id) && P[i + 1] && P[i + 1].t === ')') { i += 2; const f = una(); return (p, py) => num(f(p, py)); }       // (int)x
      const f = cuenta(1);
      if (hay(',')) return junto(')', [f]);
      pide(')');
      return sigue(f, '');
    }
    if (q.t === '{') return junto('}', [cuenta(1)]);
    if (!q.id) throw SyntaxError(texto);
    if (hay('{') || PAREJAS.test(q.id) && hay('(')) { const cierra = P[i++].t === '{' ? '}' : ')'; return junto(cierra, [cuenta(1)]); }
    if (hay('(')) {
      const f = FUNCIONES[q.id], args = [];
      if (!f) throw SyntaxError(texto);
      do { i++; args.push(cuenta(1)); } while (hay(','));
      pide(')');
      return (p, py) => {
        const v = args.map(a => a(p, py));
        if (py && q.id === 'int' && typeof v[0] === 'string') return /^-?\d+$/.test(v[0]) ? +v[0] : undefined;      // int('7') es 7, no el código de la letra
        return f(...q.id === 'len' ? v : v.map(num));
      };
    }
    return sigue(p => busca(p.vars, q.id, p.son), q.id);
  }
  function junto(cierra, partes) {           // (i, j) o {i, j}: una clave de dos cosas
    while (hay(',')) { i++; partes.push(cuenta(1)); }
    pide(cierra);
    return (p, py) => { const v = partes.map(f => f(p, py)); return v.some(x => x === undefined) ? undefined : v; };
  }
  function sigue(f, ruta) {                  // lo que cuelga de un nombre: [k], .campo, ->campo, .size()
    for (;;) {
      const g = f;
      if (hay('[')) {
        i++;
        const uno = cuenta(1), k = hay(',') ? junto(']', [uno]) : uno;      // memo[i, j]
        if (k === uno) pide(']');
        f = (p, py) => { const v = g(p, py), j = k(p, py); return v === undefined || v === null || j === undefined ? undefined : v.mapa ? (v[sitio(v, j)] || [])[1] : Array.isArray(v) ? v[sitio(v, j, py)] : v[py && j < 0 && typeof v === 'string' ? v.length + j : clave(v, j)]; };
        ruta = '';
      } else if (hay('.') || hay('->')) {
        i++;
        const c = P[i++];
        if (!c || !c.id) throw SyntaxError(texto);
        if (c.id === 'at' && hay('(')) {     // v.at(i) es v[i]
          i++;
          const k = cuenta(1);
          pide(')');
          f = (p, py) => { const v = g(p, py), j = k(p, py); return v === undefined || v === null || j === undefined ? undefined : v.mapa ? (v[sitio(v, j)] || [])[1] : Array.isArray(v) ? v[sitio(v, j)] : v[clave(v, j)]; };
        } else if (hay('(')) {
          i++; pide(')');
          const quien = ruta, m = METODOS[c.id];
          if (!m) throw SyntaxError(texto);
          f = (p, py) => { const v = g(p, py); return v ? m(v, p.tipoDe && quien ? p.tipoDe(quien) : '') : undefined; };
        } else {
          const larga = ruta && ruta + '.' + c.id;
          f = (p, py) => { const n = larga && [enLlamada(p.son, larga), larga].find(x => x in p.vars); return n ? p.vars[n] : campo(g(p, py), c.id, p); };
          ruta = larga;
          continue;
        }
        ruta = '';
      } else if (hay('++') || hay('--')) { i++; ruta = ''; }              // x++ vale lo que valía x
      else return f;
    }
  }
  function una() {
    for (const [t, op] of [['-', x => -x], ['+', x => x], ['~', x => ~x], ['++', x => x + 1], ['--', x => x - 1]]) if (hay(t)) {
      i++;
      const f = una();
      return (p, py) => { const v = num(f(p, py)); return v === undefined ? undefined : op(v); };
    }
    if (hay('*')) { i++; const f = una(); return (p, py) => py ? undefined : alOtroLado(f(p, py), p); }
    return pieza();
  }
  function cuenta(minimo) {
    let a = una();
    while (i < P.length && FUERZA[P[i].t] >= minimo) {
      const op = CUENTA[P[i].t], izq = a, der = (i++, cuenta(FUERZA[P[i - 1].t] + 1));
      a = (p, py) => { const x = num(izq(p, py)), y = num(der(p, py)); return x === undefined || y === undefined ? undefined : op(x, y, py); };
    }
    return a;
  }
  try { const f = cuenta(1); return i === P.length ? f : null; } catch (e) { return null; }
}

const LEIDAS = new Map();
/** Lo que vale `texto` en el paso `p` ({vars, nodos}), o undefined. */
function valor(texto, p, py) {
  if (!LEIDAS.has(texto)) LEIDAS.set(texto, lee(texto.replace(/(?:std::)?\bget<(\d)>\((\w+)\)/g, '$2[$1]')));      // get<1>(e) es el segundo de e
  const f = LEIDAS.get(texto), v = f ? f(p, py) : undefined;
  return typeof v === 'number' && isNaN(v) ? undefined : v;
}
return {valor, busca, enLlamada, esIterador, apuntado, sitio, enFila, clave, vertice, deParejas, escribeClave, conFijas: x => { FIJAS = new Map(Object.entries(x || {})); }, esFija: n => FIJAS.has(n)};
})();
