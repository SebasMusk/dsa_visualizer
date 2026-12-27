/* Paneles que no salen de una variable: rango de búsqueda binaria, llamadas a funciones y tabla de vueltas. */
{
const {esc, GRIS, RC, BASE, ARISTA, igual, corta, texto} = Visor.util;

Visor.dibujo({id: 'rango', nombre: 'Rango de búsqueda', entero: true, interno: true, html: true, vale: () => false,
  pinta(div, {cfg, L0, H0, act, ans, filas}, {W}) {
    const borde = Math.min(90, Math.max(44, 7 * Math.max(texto(L0).length, texto(H0).length) + 16)), tw = W - 2 * borde, largo = H0 - L0 || 1;
    const X = v => borde + Math.max(0, Math.min(1, (v - L0) / largo)) * tw, cabe = (x, m) => Math.max(m + 4, Math.min(W - m - 4, x)), es = (n, v) => n + '=' + texto(v), delHi = v => cfg.salto ? texto(v) : es(cfg.hi, v);
    const t = (x, y, s, c, a = 'middle', n = 12, b = '') => '<text x="' + x.toFixed(1) + '" y="' + y + '" fill="' + c + '" text-anchor="' + a + '" font-size="' + n + '"' + (b && ' font-weight="700"') + '>' + esc(s) + '</text>';
    let h = '<rect x="' + borde + '" y="48" width="' + tw + '" height="8" rx="3" fill="#2d2d2d"/>';
    if (act.lo <= act.hi) h += '<rect x="' + X(act.lo) + '" y="46" width="' + Math.max(3, X(act.hi) - X(act.lo)) + '" height="12" rx="2" fill="#00ff88" opacity=".35"/>';
    h += t(borde - 8, 56, texto(L0), GRIS, 'end', 11) + t(W - borde + 8, 56, texto(H0), GRIS, 'start', 11);
    const xl = X(act.lo), xh = X(act.hi), a = es(cfg.lo, act.lo), b = delHi(act.hi);
    h += t(xl, 45, '▼', '#ff5c93') + t(xh, 45, '▼', '#ff5c93');
    if (Math.abs(xh - xl) < (a.length + b.length) * 7 + 14) h += t(cabe((xl + xh) / 2, (a.length + b.length + 4) * 3.8), 31, '[' + a + ', ' + b + ']', '#ff5c93', 'middle', 12, 'b');
    else h += t(cabe(xl, a.length * 4), 31, a, '#ff5c93', 'middle', 12, 'b') + t(cabe(xh, b.length * 4), 31, b, '#ff5c93', 'middle', 12, 'b');
    const van = (act.mids || []).filter(m => m >= act.lo && m <= act.hi), dice = van.length === cfg.mid.length ? van.map((m, k) => es(cfg.mid[k], m)).join(', ') : '';
    for (const m of dice ? van : []) h += t(X(m), 57, '◆', '#ff8c00', 'middle', 13);
    if (dice) h += t(cabe(van.reduce((u, m) => u + X(m), 0) / van.length, 4 + 3.8 * dice.length), 14, dice, '#ff8c00', 'middle', 12, 'b');
    if (ans !== null) { const x = X(ans); h += '<line x1="' + x + '" y1="58" x2="' + x + '" y2="88" stroke="#e6db74" stroke-width="1.5"/>' + t(x > W - 90 ? x - 5 : x + 5, 88, es(cfg.guarda, ans), '#e6db74', x > W - 90 ? 'end' : 'start', 12, 'b'); }
    let r = '';
    const ven = filas.slice(-30), x0 = 40, x1 = Math.max(x0 + 60, W - 190 - 60 * (cfg.mid.length > 1));
    ven.forEach((f, k) => {
      const y = k * 19, u = k === ven.length - 1, Z = v => x0 + Math.max(0, Math.min(1, (v - L0) / largo)) * (x1 - x0);
      if (u) r += '<rect x="0" y="' + y + '" width="' + W + '" height="19" rx="3" fill="#262626" stroke="#00ff88" stroke-opacity=".6"/>';
      r += t(5, y + 14, filas.length - ven.length + k + 1, u ? '#00ff88' : GRIS, 'start', 11) + '<rect x="' + x0 + '" y="' + (y + 7) + '" width="' + (x1 - x0) + '" height="6" rx="2" fill="#2d2d2d"/>';
      if (f.lo <= f.hi) r += '<rect x="' + Z(f.lo) + '" y="' + (y + 6) + '" width="' + Math.max(3, Z(f.hi) - Z(f.lo)) + '" height="8" rx="1" fill="#00ff88" opacity="' + (u ? .7 : .35) + '"/>';
      for (const m of f.mids || []) r += '<rect x="' + (Z(m) - 1) + '" y="' + (y + 3) + '" width="3" height="13" fill="#ff8c00"/>';
      r += t(x1 + 10, y + 14, corta(f.mids ? f.mids.map((m, k) => es(cfg.mid[k], m)).join(', ') + (f.sale ? ' → ' + f.sale : '') : es(cfg.lo, f.lo) + ', ' + delHi(f.hi), Math.floor((W - x1 - 12) / 7.3)), u ? '#e6e6e6' : '#a8a8a8', 'start', 12);
    });
    div.innerHTML = '<svg class="vsvg" style="height:94px">' + h + '</svg><div class="rgcasc"><svg class="vsvg" style="height:' + (ven.length * 19 + 2) + 'px">' + r + '</svg></div>';
    div.lastChild.scrollTop = 1e6;
  }});

Visor.dibujo({id: 'llamadas', nombre: 'Llamadas', interno: true, html: true, vale: () => false,
  pinta(div, {hechas, abiertas, nivel, filas}) {         // siempre el mismo alto: si creciera, movería los demás paneles
    const fila = (c, s) => '<div class="crow ' + c + '">' + esc(s) + '</div>';
    div.innerHTML = '<div class="calllist" style="min-height:' + 21 * filas + 'px">' + (hechas.map(c => fila(c.ret === true ? 'ctrue' : c.ret === false ? 'cfalse' : 'cneu', '↩ ' + c.texto)).join('') +
      (nivel > abiertas.length ? fila('cnone', nivel - abiertas.length === 1 ? '⋯ otra llamada por encima' : '⋯ ' + (nivel - abiertas.length) + ' llamadas por encima') : '') +
      abiertas.map((c, i) => fila('copen', '\u00a0'.repeat(2 * i) + '⋯ ' + c.texto)).join('') || fila('cnone', '(sin llamadas todavía)')) + '</div>';
  }});

// Recursión: cada llamada cuelga de la que la hizo. El sitio de cada una se sabe desde el principio, para que nada se mueva.
const HN = 34, caja = n => Math.max(26, 12 + 7.4 * Math.max(corta(n.texto, 12).length, n.valor === null ? 0 : 2 + corta(valor(n), 9).length));
const valor = n => typeof n.valor === 'string' ? n.valor : 'nodo';
const entre = nodos => nodos.some(n => n.rama !== undefined) ? 34 : 18;       // si en las aristas pone lo que elige cada llamada, más sitio
function plano(nodos, W) {
  const hijos = nodos.map(() => []), w = Math.max(...nodos.map(caja));
  for (const n of nodos) if (n.padre !== null) hijos[n.padre].push(n.id);
  const bloques = nodos.filter(n => n.padre === null).map(n => Colocar.arbol(n.id, i => hijos[i])), ancho = bloques.reduce((s, b) => s + (b.w + 1) * (w + 8) + 10, 0);
  return {bloques, w, ancho, hondo: Math.max(...bloques.map(b => b.h))};
}
Visor.dibujo({id: 'recursion', nombre: 'Árbol de llamadas', interno: true, entero: true, vale: () => false,
  cabe: (nodos, W) => { const P = plano(nodos, W); return P.ancho <= Math.max(W, 320) * 1.15 && P.hondo <= 9; },
  pide: ({q}, W) => Math.max(110, plano(q.valor.nodos, W).ancho),
  alto(v, W) { return 26 + (plano(v.nodos, W).hondo + 1) * (HN + entre(v.nodos)); },
  pinta(L, {nodos, cur}, {W}) {
    const P = plano(nodos, W), DY = HN + entre(nodos), dx = Math.min(P.w + 14, (W - 16) / (P.bloques.reduce((s, b) => s + b.w + 1.1, 0))), pos = new Map(), total = P.bloques.reduce((s, b) => s + (b.w + 1.1) * dx, 0);
    let x = (W - total) / 2 + dx / 2;
    for (const b of P.bloques) { for (const [id, p] of b.pos) pos.set(id, {x: x + p.x * dx, y: 24 + p.y * DY}); x += (b.w + 1.1) * dx; }
    const letras = Math.max(0, ...nodos.map(n => (n.rama || '').length)), ya = nodos.filter(n => n.entra <= cur), abiertas = ya.filter(n => n.sale > cur), tope = abiertas[abiertas.length - 1];
    L.red(ya.map(n => {
      const abierta = n.sale > cur, t = corta(n.texto, 12), v = !abierta && n.valor !== null ? '→ ' + corta(valor(n), 9) : null;
      return {id: n.id, ...pos.get(n.id), w: Math.min(P.w, dx - 5), h: HN - 4, lineas: v ? [t, v] : [t], relleno: n === tope ? RC.current : abierta ? '#5a3300' : /^→ [Tt]rue$/.test(v) ? '#1f6f5c' : BASE, borde: abierta ? RC.frontier : undefined};
    }), ya.filter(n => n.padre !== null).map(n => ({id: n.id, a: n.padre, b: n.id, texto: n.rama !== undefined && dx > 8 + 7.4 * letras ? n.rama : '', color: n.sale > cur ? RC.frontier : ARISTA, grosor: n.sale > cur ? 2.4 : 1.4})));
  }});

Visor.dibujo({id: 'vueltas', nombre: 'Vuelta a vuelta', interno: true, html: true, vale: () => false,
  pinta(div, {filas, nombres, cur, desde, ahora}) {
    const ya = filas.filter(p => p.i <= cur).concat(ahora || []), ven = ya.slice(-40), van = [], escribe = v => v === undefined ? '' : Array.isArray(v) ? '(' + v.join(', ') + ')' : String(v);
    for (const p of ya) van.push(van.length ? van[van.length - 1] + (p.salta || 1) : desde);      // por qué vuelta va cada fila: puede haber algunas que no se enseñan
    div.innerHTML = '<table class="vtabla"><thead><tr><th></th>' + nombres.map(n => '<th>' + esc(n) + '</th>').join('') + '</tr></thead><tbody>' + ven.map((p, k) => {
      const antes = ya[ya.length - ven.length + k - 1], ultima = k === ven.length - 1;
      return (p.salta > 1 ? '<tr class="tsalto"><th>⋯</th><td colspan="' + nombres.length + '"></td></tr>' : '') + '<tr class="' + (ultima ? 'tact' : '') + '"><th>' + van[ya.length - ven.length + k] + '</th>' + nombres.map(n => '<td class="' + (ultima && antes && !igual(antes.vars[n], p.vars[n]) ? 'tcam' : '') + '">' + esc(corta(escribe(p.vars[n]), 24)) + '</td>').join('') + '</tr>';
    }).join('') + '</tbody></table>' + (ya.length ? '' : '<p class="vmas">Una fila por cada vuelta del bucle.</p>');
    div.scrollTop = 1e6;
  }});
}
