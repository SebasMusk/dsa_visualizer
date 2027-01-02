/* lupa.js — la línea que acaba de correr, con lo que valía cada cosa. Los valores van justo debajo de lo que los da:
 *
 *     dp[i][j] = max(dp[i-1][j], dp[i-1][j-3] + 4);
 *     dp[2][5] = max(5         , 3            + 4)      → 7
 *
 * Mira solo las cuentas y las preguntas (if, while): lo que hace el resto de líneas ya se ve en el dibujo. Lo que
 * `Cuentas` no sabe calcular se deja como está. Aquí no se toca la página.
 */
const Lupa = (() => {
'use strict';
const PAREJA = {'(': ')', '[': ']', '{': '}'}, NOMBRE = /[A-Za-z_]\w*/y, NUMERO = /\d(?:[eE][-+]|[\w.])*/y;
const SIN_ARGUMENTOS = new Set(['size', 'length', 'front', 'back', 'top']);
const casa = (re, s, i) => { re.lastIndex = i; const m = re.exec(s); return m ? m[0] : ''; };

/** Dónde acaba lo que empieza en `i`: un texto, o un paréntesis con todo lo que lleva dentro. */
function salta(s, i) {
  const c = s[i];
  if (c === '"' || c === "'") { let j = i + 1; while (j < s.length && s[j] !== c) j += s[j] === '\\' ? 2 : 1; return j + 1; }
  if (/\d/.test(c)) return i + casa(NUMERO, s, i).length;                      // 1e-9 es un número, no una resta
  if (/[A-Za-z_]/.test(c)) return i + casa(NOMBRE, s, i).length;
  if (PAREJA[c]) { let j = i + 1; while (j < s.length && s[j] !== PAREJA[c]) j = salta(s, j); return j + 1; }
  return i + 1;
}
/** Las posiciones de lo que hay suelto, fuera de todo paréntesis: [[dónde, qué], …]. */
function suelto(s, a, b) { const res = []; for (let i = a; i < b; i = salta(s, i)) if (!/[\s\w"']/.test(s[i])) res.push([i, s[i]]); return res; }
function sinComentario(s, py) {
  for (let i = 0; i < s.length; i = salta(s, i)) if (py ? s[i] === '#' : s[i] === '/' && s[i + 1] === '/') return s.slice(0, i);
  return s;
}

/** Qué se mira de la línea desde `d`: {a, b: la cuenta, izq: lo que recibe el valor, op}. Si es un if o un while, izq es null y `sigue` es
 * donde empieza lo que hace si se cumple. `dentro`: va detrás de un for, en su misma línea, y son los nombres que mueve ese for. null si no hay
 * nada que mirar. */
function parte(s, py, d = 0) {
  const fin = s.trimEnd().length, t = s.slice(d);
  const detras = (i, cabeza) => { const q = parte(s, py, i); return q && !q.vuelta ? {...q, dentro: [...(q.dentro || []), ...cabeza.matchAll(/([A-Za-z_]\w*)\s*(?:(?:[-+*/%&|^]|<<|>>)?=(?!=)|\+\+|--)|(?:\+\+|--)([A-Za-z_]\w*)/g)].map(m => m[1] || m[2] || m)} : null; };
  if (py) {
    const m = /^\s*(?:if|elif|while)\b/.exec(t);
    if (m) { const p = suelto(s, d + m[0].length, fin).find(x => x[1] === ':'); return p ? {a: d + m[0].length, b: p[0], izq: null, sigue: p[0] + 1} : null; }
    if (s[fin - 1] === ':' || /^\s*(?:return|for|def|class|assert|print|import|from|global|del|yield)\b/.test(t)) return null;
  } else {
    const m = /^\s*(?:\}\s*)?(?:else\s+)?(?:if|while)\s*\(/.exec(t);
    if (m) {
      const a = d + m[0].length, b = salta(s, a - 1) - 1;
      if (/while/.test(m[0]) && /^\s*if\b/.test(s.slice(b + 1))) return detras(b + 1, '');      // while (…) if (…): lo que se sabe es del if
      return s[b] === ')' && !suelto(s, a, b).some(x => x[1] === ';') ? {a, b, izq: null, sigue: b + 1} : null;
    }
    const f = /^\s*for\s*\(/.exec(t);
    if (f) {                                            // for (…; d * d <= n; …) {, con lo que vale todo en esta vuelta. «i < n» no dice nada nuevo
      const a = d + f[0].length, b = salta(s, a - 1) - 1, pc = suelto(s, a, b).filter(x => x[1] === ';');
      if (/[^\s{]/.test(s.slice(b + 1))) return detras(b + 1, s.slice(a, b));                                 // for (int x : v) suma += x;
      return pc.length === 2 && /[-+*/%[(]/.test(s.slice(pc[0][0], pc[1][0])) ? {a: pc[0][0] + 1, b: pc[1][0], izq: null, vuelta: true} : null;
    }
    if (/^\s*(?:return|do|case|default|switch|struct|class|using|typedef|template|goto|#|cout|cin)/.test(t)) return null;
  }
  let a = d, b = fin;
  if (!py) {
    a += /^\s*(?:else\s+)?/.exec(t)[0].length;
    if (s[b - 1] !== ';') return null;
    b--;
  }
  const van = suelto(s, a, b), iguales = van.filter(([i, c]) => c === '=' && s[i + 1] !== '=' && !/[=!]/.test(s[i - 1] || '') && (!/[<>]/.test(s[i - 1] || '') || s[i - 2] === s[i - 1]));
  const uno = !py && !iguales.length && /^(\s*)(\+\+|--)?(\s*[A-Za-z_][^;,]*?\]\s*)(\+\+|--)?\s*$/.exec(s.slice(a, b));             // cuenta[x]++, --grado[v]
  if (uno && !uno[2] !== !uno[4]) { const i = a + uno[1].length + (uno[2] || '').length; return ruta(s, i + /^\s*/.exec(uno[3])[0].length).fin === i + uno[3].trimEnd().length ? {a: b, b, izq: [i, i + uno[3].length], op: uno[2] || uno[4], delante: uno[2] && a + uno[1].length} : null; }
  if (iguales.length !== 1 || van.some(x => x[1] === ';' || x[1] === '{' && !py)) return null;
  const i = iguales[0][0], op = /(?:<<|>>|\/\/|\*\*|[-+*/%&|^:])?$/.exec(s.slice(0, i))[0];
  if (op === ':' || !py && van.some(([k, c]) => k > i && c === ',')) return null;           // int a = 1, b = 2: son dos cuentas
  return {a: i + 1, b, izq: [a, i - op.length], op};
}

/** Hasta dónde llega «a[i].x» desde el nombre que empieza en `i`, y si lo que sigue es una llamada. */
function ruta(s, i) {
  const get = /^get<\d>\(\w+\)/.exec(s.slice(i, i + 40));               // get<1>(e): el segundo de e
  let j = i + (get ? get[0] : casa(NOMBRE, s, i)).length;
  for (;;) {
    if (s[j] === '[') { j = salta(s, j); continue; }
    const at = /^(?:\.|->)at(?=\()/.exec(s.slice(j));                  // v.at(i) es v[i]
    if (at) { j = salta(s, j + at[0].length); continue; }
    const m = /^(?:\.|->)([A-Za-z_]\w*)/.exec(s.slice(j));
    if (!m) return {fin: j, llama: s[j] === '('};
    const k = j + m[0].length;
    if (s[k] === '(' && !(SIN_ARGUMENTOS.has(m[1]) && s[k + 1] === ')')) return {fin: k, llama: true};
    j = s[k] === '(' ? k + 2 : k;               // cola.front().second
  }
}
const simple = v => v === null || typeof v === 'number' || typeof v === 'boolean' || typeof v === 'string' && (v.length <= 12 || /^-?\d+$/.test(v)) && v !== '¿?' && !v.startsWith('→ ');      // los números muy largos llegan como texto; un puntero, como «→ 7»
const CONSTANTE = /^[A-Z][A-Z\d_]+$/;               // MOD, INF: se leen mejor por su nombre que por su valor
const LEE = /\b(?:cin|scanf|getline|input)\b/, LAMBDA = /(?:^|[=(,{&|!]\s*)\[[&=\w\s,]*\]\s*[({]/;

/**
 * codigo: la línea. antes, ahora: el paso anterior de la misma llamada y este.
 * dime: {py, breve(valor, expresión, ¿es lo que queda?): cómo se escribe, alias(nombre): cómo se llama en la traza,
 *        cambia(nombre): ¿ha cambiado en este paso?, empieza: ¿ha empezado otra vuelta del for de esa línea?, si: qué decidió el if o el while (null: algo, pero no se dice qué)}.
 * → {trozos: [[columna, texto, clase ('' si es del código), letras que ocupa en el código], …], fin: cuánto ha quedado, escrito,
 *    queda: [[dónde se guarda, cuánto vale], …]}, o null si no hay nada que enseñar.
 */
function mira(codigo, antes, ahora, {py, breve, alias = n => n, cambia = () => true, empieza = false, si}) {
  const s = sinComentario(codigo, py), q = antes ? parte(s, py) : null, trozos = [];
  if (!q || LEE.test(s) || !py && LAMBDA.test(s.slice(q.a))) return null;
  if (q.dentro && q.izq && (empieza || q.dentro.some(cambia))) return null;               // en este paso solo ha corrido el for
  const propios = new Set([...s.matchAll(/\bfor\s+([\w\s,()]+?)\s+in\b|\blambda\s+([\w\s,]+):/g)].flatMap(m => (m[1] || m[2]).match(/\w+/g)));      // los nombres de una lista por comprensión son solo suyos
  let valores = 0;
  const vale = (t, p = q.vuelta ? ahora : antes) => {
    if (t[0] === '*') { const v = Cuentas.valor('*' + alias(casa(NOMBRE, t, 1)) + t.slice(1 + casa(NOMBRE, t, 1).length), p, py); return simple(v) ? v : undefined; }
    const n = casa(NOMBRE, t, 0), m = /^(self|this)(?:\.|->)(\w+)/.exec(t), dicho = m && alias(m[1] + '.' + m[2]);      // en la traza, self.v se llama como el objeto: caja.v
    const suyos = !m ? [] : dicho in p.vars ? [dicho] : Object.keys(p.vars).filter(k => k.endsWith('.' + m[2]));
    const v = m && suyos.length !== 1 ? undefined : Cuentas.valor(m ? suyos[0] + t.slice(m[0].length) : n ? alias(n) + t.slice(n.length) : t, p, py);
    return simple(v) ? v : undefined;
  };
  /** Copia de `a` a `b`, cambiando por su valor lo que lo tenga. De lo que empieza en `cabezas` solo se calculan los índices. */
  function copia(a, b, cabezas = []) {
    for (let i = a; i < b;) {
      const molde = /^\s+|^\((?:int|ll|long long)\)(?=[\w.\->[\]]+\.(?:size|length)\(\))/.exec(s.slice(i, b));      // el (int) de (int)v.size() solo estorba
      if (molde) { i += molde[0].length; continue; }
      const de = !py && s[i] === '*' && !cabezas.length && /(?:^|[-+*/%&|^=<>!?:,({[;]|\breturn)\s*$/.test(s.slice(0, i)) && /[A-Za-z_]/.test(s[i + 1] || '') ? ruta(s, i + 1) : null;      // *it y *p, si no es una multiplicación
      const hay = de && !de.llama && !/^\s*(?:\+\+|--|=(?!=))/.test(s.slice(de.fin)) ? vale(s.slice(i, de.fin)) : undefined;
      if (hay !== undefined) {
        trozos.push([i, breve(hay, s.slice(i, de.fin)), 'vv', de.fin - i]);
        valores++; i = de.fin; continue;
      }
      if (!/[A-Za-z_]/.test(s[i])) {                    // un número, un texto o un signo; de un paréntesis se entra a ver qué hay dentro
        const j = PAREJA[s[i]] ? i + 1 : salta(s, i);
        trozos.push([i, s.slice(i, j), '', j - i]);
        i = j; continue;
      }
      const n = casa(NOMBRE, s, i), {fin, llama} = ruta(s, i), atras = s.slice(0, i).trimEnd(), sigue = s.slice(fin);
      const crudo = CONSTANTE.test(n) || Cuentas.esFija(n) || propios.size && s.slice(i, fin).match(/[A-Za-z_]\w*/g).some(x => propios.has(x)) || /(?:\.|->|\+\+|--)$/.test(atras) || /^\s*(?:\+\+|--|=(?!=))/.test(sigue) || cabezas.includes(i);
      const t = crudo ? '' : !llama ? s.slice(i, fin) : n === 'len' ? s.slice(i, salta(s, fin)) : '', v = t ? vale(t) : undefined;
      if (v === undefined) { trozos.push([i, n, '', n.length]); i += n.length; continue; }
      const w = breve(v, t);
      trozos.push([i, typeof v === 'number' && v < 0 && /[-+*/%]$/.test(atras) ? '(' + w + ')' : w, 'vv', t.length]);
      valores++; i += t.length;
    }
  }
  const bordes = q => [q.a + /^\s*/.exec(s.slice(q.a))[0].length, s.slice(0, q.b).trimEnd().length];
  const unico = (i, b) => /[A-Za-z_]/.test(s[i] || '') && !ruta(s, i).llama && ruta(s, i).fin === b;
  function pregunta(q) {
    const [a, b] = bordes(q), x = a + /^(?:!\s*|not\s+)?/.exec(s.slice(a))[0].length;
    if (/[^=!<>]=(?!=)/.test(s.slice(a, b))) return;    // while ((x = saca()) != 0)
    copia(a, b, unico(x, b) ? [x] : []);                // if (visto[v]): lo que dice ya lo dice el ✓; falta saber qué v
    if (typeof si === 'boolean' && !q.vuelta) trozos.push([q.b, si ? '✓' : '✗', si ? 'vsi' : 'vno', 1]);
  }
  /** Una cuenta que se guarda en algún sitio. Devuelve cuánto queda ahí. */
  function guarda(q) {
    const [a, b] = bordes(q), hasta = s.slice(0, q.izq[1]).trimEnd().length, van = [], n = trozos.length, llevaba = valores;
    if (!q.op && unico(a, b)) return '';                // x = y: ya se ve en x
    for (let i = q.izq[0]; i < hasta;) if (/[A-Za-z_]/.test(s[i])) { const {fin} = ruta(s, i); van.push([i, fin]); i = fin; } else i = salta(s, i);
    const varios = py && suelto(s, ...q.izq).some(x => x[1] === ','), destinos = varios ? van : van.filter(d => d[1] === hasta);
    if (!destinos.length || !py && /[*&]$/.test(s.slice(0, destinos[0][0]).trimEnd())) return '';
    if (!destinos.some(([i]) => cambia(casa(NOMBRE, s, i)))) return '';        // v = [x * x for x in a]: todavía está con las x
    const suma = q.op === '++' || q.op === '--';
    if (suma && q.delante !== undefined) trozos.push([q.delante, q.op, '', 2]);
    copia(destinos[0][0], hasta, destinos.map(d => d[0]));       // de lo que recibe el valor, solo los índices
    const indices = valores;
    if (suma) { if (q.delante === undefined) trozos.push([hasta, q.op, '', 2]); }
    else { trozos.push([q.a - 1 - q.op.length, q.op + '=', '', q.op.length + 1]); copia(a, b); }
    if (valores === (q.op ? llevaba : indices)) { trozos.length = n; valores = llevaba; return ''; }                 // «x = 0» y «x += 1» no necesitan explicación; «cuenta[c] += 1», cuál es
    queda = destinos.map(([i, fin]) => [s.slice(i, fin), vale(s.slice(i, fin).replace(/\[([^\[\]]*)\]/g, (t, k) => { const x = vale(k); return typeof x === 'number' ? '[' + x + ']' : t; }), ahora)]);      // con el índice de antes: a[k++] = x
    if (queda.some(x => x[1] === undefined)) queda = [];
    return queda.length ? '→ ' + queda.map(([que, v]) => breve(v, que, true)).join(', ') : '';
  }
  let fin = '', queda = [];
  if (q.izq) fin = guarda(q);
  else if (!q.dentro || si !== undefined) {              // for (…) if (…): al empezar cada vuelta, el if todavía no ha corrido
    pregunta(q);
    const r = si && !q.vuelta && parte(s, py, q.sigue);              // if (x > mejor) mejor = x + 1;
    if (r && r.izq) fin = guarda(r);
  }
  return valores ? {trozos, fin, queda} : null;
}

/** Los trozos, en columnas: cada uno debajo de su sitio o, si el de antes no deja, a continuación. `marca(texto, clase)`: cómo se escribe un valor. */
function escribe(trozos, desde, esc, marca) {
  let x = 0, h = '', previo = desde;
  for (const [col, t, clase, largo] of trozos) {
    const hueco = Math.max(col - desde - x, x && (col > previo || clase === 'vsi' || clase === 'vno') ? 1 : 0);
    h += ' '.repeat(hueco) + (clase ? marca(esc(t), clase) : esc(t));
    x += hueco + t.length; previo = col + largo;
  }
  return h;
}
/** Lo mismo, sin columnas: «5 + 2 < 9». */
function seguido(trozos) {
  let h = '', previo = trozos.length ? trozos[0][0] : 0;
  for (const [col, t, , largo] of trozos) { h += (col > previo ? ' ' : '') + t; previo = col + largo; }
  return h;
}
/** La condición del if o del while de una línea, como está escrita. '' si no hay. */
function condicion(codigo, py) { const s = sinComentario(codigo, py), q = parte(s, py); return q && !q.izq && !q.vuelta && !LEE.test(s) ? s.slice(q.a, q.b).trim() : ''; }
return {mira, escribe, seguido, condicion, sinComentario};
})();
