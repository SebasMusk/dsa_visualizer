/* Dos dimensiones: rejilla (matrices, laberintos, tablas de DP) y tabla (listas de struct). */
{
const {RC, GRIS, tinta, texto, corta, esc, igual, papel, esSimple} = Visor.util;
const filaDe = f => typeof f === 'string' ? Array.from(f) : f;
const MAXF = 60, MAXC = 80;

Visor.dibujo({id: 'rejilla', nombre: 'Rejilla', entero: true,
  vale: v => Array.isArray(v) && v.length > 0 && v.every(f => (Array.isArray(f) || typeof f === 'string' && f.length > 1)) &&
    v.some(f => f.length > 0) && v.every(f => typeof f === 'string' || f.every(x => esSimple(x) || Array.isArray(x))),
  alto(v, W, inf) { const m = this.medida(v, W, inf); return m.arriba + m.f * m.cs + 8; },
  medida(v, W, inf) {
    const f = Math.min(MAXF, v.length), c = Math.min(MAXC, Math.max(1, ...v.map(x => x.length)));
    const largo = Math.min(6, Math.max(1, ...v.slice(0, f).map(x => Math.max(0, ...filaDe(x).slice(0, c).map(y => texto(y).length)))));
    inf.celda = Math.max(inf.celda || 0, largo * 8 + 10);
    const cs = Math.max(9, Math.min((W - 44) / c, Math.max(24, Math.min(44, inf.celda)), f > 12 ? 26 : 44));
    return {f, c, cs, arriba: cs >= 16 ? 36 : 8};
  },
  pinta(L, v, {hl, info}) {
    const {f, c, cs, arriba} = this.medida(v, L.W, info), x0 = Math.max(30, (L.W - c * cs) / 2), rol = {};
    for (const r of ['path', 'visited', 'frontier', 'updated', 'current']) for (const k of hl[r] || []) if (Array.isArray(k) && !rol[k]) rol[k] = r;
    const E = hl.labels || {};
    for (let r = 0; r < f; r++) {
      const fila = filaDe(v[r]);
      if (cs >= 16) L.texto('f' + r, x0 - 8, arriba + r * cs + cs / 2 + 4, (E['f' + r] ? E['f' + r] + ' ' : '') + r, E['f' + r] ? RC.frontier : GRIS, {'text-anchor': 'end', 'font-size': 11, 'font-weight': E['f' + r] ? 700 : 400});
      for (let k = 0; k < Math.min(c, fila.length); k++) {
        const val = fila[k], p = rol[[r, k]], muro = val === '#';
        const fondo = p ? RC[p] : muro ? '#5a5a6e' : val === '.' || val === false || val === '¿?' ? '#1b2436' : val === true ? '#00a857' : '#1e3a5f';
        L.rect('r' + r + '-' + k, x0 + k * cs, arriba + r * cs, cs - 1.5, cs - 1.5, fondo, {rx: 2});
        if (cs >= 15 && !muro) L.texto('v' + r + '-' + k, x0 + k * cs + cs / 2 - .75, arriba + r * cs + cs / 2 + 4, corta(texto(val), Math.max(2, Math.floor(cs / 7))), tinta(fondo), {'font-size': Math.min(13, cs * .55 + 2)});
      }
    }
    if (cs >= 16) for (let k = 0; k < c; k++) {
      const x = x0 + k * cs + cs / 2, e = E['c' + k];
      L.texto('c' + k, x, arriba - 7, k, e ? RC.frontier : GRIS, {'font-size': 11, 'font-weight': e ? 700 : 400});
      if (e) L.texto('n' + k, x, arriba - 20, e, RC.frontier, {'font-size': 12, 'font-weight': 700});
    }
  }});

// vector<struct>: una fila por elemento y una columna por campo.
Visor.dibujo({id: 'tabla', nombre: 'Tabla', html: true, indices: true,
  vale: v => v && typeof v === 'object' && !('@' in v) && Object.values(v).length > 0 && Object.values(v).every(x => x && typeof x === 'object' && !Array.isArray(x) && !('@' in x)),
  pinta(div, v, {hl, antes}) {
    const claves = Object.keys(v), rotulo = i => Array.isArray(v) ? i : esc(claves[i]);        // un dict de dicts también es una tabla
    v = Object.values(v); antes = antes && Object.values(antes);
    const campos = [...new Set(v.flatMap(x => Object.keys(x)))], punt = {};
    for (const [k, n] of Object.entries(hl.labels || {})) punt[k] = [n];
    const filas = v.slice(0, 60).map((x, i) => {
      const a = antes && antes[i], act = punt[i];
      return '<tr class="' + (act ? 'tact' : papel(hl, i) === 'updated' ? 'tcam' : '') + '"><th>' + (act ? '<b>' + esc(act.join()) + '</b> ' : '') + rotulo(i) + '</th>' +
        campos.map(c => '<td class="' + (a && !igual(a[c], x[c]) ? 'tcam' : '') + '">' + esc(corta(texto(x[c]), 24)) + '</td>').join('') + '</tr>';
    });
    div.innerHTML = '<table class="vtabla"><thead><tr><th></th>' + campos.map(c => '<th>' + esc(c) + '</th>').join('') + '</tr></thead><tbody>' + filas.join('') + '</tbody></table>' +
      (v.length > 60 ? '<p class="vmas">y ' + (v.length - 60) + ' más</p>' : '');
    const act = div.querySelector('.tact');
    if (act) div.scrollTop = Math.max(0, act.offsetTop - 60);
  }});
}
