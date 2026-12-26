/* Dibuja todos los pasos de unas trazas sin navegador: `node tests/visor.js trazas.json`.
 * Lo que sale por la salida estándar lo comprueba test_visor.py. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const WEB = path.join(__dirname, '..', 'web');
const mundo = vm.createContext({document: {getElementById: () => null}, console});
const lee = f => new vm.Script(fs.readFileSync(f, 'utf8'), {filename: f}).runInContext(mundo);
lee(path.join(WEB, 'colocar.js'));
lee(path.join(WEB, 'cuentas.js'));
lee(path.join(WEB, 'lupa.js'));
lee(path.join(WEB, 'preguntas.js'));
lee(path.join(WEB, 'valores.js'));
lee(path.join(WEB, 'visor.js'));
lee(path.join(WEB, 'marcas.js'));
for (const f of fs.readdirSync(path.join(WEB, 'dibujos')).sort()) if (f.endsWith('.js')) lee(path.join(WEB, 'dibujos', f));
const Visor = vm.runInContext('Visor', mundo);

// Un lienzo que no pinta: apunta lo que le piden y se queja de las coordenadas imposibles.
class Falso {
  constructor(W, H) { this.W = W; this.H = H; this.n = 0; this.mal = []; this.nodos = []; this.aristas = []; this.textos = []; this.rotulos = []; }
  ve(id, o) { this.n++; for (const [k, v] of Object.entries(o)) if (v === undefined || typeof v === 'number' && !Number.isFinite(v) || /NaN|undefined|Infinity/.test(String(v))) this.mal.push(id + '.' + k + ' = ' + v); }
  pon(tag, id, a, txt) { this.ve(id, a); if (txt !== undefined) this.ve(id, {txt}); }
  rect(id, x, y, w, h, relleno, mas) { this.ve(id, {x, y, w, h, relleno, ...mas}); if (y + h > this.H + 1 || x < -1 || x + w > this.W + 1) this.mal.push(id + ' se sale'); }
  texto(id, x, y, txt, color, mas) { this.ve(id, {x, y, txt, color, ...mas}); if (id === 'giro') this.giro = txt; if (id[0] === 'v') this.textos.push(String(txt)); if (/^[fi]\d+$/.test(id)) this.rotulos.push(String(txt)); }
  linea(id, x1, y1, x2, y2, color, mas) { this.ve(id, {x1, y1, x2, y2, color, ...mas}); }
  capa() { return null; }
  aviso(txt) { this.ve('aviso', {txt}); }
  red(nodos, aristas) {
    this.nodos = nodos; this.aristas = aristas; this.rotulos = nodos.map(n => String((n.lineas || [n.texto])[0]));
    for (const {id, x, y, r, w, h, relleno} of nodos) {
      this.ve('nodo ' + id, w ? {x, y, w, h, relleno} : {x, y, r, relleno});
      if (y + (r || h / 2) > this.H + 1 || x - (r || w / 2) < -1 || x + (r || w / 2) > this.W + 1) this.mal.push('nodo ' + id + ' se sale');
    }
    for (const e of aristas) this.ve('arista ' + e.id, {a: e.a, b: e.b});
  }
}
// Nodos redondos que se pisan.
function choques(ns) {
  let n = 0;
  for (let i = 0; i < ns.length; i++) for (let j = 0; j < i; j++) if (ns[i].r && ns[j].r && Math.hypot(ns[i].x - ns[j].x, ns[i].y - ns[j].y) < ns[i].r + ns[j].r - 1) n++;
  return n;
}

const DIBUJOS = new Map(Visor.dibujos().map(d => [d.id, d])), res = {};
for (const [nombre, traza] of process.argv[2] === '--dibujos' ? [] : Object.entries(JSON.parse(fs.readFileSync(process.argv[2], 'utf8')))) {
  const r = res[nombre] = {mal: [], choques: 0, usados: {}, pintado: 0};
  Visor.prepara(traza); Visor.mira();
  const pasos = Visor.pasos();
  for (const W of [380, 760]) for (let i = 0; i < pasos.length; i++) for (const q of Visor.examina(i, W)) {
    const d = DIBUJOS.get(q.tipo), ctx = q.ctx;
    try {
      if (d.html) {
        const div = {innerHTML: '', lastChild: {}, querySelector: () => null};
        d.pinta(div, q.valor, ctx);
        r.usados[q.tipo] = 1; r.pintado++;
        if (!div.innerHTML || /NaN|undefined|Infinity/.test(div.innerHTML)) r.mal.push('paso ' + i + ', ' + q.nombre + ' (' + q.tipo + '): ' + div.innerHTML.slice(0, 80));
        continue;
      }
      const H = d.alto(q.valor, W, ctx.info, ctx), L = new Falso(W, H);
      if (!(H > 0 && H < 5000)) L.mal.push('alto = ' + H);
      d.pinta(L, q.valor, ctx);
      r.usados[q.tipo] = (r.usados[q.tipo] || 0) + 1; r.pintado += L.n; r.choques += choques(L.nodos);
      if (i === pasos.length - 1 && L.nodos.length) (r.redes = r.redes || {})[q.nombre] = L.aristas.map(e => e.a + '>' + e.b + (e.texto ? ' ' + e.texto : '') + (e.tenue ? ' …' : ''));      // con qué acaba
      if (i === pasos.length - 1 && L.textos.length) (r.textos = r.textos || {})[q.nombre] = L.textos;
      if (i === pasos.length - 1 && L.rotulos.length) (r.rotulos = r.rotulos || {})[q.nombre] = L.rotulos;      // cómo se llama cada fila, cada casilla o cada nodo
      if (W === 760 && L.giro && (r.giros = r.giros || [])[r.giros.length - 1] !== L.giro) r.giros.push(L.giro);      // hacia dónde se gira en cada producto vectorial
      if (W === 760 && traza.colores && L.nodos.length) ((r.colores = r.colores || {})[q.nombre] = r.colores[q.nombre] || []).push(Object.fromEntries(L.nodos.map(n => [(n.lineas || [n.texto])[0], n.relleno])));
      for (const m of L.mal.slice(0, 2)) r.mal.push('paso ' + i + ', ' + q.nombre + ' (' + q.tipo + ', ' + W + ' px): ' + m);
    } catch (e) { r.mal.push('paso ' + i + ', ' + q.nombre + ' (' + q.tipo + '): ' + e.stack.split('\n').slice(0, 3).join(' ')); }
    if (r.mal.length > 6) break;
  }
  if (traza.marcas) r.marcas = pasos.map((p, i) => ({linea: p.linea, aqui: p.fin ? 0 : p.aqui, ...Object.fromEntries(Visor.examina(i, 760).map(q => [q.nombre, q.ctx.hl]))}));
  if (traza.trozos) r.trozos = pasos.map((p, i) => ({aqui: p.fin ? 0 : p.aqui, ...Object.fromEntries(Visor.examina(i, 760).flatMap(q => {      // qué casillas no están apagadas
    const dentro = Visor.util.deTrozo(q.ctx.info, p, pasos);
    return dentro ? [[q.nombre, q.valor.map((_, k) => k).filter(dentro)]] : [];
  }))}));
  const rr = Visor.examina(pasos.length - 1, 760).find(q => q.tipo === 'rango');      // una búsqueda binaria en la respuesta: por dónde ha ido
  if (rr) r.rango = {...rr.valor.cfg, filas: rr.valor.filas.map(f => [f.lo, f.hi, ...f.mids || [], f.sale]), acaba: [rr.valor.act.lo, rr.valor.act.hi], ans: rr.valor.ans};
  const vv = Visor.examina(pasos.length - 1, 760).find(q => q.tipo === 'vueltas');      // la tabla de un bucle, cuando solo hay números
  if (vv) r.tabla = [vv.valor.nombres, ...vv.valor.filas.map(p => vv.valor.nombres.map(n => p.vars[n]))];
  r.llamadas = pasos.filter(p => p.llamada).map(p => Visor.util.seLee(p.llamada));
  r.vistas = Visor.vistas();
  r.pista = Visor.pista();
  r.valores = Visor.valores(pasos.length - 1, 200);
  if (traza.contesta) {                       // lo que se pregunta si se va contestando así: 'bien' o 'mal'
    const E = Visor.examen();
    r.examen = [];
    for (let i = 1; i < pasos.length; i++) {
      const q = E.antesDe(i);
      if (!q) continue;
      const dice = traza.contesta === 'mal' ? '' : typeof q.vale[0] === 'boolean' ? q.vale[0] : q.vale.join(' ');
      r.examen.push([traza.codigo[q.linea - 1].trim(), q.tipo, q.que || '', q.vale.map(String).join(' ')]);
      if (E.contesta(q, dice) !== (traza.contesta === 'bien')) r.mal.push('No se da por ' + traza.contesta + ' ' + dice + ' en ' + JSON.stringify(q));
    }
  }
  if (traza.lupa) {
    r.lupa = pasos.map(p => [p.tras, Visor.lupa(p)]).filter(x => x[1]);
    r.decide = traza.pasos.flatMap((q, i) => (q.si || []).map(([l, si]) => [l, Visor.decision(l, i), si ? '✓' : '✗']));
  }
}
console.log(JSON.stringify(process.argv[2] === '--dibujos' ? [...DIBUJOS.values()].map(d => ({id: d.id, nombre: d.nombre, interno: !!d.interno})) : res));
