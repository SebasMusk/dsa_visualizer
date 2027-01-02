/* mide.js — «¿Cuánto tarda?»: el programa, con entradas cada vez más grandes.
 *
 * Las hace el mismo programa que en «Buscar un fallo», con todos los tamaños a la vez en n. Se va deprisa mientras no tarde nada, y luego
 * doblando, hasta llegar a TOPE o al segundo que suelen dar los jueces. De cuánto se multiplica el tiempo al doblar n sale cómo crece.
 * Como los jueces no prueban solo con datos al azar, al final se mide con los que suelen dar problemas: ordenados, todos iguales, un árbol en fila…
 */
const Mide = (() => {
'use strict';
const $ = id => document.getElementById(id), TOPE = 200000, SEGUNDO = 1000, FIABLE = 5, MAXIMO = 26, FILAS = 10, LETRAS = 8e6;      // FIABLE: con menos milisegundos, lo que se mide es ruido. LETRAS: lo más que ocupa una entrada
const PRIMERAS = [8, 12, 16, 20, 24, 28, 64, 256, 1024, 4096];                  // hasta 28, despacio: si prueba todos los subconjuntos, se nota ahí
const FALLO = 'El visualizador no responde. ¿Sigue abierto en la terminal?';
const FORMAS = {'ordenados': 'ya ordenados', 'al revés': 'de mayor a menor', 'iguales': 'todos iguales', 'en fila': 'unidos en fila', 'en estrella': 'unidos todos a uno'};      // las de generador.py
let de, turno = 0;

/** Con qué n se sigue, o 0 si ya se sabe bastante. `p`: lo medido, en orden: [{n, ms, letras}], con ms null si no ha llegado a acabar. */
function siguiente(p) {
  if (!p.length) return PRIMERAS[0];
  const bien = p.filter(x => x.ms !== null), [a, u] = [null, null, ...bien].slice(-2), mal = Math.min(...p.filter(x => x.ms === null).map(x => x.n), Infinity);
  if (!u || p.length >= MAXIMO || u.ms > .7 * SEGUNDO || u.n >= TOPE) return 0;
  if (mal <= 64) return mal - u.n > 1 ? u.n + (mal - u.n > 2 ? 2 : 1) : 0;              // con tan pocos ya no acaba: de dos en dos
  const cabe = n => !(a && u.letras * Math.pow(n / u.n, Math.log(u.letras / a.letras) / Math.log(u.n / a.n)) > LETRAS);      // un mapa de n × n ocupa mucho más que una lista
  const prisa = (u.ms < FIABLE || u.n < 28) && mal === Infinity && PRIMERAS.find(x => x > u.n);
  return [prisa, Math.min(TOPE, 2 * u.n)].find(n => n && n < mal && cabe(n)) || 0;
}
/** Cómo crece, por los que han tardado lo bastante para fiarse: {que: 'n²', veces: por cuánto se multiplica al doblar n}. null si no se sabe. */
function crece(p) {
  const base = Math.min(...p.filter(x => x.ms !== null).map(x => x.ms)), u = p.filter(x => x.ms !== null).map(x => ({n: x.n, ms: x.ms - base})).filter(x => x.ms >= FIABLE).slice(-4);
  if (u.length < 2) return null;
  const a = u[0], b = u[u.length - 1];
  if (b.n < 2 * a.n && b.n <= 64) {
    const uno = Math.pow(b.ms / a.ms, 1 / (b.n - a.n));                       // al sumar uno a n
    return uno < 1.2 ? null : {que: uno < 1.8 ? uno.toFixed(1).replace('.', ',') + 'ⁿ' : uno < 2.6 ? '2ⁿ' : uno < 3.6 ? '3ⁿ' : 'n!', veces: 0, uno};
  }
  const e = Math.log(b.ms / a.ms) / Math.log(b.n / a.n), veces = Math.pow(2, e);
  return {que: e < .3 ? '' : e < .75 ? '√n' : e < 1.4 ? 'n, o como n log n' : e < 1.72 ? 'n√n' : e < 2.6 ? 'n²' : e < 3.5 ? 'n³' : 'n' + '⁰¹²³⁴⁵⁶⁷⁸⁹'[Math.min(9, Math.round(e))], veces, e};
}
const numero = x => { const s = String(Math.round(x)); return s.length < 5 ? s : s.replace(/\B(?=(\d{3})+$)/g, '\u202f'); };      // 16 384, con un espacio fino
const redondo = x => { const p = Math.pow(10, Math.floor(Math.log10(x / 3))); return Math.floor(x / p) * p; };      // 143 210 → 140 000; 71 300 → 70 000
const veces = x => x < 3 ? x.toFixed(1).replace('.', ',').replace(',0', '') : String(Math.round(x));
const tiempo = ms => ms < 1.5 ? 'casi nada' : ms < 950 ? Math.round(ms) + ' ms' : (ms / 1000).toFixed(1).replace('.', ',') + ' s';
/** Con qué forma de los datos va mucho peor que al azar, que tarda `ms`. `formas`: [{forma, ms, por, roto}]. Vacío si con ninguna. */
function peor(formas, ms) {
  const cuanto = x => x.ms === null ? Infinity : x.ms, x = formas.reduce((a, b) => cuanto(b) > cuanto(a) ? b : a, {ms: 0});
  return cuanto(x) > Math.max(SEGUNDO / 10, 3 * ms) ? 'Con los datos ' + FORMAS[x.forma] + ', ' + (x.roto ? 'se rompe. ' + x.por : x.ms === null ? 'tarda más de 2 segundos.' : 'tarda ' + tiempo(x.ms) + ', ' + veces(x.ms / ms) + ' veces más.') : '';
}
/** Lo mismo, contado: [lo importante, por qué]. `peor`: si con otros datos va mucho peor. */
function dice(p, peor) {
  const bien = p.filter(x => x.ms !== null), u = bien[bien.length - 1], c = crece(p), mal = p.find(x => x.ms === null);
  if (!u) return [(p[0].roto ? 'Se rompe ya con n = ' : 'No acaba ni con n = ') + numero(p[0].n), p[0].por];
  const porque = !c || !c.que ? 'Lo que tarda apenas depende de n.' : (c.veces ? 'Al doblar n, tarda ' + veces(c.veces) : 'Por cada uno que se suma a n, tarda ' + veces(c.uno)) + ' veces más: crece como ' + c.que + '.';
  if (mal && mal.roto) return ['Con n = ' + numero(mal.n) + ' se rompe', mal.por];
  if (u.n >= TOPE && u.ms < SEGUNDO) return ['Con n = ' + numero(u.n) + ' tarda ' + tiempo(u.ms) + (peor ? ', pero no siempre' : u.ms < SEGUNDO / 3 ? ': da tiempo de sobra' : ': va justo'), porque];
  if (!c) return mal ? ['Con n = ' + numero(mal.n) + ' ya tarda más de 2 segundos', 'Con n = ' + numero(u.n) + ', ' + tiempo(u.ms) + '.'] : ['Con n = ' + numero(u.n) + ' tarda ' + tiempo(u.ms), 'No se han podido hacer entradas más grandes.'];
  const cabe = c.veces ? u.n * Math.pow(SEGUNDO / u.ms, 1 / Math.max(c.e, .3)) : u.n + Math.log(SEGUNDO / u.ms) / Math.log(c.uno);
  return cabe >= TOPE ? ['Hasta n = ' + numero(TOPE) + ', cabe en un segundo', porque] : ['En un segundo da tiempo hasta n = ' + numero(cabe < 100 ? cabe : redondo(cabe)) + ', más o menos', porque];
}

const fila = (de, x) => '<tr><th scope="row">' + de + '</th><td><i style="width:' + (x.ms === null ? 100 : Math.max(.4, Math.min(100, x.ms / SEGUNDO * 100))).toFixed(1) + '%" class="' + (x.ms === null || x.ms > SEGUNDO ? 'tarde' : x.ms > SEGUNDO / 3 ? 'justo' : '') + '"></i></td><td>'
  + (x.ms === null ? (x.roto ? 'se rompe' : 'más de 2 s') : tiempo(x.ms)) + '</td></tr>';
function pinta(p, titulo, porque) {
  $('m-titulo').textContent = titulo || 'Midiendo…'; $('m-porque').textContent = porque || ''; $('m-tabla').hidden = $('m-tam').hidden = !p.length;
  $('m-barras').innerHTML = p.slice(-FILAS).map(x => fila(numero(x.n), x)).join('');
}
const razon = e => e.linea ? 'Línea ' + e.linea + ': ' + e.mensaje.charAt(0).toLowerCase() + e.mensaje.slice(1) : e.mensaje.charAt(0).toUpperCase() + e.mensaje.slice(1);
const medida = (n, r) => ({n, ms: r.ms, letras: r.letras, ...(r.error ? {por: razon(r.error), roto: !/^time/i.test(r.error.tipo)} : {})});
async function abre() {
  const d = de.actual(), mio = ++turno, cerrado = () => mio !== turno || !$('d-mide').open, p = [], enOrden = () => p.slice().sort((a, b) => a.n - b.n);
  const con = (n, mas) => de.pide('/api/medir', {lenguaje: d.lenguaje, codigo: d.codigo, entrada: d.entrada, genera: (d.busca || {}).genera, n, ...mas}).catch(() => ({fallo: FALLO}));
  $('m-otra').textContent = $('m-peor').textContent = $('m-formas').innerHTML = ''; $('m-tabla2').hidden = true; pinta(p);
  $('d-mide').showModal();
  for (let n = siguiente(p); n; n = siguiente(p)) {
    const r = await con(n);
    if (cerrado()) return;                                                    // el aviso de que se ha cerrado puede tardar: se mira
    if (r.no_compila || r.fallo || r.falta) { $('d-mide').close(); return de.falla(r); }
    if (r.fija) return pinta(p, 'Con la entrada que hay ' + (r.error ? 'no acaba bien' : 'tarda ' + tiempo(r.ms)), r.error ? razon(r.error) : 'No sé hacer otras más grandes. Se puede escribir cómo son, y medir otra vez.');
    if (r.mal) { if (p.length > 1) break; return pinta(p, 'No se puede hacer una entrada con n = ' + n, r.mal); }
    p.push(medida(n, r));
    pinta(enOrden());
    if (p[p.length - 1].roto) break;
  }
  const bien = enOrden().filter(x => x.ms !== null), u = bien[bien.length - 1], v = bien.filter(x => x.ms < SEGUNDO / 3).pop(), formas = [];
  for (const forma of v ? Object.keys(FORMAS) : []) {
    const r = await con(v.n, {forma});
    if (cerrado()) return;
    if (r.ms === undefined) continue;                                         // no tiene nada que se pueda poner así
    formas.push({forma, ...medida(v.n, r)});
    $('m-cuantos').textContent = 'Con n = ' + numero(v.n) + ', y los datos…'; $('m-tabla2').hidden = false;
    $('m-formas').innerHTML = formas.map(x => fila(FORMAS[x.forma], x)).join('');
  }
  $('m-peor').textContent = v ? peor(formas, v.ms) : '';
  pinta(enOrden(), ...dice(enOrden(), $('m-peor').textContent));
  if (!d.conSolucion || !u) return;
  const {ms} = await con(u.n, {solucion: d.conSolucion});                       // para saber si se puede hacer mejor, sin contar cómo
  if (!cerrado() && ms) $('m-otra').textContent = 'La solución del ejercicio, con n = ' + numero(u.n) + ', tarda ' + tiempo(ms) + '. La tuya, ' + tiempo(u.ms) + '.';
}
/** `con`: lo mismo que Busca.montar. */
function montar(con) {
  de = con;
  $('caso-mide').onclick = abre;
  $('m-como').onclick = () => { $('d-mide').close(); $('caso-busca').click(); };
  $('d-mide').onclose = () => { turno++; };
}
return {montar, siguiente, crece, dice, peor};
})();
