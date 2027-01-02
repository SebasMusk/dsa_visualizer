/* Celdas en fila: lista, texto, cola, pila, mapa y barras. */
{
const {RC, CELDA, GRIS, tinta, texto, corta, papel, tienePapel, etiqueta, esSimple, esTupla, rotulador, sitioRotulo, evalua} = Visor.util;
const MAX = 120;
const celda = v => corta(texto(v), 9);

/** De una lista enorme se enseñan solo algunas casillas: en qué orden van, con un -1 donde falta un trozo. */
const conHuecos = q => q.flatMap((k, i) => k === (i ? q[i - 1] : -1) + 1 ? [i] : [-1, i]);
// Ancho de celda según el texto más largo que ha tenido la variable: así no baila entre pasos.
function medidas(v, W, inf, extra) {
  const largo = Math.max(1, ...v.map(x => celda(x).length), ...(extra || []).map(x => x.length), inf.casillas ? .85 * String(inf.casillas[inf.casillas.length - 1]).length - .5 : 0);      // y que no se pisen los rótulos
  inf.ancho = Math.max(inf.ancho || 0, Math.min(84, Math.max(34, 14 + 8 * largo)));
  const n = inf.casillas ? conHuecos(inf.casillas).length : Math.min(v.length, MAX), comodo = Math.min(64, (W - 12) / Math.max(1, n));
  const justo = (W - 8) / Math.max(1, n), cw = justo < inf.ancho && justo >= .84 * inf.ancho ? justo : Math.max(inf.ancho, comodo);       // por unos píxeles no se parte en dos filas
  const porFila = Math.max(1, Math.floor((W - 8) / cw + 1e-9));
  return {cw, porFila, filas: Math.max(1, Math.ceil(n / porFila)), n};
}
const FILA = 76;
/** De una pila, una cola o un montículo hechos a mano en un array, qué tramo tiene algo de verdad: [desde, hasta). null si no lo es.
 * `lineas`: dónde se sabe hasta dónde llega. Fuera de ahí vale lo último que se supo. `bucle`: el for que los va cogiendo de uno en uno. */
function tramoVivo(v, info, paso, pasos, casillas) {
  if (!info.vivo) return null;
  const {desde, hasta, incluido, lineas, bucle} = info.vivo;
  if (bucle) {
    let ya = 0;
    for (let q = paso; q && pasos; q = q.i ? pasos[q.i - 1] : null) { const w = q.vueltas.find(x => x[0] === bucle); if (w) { ya = w[1]; break; } }
    return casillas ? i => i >= ya : [Math.min(ya, v.length), v.length];
  }
  for (; lineas && pasos && !(paso.aqui >= lineas[0] && paso.aqui <= lineas[1]); paso = pasos[paso.i - 1]) if (!paso.i) return null;
  const cuanto = n => { const x = evalua(n, paso); return x === undefined && n.includes('.') ? evalua(n.split('.').pop(), paso) : x; };      // s.tope, que en main es pila.tope
  while (hasta && cuanto(hasta) === undefined && pasos && paso.i) paso = pasos[paso.i - 1];
  const a = desde ? cuanto(desde) : 0, b = hasta ? cuanto(hasta) : v.length;
  if (!hasta && a === undefined) return null;
  if (info.vivo.vuelta) {                    // circular: de la 5 se pasa a la 0
    const N = v.length, c = info.vivo.cuantos ? cuanto(info.vivo.cuantos) : a < 0 || b < 0 ? 0 : ((b - a + N) % N) + (incluido ? 1 : 0);
    return casillas && typeof c === 'number' && typeof a === 'number' ? i => a >= 0 && ((i - a) % N + N) % N < c : null;
  }
  if (casillas) { const t = tramoVivo(v, info, paso, pasos); return t && (i => i >= t[0] && i < t[1]); }
  return typeof b === 'number' && typeof a === 'number' ? [Math.max(0, a), Math.max(0, Math.min(v.length, b + (incluido ? 1 : 0)))] : null;
}

/** La ventana que se desliza: [primera, última] casilla de las que se están mirando, si el código tiene una y no está vacía. */
function ventana(info, paso, pasos, n) {
  if (info.casillas) return null;
  const q = info.ventana, esta = p => [p.aqui, p.linea].some(l => l >= q.lineas[0] && l <= q.lineas[1]);
  if (!q || !paso) return null;
  while (!esta(paso) && paso.nivel && paso.i) paso = pasos[paso.i - 1];       // dentro de otra función, como estaba al llamarla
  if (!esta(paso)) return null;
  const a = evalua(q.desde, paso), b = evalua(q.hasta, paso);
  return Number.isInteger(a) && Number.isInteger(b) && a <= b && b >= 0 && b < n ? [Math.max(0, a), b] : null;
}
/** El trozo en el que se está trabajando: lo que queda en una búsqueda binaria, o lo que le toca a esta llamada si se parte en dos. ¿Está la casilla i en él? */
function deTrozo(info, paso, pasos) {
  const de = p => info.trozos.find(q => [p.aqui, p.linea].some(l => l >= q.lineas[0] && l <= q.lineas[1]));
  if (!info.trozos || info.casillas || !paso) return null;
  let q = de(paso);
  while (!q && paso.nivel && paso.i) { paso = pasos[paso.i - 1]; q = de(paso); }       // dentro de otra función, como estaba al llamarla
  const a = q && evalua(q.desde, paso), b = q && evalua(q.hasta, paso);
  return Number.isInteger(a) && Number.isInteger(b) ? i => i >= a && i <= b : null;
}
function pintaCeldas(L, v, ctx, o = {}) {
  const {hl, info} = ctx, claves = o.claves, m = medidas(v, L.W, info, claves);
  if (!v.length) return L.aviso(o.vacio || '[ vacía ]');
  const rotulo = rotulador(info, ctx.infoDe, v.length), vivo = tramoVivo(v, info, ctx.paso, ctx.pasos, true) || (claves ? null : deTrozo(info, ctx.paso, ctx.pasos));
  const libres = m.filas === 1 ? Math.max(4, (L.W - m.n * m.cw) / 2) : 4, y0 = o.y0 || 0, van = !claves && info.casillas ? conHuecos(info.casillas) : null;
  for (let s = 0; s < m.n; s++) {
    const f = Math.floor(s / m.porFila), x = libres + (s % m.porFila) * m.cw, y = y0 + f * FILA, i = van ? van[s] : s, k = claves ? claves[i] : i;
    if (i < 0) { L.texto('h' + s, x + m.cw / 2 - 2, y + 41, '⋯', GRIS, {'font-size': 18}); continue; }
    const r = papel(hl, k), actual = tienePapel(hl, k, 'current'), val = v[i];
    let fondo = r && r !== 'current' ? RC[r] : o.fondo || CELDA;
    if (typeof val === 'boolean' && fondo === CELDA) fondo = val ? '#00a857' : '#333350';
    else if (val === null || val === '¿?' || vivo && !vivo(i)) fondo = '#333350';
    let cab = claves ? corta(Cuentas.escribeClave(claves[i]), Math.floor(m.cw / 7)) : rotulo(i), color = GRIS;
    if (o.cabeza) [cab, color] = o.cabeza(i, v.length, cab);
    L.rect('r' + i, x, y + 17, m.cw - 4, 38, fondo, actual ? {stroke: RC.frontier, 'stroke-width': 3} : {});
    L.texto('i' + i, x + m.cw / 2 - 2, y + 11, cab, color, {'font-size': 11});
    L.texto('v' + i, x + m.cw / 2 - 2, y + 41, celda(val), tinta(fondo), {'font-size': 13, 'font-weight': 700});
    const e = etiqueta(hl, k), t = e && corta(e, sitioRotulo(s, m.cw, f * m.porFila, Math.min(m.n, (f + 1) * m.porFila), q => etiqueta(hl, claves ? claves[q] : van ? van[q] : q))), medio = 3.7 * t.length + 2;
    if (e) L.texto('e' + i, Math.max(medio, Math.min(L.W - medio, x + m.cw / 2 - 2)), y + 70, t, RC.frontier, {'font-size': 12, 'font-weight': 700});
  }
  const ven = claves ? null : ventana(info, ctx.paso, ctx.pasos, m.n);
  if (ven) for (let f = Math.floor(ven[0] / m.porFila); f <= Math.floor(ven[1] / m.porFila); f++) {      // el marco de la ventana, fila a fila
    const a = Math.max(ven[0], f * m.porFila), b = Math.min(ven[1], (f + 1) * m.porFila - 1), x = libres + (a % m.porFila) * m.cw;
    L.rect('ven' + f, x - 4, y0 + f * FILA + 14, (b - a + 1) * m.cw + 4, 44, 'none', {rx: 8, stroke: RC.updated, 'stroke-width': 2});
  }
  if (v.length > MAX && !van) L.texto('mas', L.W / 2, L.H - 4, 'y ' + (v.length - MAX) + ' más', GRIS, {'font-size': 11});
}
const alto = (v, W, inf) => Math.max(1, medidas(v, W, inf).filas) * FILA + (v.length > MAX && !(inf && inf.casillas) ? 16 : 0);
Object.assign(Visor.util, {celdas: {pinta: pintaCeldas, alto}, tramoVivo, deTrozo});            // para los dibujos que llevan una lista debajo
const plana = v => Array.isArray(v) && v.every(x => !Array.isArray(x) || esTupla(x));

Visor.dibujo({id: 'lista', nombre: 'Lista', indices: true, vale: v => plana(v) && v.every(x => !Array.isArray(x) || !x.length || x.some(esSimple)), alto, pinta: (L, v, ctx) => pintaCeldas(L, v, ctx)});

Visor.dibujo({id: 'texto', nombre: 'Letras', indices: true, vale: v => typeof v === 'string' && v.length > 0 && v.length <= MAX,
  alto: (v, W, inf) => alto(Array.from(v), W, inf), pinta: (L, v, ctx) => pintaCeldas(L, Array.from(v), ctx)});

Visor.dibujo({id: 'cola', nombre: 'Cola', indices: true, vale: plana, alto,
  pinta: (L, v, ctx) => pintaCeldas(L, v, ctx, {vacio: '[ cola vacía ]', cabeza: (i, n, c) =>
    n === 1 ? ['único', RC.frontier] : i === 0 ? ['frente', RC.frontier] : i === n - 1 ? ['final', RC.frontier] : [c, GRIS]})});

// Una priority_queue de C++ no tiene posiciones: llega ya en el orden en que va a salir.
Visor.dibujo({id: 'prioridad', nombre: 'Cola de prioridad', indices: true, vale: (v, inf) => inf.tipo === 'heap' && plana(v), alto,
  pinta: (L, v, ctx) => pintaCeldas(L, v, {...ctx, hl: {...ctx.hl, current: [], labels: {}}}, {vacio: '[ vacía ]', cabeza: i => i ? ['', GRIS] : ['sale ya', RC.frontier]})});

// Un número, un texto o unos pocos: {3, 2}, y también {{3, 2}, "EMPTY A"}.
const cabeEnUna = (x, hondo) => esSimple(x) || Array.isArray(x) && x.length < 5 && x.every(y => hondo === true ? esSimple(y) : cabeEnUna(y, true));
Visor.dibujo({id: 'mapa', nombre: 'Mapa', vale: v => v && typeof v === 'object' && !Array.isArray(v) && !('@' in v) && Object.values(v).every(cabeEnUna),
  alto: (v, W, inf) => { const k = v.orden || Object.keys(v); return medidas(k.map(x => v[x]), W, inf, k.map(x => corta(x, 9))).filas * FILA; },
  pinta: (L, v, ctx) => { const k = v.orden || Object.keys(v); pintaCeldas(L, k.map(x => v[x]), ctx, {claves: k, vacio: '{ vacío }', fondo: '#3b6ea5'}); }});

// La pila crece hacia arriba: el tope, siempre a la vista.
const HP = 26;
Visor.dibujo({id: 'pila', nombre: 'Pila', indices: true, vale: plana,
  alto(v, W, inf, ctx) { const n = (tramoVivo(v, inf, ctx.paso, ctx.pasos) || [0, v.length])[1]; return 16 + HP * Math.max(3, Math.min(8, n)) + (n > 8 ? 18 : 0); },
  pinta(L, v, {hl, info, paso, pasos}) {
    const [de, a] = tramoVivo(v, info, paso, pasos) || [0, v.length];
    v = v.slice(0, a);
    if (v.length <= de) return L.aviso('[ pila vacía ]');
    const n = v.length, hay = n - de, ven = Math.min(hay, 8), w = Math.min(150, L.W * 0.5), x = (L.W - w) / 2;
    for (let f = 0; f < ven; f++) {
      const i = n - 1 - f, y = 8 + f * HP, r = papel(hl, i), fondo = r && r !== 'current' ? RC[r] : CELDA;
      L.rect('r' + i, x, y, w, HP - 4, fondo, tienePapel(hl, i, 'current') ? {stroke: RC.frontier, 'stroke-width': 3} : {});
      L.texto('i' + i, x - 10, y + 16, i, GRIS, {'text-anchor': 'end', 'font-size': 11});
      L.texto('v' + i, x + w / 2, y + 16, corta(texto(v[i]), 16), tinta(fondo), {'font-size': 13, 'font-weight': 700});
      const lado = [f ? '' : '← tope', etiqueta(hl, i)].filter(Boolean).join(' ');
      if (lado) L.texto('e' + i, x + w + 8, y + 16, lado, RC.frontier, {'text-anchor': 'start', 'font-weight': 700});
    }
    if (hay > ven) L.texto('mas', L.W / 2, 8 + ven * HP + 13, 'y ' + (hay - ven) + ' más abajo', GRIS, {'font-size': 11});
  }});

// Alturas: histogramas, ordenaciones, ventanas.
Visor.dibujo({id: 'barras', nombre: 'Barras', indices: true,
  vale: (v, inf) => Array.isArray(v) && v.length > 1 && v.length <= 80 && !(inf && inf.casillas) && v.every(x => typeof x === 'number' || x === '¿?'), alto: () => 170,
  pinta(L, v, ctx) {
    const {hl, info} = ctx, crudo = v, dentro = deTrozo(info, ctx.paso, ctx.pasos);
    v = v.map(x => typeof x === 'number' ? x : 0);
    info.tope = Math.max(info.tope || 1, ...v.map(Math.abs));
    const cw = Math.min(56, (L.W - 12) / v.length), x0 = (L.W - cw * v.length) / 2, H = 112;
    v.forEach((y, i) => {
      const r = papel(hl, i), fondo = r && r !== 'current' ? RC[r] : dentro && !dentro(i) ? '#333350' : CELDA, h = Math.max(2, Math.abs(y) / info.tope * H), x = x0 + i * cw;
      L.rect('r' + i, x + 1, 18 + H - h, cw - 3, h, y < 0 ? '#c2517a' : fondo, {rx: 2, ...(tienePapel(hl, i, 'current') ? {stroke: RC.frontier, 'stroke-width': 3} : {})});
      if (cw >= 20) L.texto('v' + i, x + cw / 2 - 1, 13 + H - h, corta(texto(crudo[i]), Math.floor(cw / 7)), '#d4d4d4');
      if (cw >= 16) L.texto('i' + i, x + cw / 2 - 1, H + 33, i, GRIS, {'font-size': 11});
      const e = etiqueta(hl, i);
      if (e) L.texto('e' + i, x + cw / 2 - 1, H + 49, corta(e, sitioRotulo(i, cw, 0, v.length, q => etiqueta(hl, q))), RC.frontier, {'font-weight': 700});
    });
  }});
}
