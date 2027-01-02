/* pegado.js — el ejemplo de un enunciado, copiado tal cual de la página: qué es la entrada y qué la salida.
 *
 * Con los datos se copian también los títulos («InputCopy», «Output:», «Sample Input 1», «Entrada de ejemplo»), y el programa
 * se encuentra una palabra donde esperaba un número. Aquí se quitan, y sale un caso por ejemplo. Se entiende el de Codeforces,
 * CSES, AtCoder, Kattis, LeetCode, USACO, Acepta el reto…, y también la página entera. Lo que no se parece a eso se pega como está.
 */
const Pegado = (() => {
'use strict';
// Un título ocupa la línea entera, salvo en LeetCode, que pone los datos detrás de los dos puntos: «Input: nums = [2,7]».
const titulo = que => new RegExp('^(?:(?:sample|example|ejemplo(?: de)?|expected)\\s*)?(?:' + que + ')(?:\\s*(?:de ejemplo|del ejemplo|esperada|example|sample|for (?:the )?sample))?' +
  '(?:\\s*(?:#|n[ºo.]*)?\\s*\\d+)?\\s*(?::\\s*(\\S.*)|:?\\s*(?:cop(?:y|iar))?)$', 'i');
const ENTRA = titulo('inputs?|entradas?'), SALE = titulo('outputs?|salidas?'), COPIA = /^cop(?:y|iar|ied!?)$/i;
const EJEMPLO = /^(?:sample|example|ejemplo|muestra)s?(?: (?:tests?|cases?|testcases?))?(?:\s*(?:#|n[ºo.]*)?\s*\d+)?\s*:?$/i, DE_EJEMPLO = /sample|example|ejemplo|\d/i;
// Con qué empieza lo que va detrás de la salida: una nota, una explicación.
const OTRA_COSA = /^(?:(?:notes?|notas?|constraints?|restricciones|l[ií]mites|hints?|pistas?|scoring|subtasks?)\s*:?|(?:explanations?|explicaci[oó]n|follow[- ]up|problem credits)\b.*)$/i;
const PROSA = /^(?:["'¿¡(]?[a-záéíóúñü]+[,;:]?\s+){3}/i;
const BLOQUE = /^(?:address|article|blockquote|dd|div|dl|dt|h[1-6]|hr|li|main|ol|p|pre|section|table|tbody|td|th|thead|tr|ul)$/i;

/** Las líneas de lo copiado, [{t, pre}]. En `pre`, en qué recuadro de datos está cada una, si la página lo dice: detrás de la salida puede venir su explicación. */
const deTexto = texto => String(texto).replace(/\r\n?/g, '\n').split('\n').map(t => ({t, pre: 0}));
function deHtml(html) {
  const ls = [];
  let n = 0, abierta = false;                                                             // si lo que venga sigue en la misma línea
  const pon = (t, pre) => { if (abierta) ls[ls.length - 1].t += t; else ls.push({t, pre}); abierta = true; };
  (function baja(nodo, pre) {
    for (const h of nodo.childNodes) {
      if (h.nodeType === 3) {
        if (!pre) { if (h.data.trim() || abierta) pon(h.data.replace(/\s+/g, ' '), pre); }
        else h.data.replace(/\r\n?/g, '\n').split('\n').forEach((t, i) => { if (i) abierta = false; pon(t, pre); });
      } else if (/^br$/i.test(h.nodeName)) { if (!abierta) ls.push({t: '', pre}); abierta = false; }
      else if (h.nodeType === 1 && !/^(?:script|style|template)$/i.test(h.nodeName)) {
        const suyo = /^pre$/i.test(h.nodeName) ? ++n : pre, aparte = BLOQUE.test(h.nodeName), antes = ls.length;
        if (aparte) abierta = false;
        baja(h, suyo);
        if (aparte && pre && ls.length === antes) ls.push({t: '', pre});                  // Codeforces pone cada línea en su <div>, también las que están en blanco
        if (aparte) abierta = false;
      }
    }
  })(new DOMParser().parseFromString(html, 'text/html').body, 0);
  return ls;
}

/** Los casos que hay en un texto pegado, [{entrada, esperada}], o null si no es el ejemplo de un enunciado. `html`: lo mismo con sus etiquetas, si se ha copiado de una página. */
function ejemplos(texto, html) { return html && /<pre[\s>]/i.test(html) && reparte(deHtml(html)) || reparte(deTexto(texto)); }
function reparte(ls) {
  const es = (re, l) => re.exec(l.t.trim()), primera = f => { const i = ls.findIndex(f); return i < 0 ? 0 : i; };
  // En la página entera hay un «Input» que dice cómo son los datos. El de los datos es el que va detrás de «Example», o el que dice que es de ejemplo.
  const desde = primera(l => es(EJEMPLO, l)), numerado = primera(l => { const t = es(ENTRA, l); return t && DE_EJEMPLO.test(t[1] ? t[0].slice(0, -t[1].length) : t[0]); });
  ls = ls.slice(desde && numerado ? Math.min(desde, numerado) : desde || numerado);
  const titulados = new Set(ls.filter(l => l.pre && (es(ENTRA, l) || es(SALE, l))).map(l => l.pre));      // en LeetCode los títulos van dentro
  ls = ls.map(l => titulados.has(l.pre) ? {t: l.t, pre: 0} : l);
  while (ls.length && (!ls[0].t.trim() || es(EJEMPLO, ls[0]))) ls.shift();
  if (!ls.length || !es(ENTRA, ls[0]) && !es(SALE, ls[0])) return null;
  const casos = [], recuadros = ls.some(l => l.pre), quedan = [];                          // `quedan`: los títulos que aún no tienen sus datos
  let donde = null, titulado = false, va = 0;
  for (const l of ls) {
    const entra = !l.pre && es(ENTRA, l), sale = !l.pre && !entra && es(SALE, l), t = entra || sale;
    if (l.pre) {
      if (l.pre !== va) donde = quedan.shift() || null;
      if (donde) donde.push(l.t);
    } else if (t) {
      if (entra || !casos.length) casos.push({entrada: [], esperada: [], entra: !!entra});
      donde = casos[casos.length - 1][entra ? 'entrada' : 'esperada'];
      if (t[1]) donde.push(t[1]); else if (recuadros) quedan.push(donde);
    } else if (es(EJEMPLO, l) || es(OTRA_COSA, l)) donde = null;
    else if (donde && !recuadros && !(titulado && es(COPIA, l))) donde.push(l.t);
    titulado = !!t && !t[1]; va = l.pre;
  }
  const limpio = c => c.join('\n').replace(/^(?:[^\S\n]*\n)+|\s+$/g, '');
  const r = casos.map(c => ({entrada: limpio(c.entrada), esperada: recuadros ? limpio(c.esperada) : sinContar(limpio(c.esperada)), entra: c.entra}));
  if (r.some(c => c.entra ? !c.entrada : !c.esperada)) return null;                         // en una tabla los dos títulos van seguidos: sin recuadros no se sabe qué es de quién
  return r.map(({entrada, esperada}) => ({entrada, esperada}));
}
/** AtCoder explica el ejemplo justo debajo de la salida, sin título. Si la salida no son frases, desde la primera frase ya no es salida. */
function sinContar(salida) {
  const ls = salida.split('\n'), i = PROSA.test(ls[0].trim()) ? -1 : ls.findIndex(l => PROSA.test(l.trim()) && /[.:;)]$/.test(l.trim()));
  return i > 0 ? ls.slice(0, i).join('\n').trimEnd() : salida;
}
return {ejemplos};
})();
