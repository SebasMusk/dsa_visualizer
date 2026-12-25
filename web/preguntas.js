/* preguntas.js — qué se puede preguntar antes de cada paso: cuánto va a valer `dp[i][j]`, si se cumple un `if`, qué sale
 * de la cola, qué devuelve una función.
 *
 * Mirando se aprende menos que adelantándose a lo que va a pasar. Las preguntas y sus respuestas salen de la traza, así
 * que valen con cualquier programa. De una línea se deja de preguntar en cuanto se acierta dos veces seguidas.
 * Aquí no se toca la página: qué se ve al preguntar lo pone visor.js.
 */
const Preguntas = (() => {
'use strict';
const SEGUIDAS = 2, TOPE = 6;                // cuántos aciertos bastan, y cuántas veces se pregunta como mucho por una línea
/** «int u = q.front();», «d, u = heappop(h)», «auto [d, u] = pq.top();»: lo que recibe el valor, y de dónde sale. */
const SACA = /^\s*(?:(?:const\s+)?[A-Za-z_][\w:]*(?:<[^=;]*>)?\s*&?\s+&?)?(\[[\w\s,]+\]|\(\s*\w+(?:\s*,\s*\w+)+\s*\)|\w+(?:\s*,\s*\w+)*)\s*=\s*(?:(?:heapq\.)?heappop\(\s*([\w.]+)\s*\)|([\w.]+(?:\[\w+\])?)\.(?:front|top|back|pop|popleft)\(\s*(?:0|-1)?\s*\))\s*(?:[;,].*)?$/;
const escalar = v => typeof v === 'boolean' || typeof v === 'number' && Number.isInteger(v) && Math.abs(v) < 1e5 || typeof v === 'string' && v.length > 0 && v.length <= 8 && !/[¿∞…→\0]|liberada/.test(v) && !/^-?\d{16,}$/.test(v);
/** Lo que hay que contestar: una lista de números, letras o textos cortos. null si no es algo que se pueda pedir. */
function respuesta(vs) {
  const r = vs.flatMap(v => Array.isArray(v) ? v : [v]);
  return r.length && r.length <= 3 && r.every(escalar) && (r.length === 1 || r.every(v => typeof v !== 'boolean')) ? r : null;
}

const SOLA = /^(?:!\s*|not\s+)?[\w.]+(?:(?:\.|->)(?:empty|size)\(\))?$/;       // while (!cola.empty()), if (ok): no hay nada que pensar
const PALABRAS = new Set('true false nullptr NULL None True False and or not in is if else this self int long char bool auto size_t ll std'.split(' '));
/** Los nombres de variable de una condición. */
const nombresDe = t => [...t.replace(/'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"/g, '0').matchAll(/(\.|->|::)?\b([A-Za-z_]\w*)\b(?!\s*(?:\(|::))/g)].filter(m => !m[1] && !PALABRAS.has(m[2]) && !/^[A-Z][A-Z\d_]+$/.test(m[2])).map(m => m[2]);

/**
 * Lo que se puede preguntar en el paso `i`, por orden de interés: [{clave, linea, tipo, vale: [respuestas], …}, …].
 * dime: {pasos (los de la traza, sin desplegar), estados (desplegados), codigo, py, mira(estado, línea, si) → lo de Lupa.mira,
 *        ve(estado, nombre): ¿se sabía entonces cuánto valía?, bits(nombre): ¿es un conjunto de bits?}
 */
function hay(i, {pasos, estados, codigo, py, mira, ve, bits}) {
  if (pasos[i].salta) return [];             // no lo ha hecho una línea, sino muchas vueltas de un bucle
  const q = pasos[i], p = estados[i], res = [], pon = (tipo, linea, vale, mas) => { if (vale) res.push({clave: tipo + linea, tipo, linea, vale, ...mas}); };
  for (const [l, si] of q.si || []) {
    const c = Lupa.condicion(codigo[l - 1] || '', py), van = nombresDe(c);
    if (c && !SOLA.test(c) && (mira(p, l, null) || van.length && van.every(n => ve(p, n)))) pon('si', l, [si]);
  }
  const c = q.llamada, linea = codigo[(q.tras || 0) - 1] || '';
  if (c) {
    const dice = Lupa.sinComentario(codigo[p.linea - 1] || '', py);
    if (c.tipo === 'sale' && c.valor !== undefined && /\breturn\b/.test(dice) && !/\breturn\s*(?:[-\w.]+|'.'|"[^"]*")\s*;?\s*$/.test(dice)) pon('devuelve', p.linea, respuesta(variosDe(c.valor)), {que: p.llamada.texto.split(' → ')[0]});
    return res;
  }
  const saca = SACA.exec(Lupa.sinComentario(linea, py));
  if (saca) {
    const a = p.previo >= 0 ? estados[p.previo] : null, de = saca[2] || saca[3], nombres = saca[1].match(/\w+/g), antes = a && a.vars[de];
    if (nombres.some(n => n in (q.cambia || {})) && nombres.every(n => n in p.vars) && !(Array.isArray(antes) && antes.length < 2)) pon('saca', q.tras, respuesta(nombres.map(n => p.vars[n])), {que: de});
  } else if (q.tras) {
    const m = mira(p, q.tras, ((q.si || []).find(x => x[0] === q.tras) || [])[1]), van = m && m.fin && m.queda;
    if (van) pon('vale', q.tras, respuesta(van.map(x => x[1])), {que: van.map(x => x[0]).join(', '), bits: van.length === 1 && bits(van[0][0])});
  }
  return res;
}
/** Lo que devuelve una función llega escrito: «3», «True», «'ab'». */
function deTexto(t) {
  if (typeof t !== 'string') return t;
  return /^-?\d{1,15}$/.test(t) ? +t : /^(?:true|True)$/.test(t) ? true : /^(?:false|False)$/.test(t) ? false : t.replace(/^(['"])(.*)\1$/, '$2');
}

/** Una pareja, una tupla o un struct pequeño, «[3,1]», «(3, 1)» o «{3,1}», son varios números. */
const variosDe = t => /^[[({]-?\d{1,15}(?:, ?-?\d{1,15}){0,3}[\])}]$/.test(t) ? t.slice(1, -1).split(',').map(Number) : [deTexto(t)];

/** Un examen: lleva la cuenta de lo que se ha preguntado y de lo que ya se sabe. */
function examen(dime) {
  const n = dime.pasos.length, veces = new Map(), dudas = [];
  for (let i = 0; i < n; i++) dudas.push(hay(i, dime).map(q => { const v = (veces.get(q.clave) || 0) + 1; veces.set(q.clave, v); return {...q, vez: v}; }));
  const sabe = new Map(), de = c => { if (!sabe.has(c)) sabe.set(c, {seguidas: 0, van: 0, dichas: new Set()}); return sabe.get(c); };
  // Un sí o un no se puede acertar por suerte: hace falta haber dicho las dos cosas, o acertar una vez más.
  const seSabe = s => s.seguidas >= SEGUIDAS + (s.dichas.size === 1);
  // La primera vez que corre una línea sirve de ejemplo, si va a volver a correr. Y lo que ya se sabe no se vuelve a preguntar.
  const toca = q => !(q.vez === 1 && veces.get(q.clave) > 2) && !seSabe(de(q.clave)) && de(q.clave).van < TOPE;
  const E = {
    bien: 0, total: 0,
    /** La pregunta que toca antes del paso `i`, o null. */
    antesDe: i => (dudas[i] || []).find(toca) || null,
    /** El primer paso del que se puede preguntar algo, aunque sirva solo de ejemplo. -1 si no hay ninguno. */
    primero: () => dudas.findIndex(d => d.length),
    contesta(q, texto) {
      const bien = acierta(q, texto), s = de(q.clave);
      s.seguidas = bien ? s.seguidas + 1 : 0; s.van++; E.total++; E.bien += bien;
      if (typeof q.vale[0] === 'boolean') bien ? s.dichas.add(q.vale[0]) : s.dichas.clear();
      return bien;
    },
    /** Ha preferido seguir sin contestar. Con dos veces, no se insiste. */
    pasa(q) { de(q.clave).van += TOPE / 2; },
  };
  return E;
}
/** ¿Es eso lo que vale? Da igual cómo se separe («3, 5», «(3 5)»), y las comillas. */
function acierta(q, texto) {
  if (typeof texto === 'boolean') return texto === q.vale[0];
  const van = String(texto).replace(/[−–]/g, '-').split(/[\s,;()[\]{}'"]+/).filter(Boolean);
  if (q.vale.length === 1 && typeof q.vale[0] === 'string') return String(texto).trim().replace(/^(['"])(.*)\1$/, '$2') === q.vale[0];
  return van.length === q.vale.length && q.vale.every((v, k) => typeof v === 'number' ? /^[-+]?\d+$/.test(van[k]) && +van[k] === v || !!q.bits && /^[01]+₂?$/.test(van[k]) && parseInt(van[k], 2) === v : van[k] === String(v));
}
return {examen, acierta, hay};
})();
