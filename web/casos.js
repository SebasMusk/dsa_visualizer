/* casos.js — los casos de prueba: varias entradas, cada una con la salida que se espera, y si el programa acierta.
 *
 * Se ve un caso cada vez, el que se dibuja; de los demás solo interesa si salen bien. No sabe nada del servidor:
 * editor.js le pasa lo que ha escrito el programa con cada entrada.
 */
const Casos = (() => {
'use strict';
const $ = id => document.getElementById(id), {esc, corta} = Visor.util, MAXIMO = 9;
let lista = [{entrada: '', esperada: ''}], cual = 0, dio = [], avisa = () => {}, muestra = '', alPlegar = () => {};

/** null si coinciden, dato a dato; si no, el primero que falla: {da, espera}. Los decimales, con un margen de una millonésima. */
function compara(da, espera) {
  const datos = s => (/^\s*\[/.test(s) ? s.replace(/\s+/g, '') : s).trim().split(/\s+/).filter(Boolean), a = datos(da), b = datos(espera);      // [0, 1] es [0,1]
  const igual = (x, y) => x === y || x !== undefined && y !== undefined && /^-?\d*\.?\d+(e-?\d+)?$/i.test(x) && /^-?\d*\.\d+(e-?\d+)?$/i.test(y) && Math.abs(x - y) <= 1e-6 * Math.max(1, Math.abs(y));
  for (let i = 0; i < Math.max(a.length, b.length); i++) if (!igual(a[i], b[i])) return {da: a[i], espera: b[i]};
  return null;
}
/** {bien: true, false o null si no se sabe, texto} */
function veredicto(i) {
  const c = lista[i], r = dio[i];
  if (!r) return {bien: null, texto: ''};
  if (r.error) return {bien: false, texto: r.error.linea ? 'Falla en la línea ' + r.error.linea : 'No se puede ejecutar'};
  if (r.juez) return r.juez.mal ? {bien: false, texto: r.juez.mal[0].toUpperCase() + r.juez.mal.slice(1)} : {bien: true, texto: 'Lo da por bueno'};
  if (!c.esperada.trim()) return {bien: null, texto: ''};
  if (!r.salida.trim()) return r.callado ? {bien: false, texto: 'No escribe nada'} : {bien: null, texto: 'Aún no escribe nada'};      // `callado`: tiene con qué, y no llega
  if (typeof r.pega === 'string') return r.pega ? {bien: false, texto: r.pega[0].toUpperCase() + r.pega.slice(1)} : {bien: true, texto: compara(r.salida, c.esperada) ? 'Vale: hay más de una respuesta' : 'Coincide'};
  const d = compara(r.salida, c.esperada), dato = x => '«' + corta(x, 24) + '»';
  return !d ? {bien: true, texto: 'Coincide'} : {bien: false, texto: d.da === undefined ? 'Falta ' + dato(d.espera) : d.espera === undefined ? 'Sobra ' + dato(d.da) : 'Sale ' + dato(d.da) + ' y se espera ' + dato(d.espera)};
}
const comoEs = l => l.pone ? 'pone «' + corta(l.pone, 24) + '»' : 'está en blanco';
/** Qué hay de más en un dato que no se ha podido leer, si es de lo que se queda al copiar: los títulos, las comas, «n = 3». */
function sobra(pone) {
  const p = (pone || '').trim();
  if (/^(?:sample |example )?(?:in|out)put|^(?:entrada|salida)\b/i.test(p)) return 'Parece el título del ejemplo: quítalo';
  if (/^[a-z_]\w*\s*[=:]/i.test(p)) return 'En la entrada van solo los datos, sin «' + /^\w+\s*[=:]/.exec(p)[0] + '»';
  const corchetes = /[[\](){}]/.test(p) && /\d/.test(p), comas = /\d\s*[,;](?:\s|$|[-+]?\d|[)\]}])/.test(p);
  return corchetes || comas ? 'Los datos van separados por espacios, sin ' + [corchetes && 'corchetes', comas && 'comas'].filter(Boolean).join(' ni ') : '';
}
/** Si el programa no ha podido leer algo, dónde: una frase para seguir a otra, en minúscula. '' si ha podido con todo. (Ver lectura.py.) */
function noLee(l) {
  if (l && 'mal' in l) return 'la línea ' + l.mal + ' de la entrada ' + comoEs(l) + (sobra(l.pone) ? '. ' + sobra(l.pone) : ', y el programa espera otra cosa');
  if (!l || !('falta' in l)) return '';
  const quien = l.falta ? 'la línea ' + l.falta : 'el programa', dato = '«' + corta(l.pone || l.grande || '', 24) + '»';
  if (l.pone) return quien + ' espera un número y en la entrada pone ' + dato + (/^[-+]?\d*\.\d*$/.test(l.pone) ? ', con decimales: ¿un double?' : sobra(l.pone) && '. ' + sobra(l.pone));
  if (l.grande) return quien + ' lee ' + dato + ', que no cabe en esa variable' + (/^[-+]?\d{10,18}$/.test(l.grande) ? ': ¿long long?' : '');
  return quien + ' quiere leer más y ya no queda nada en la entrada';
}
function leida(l) {
  if (!l) return ['', ''];
  if ('mal' in l) return ['La línea ' + l.mal + ' ' + comoEs(l), 'ojo'];
  if ('falta' in l) return [l.pone || l.grande ? 'Se para en «' + corta(l.pone || l.grande, 16) + '»' : l.falta ? 'Falta para la línea ' + l.falta : 'Falta algo', 'ojo'];
  return l.sobra ? ['Sin leer: «' + corta(l.sobra.split('\n')[0], 16) + '»' + (l.lineas > 1 ? ' y más' : ''), 'ojo'] : ['Leída entera', ''];
}
function pinta() {
  const vs = lista.map((_, i) => veredicto(i)), v = vs[cual], [lee, como] = leida(dio[cual] && dio[cual].lectura);
  $('leida').textContent = lee; $('leida').className = v.bien ? '' : como; $('leida').title = noLee(dio[cual] && dio[cual].lectura);
  $('caso-pliega').className = $('leida').className;                             // plegado, que se note que ahí hay algo que mirar
  $('pestanas').innerHTML = lista.map((_, i) => {
    const b = vs[i].bien, dice = b === null ? '' : b ? ': bien' : ': ' + vs[i].texto;
    return '<button type="button" role="tab" data-i="' + i + '" aria-selected="' + (i === cual) + '" class="' + (b === null ? '' : b ? 'bien' : 'falla') + '" title="' + esc('Caso ' + (i + 1) + dice) + '">' + (i + 1) + (b === null ? '' : b ? ' ✓' : ' ✗') + '</button>';
  }).join('');
  $('caso-menos').hidden = lista.length < 2; $('caso-mas').hidden = lista.length >= MAXIMO;
  for (const id of ['veredicto', 'v-juez']) { $(id).textContent = $(id).title = v.texto; $(id).className = v.bien === null ? '' : v.bien ? 'bien' : 'falla'; }      // si es interactivo, lo dice su juez
  return vs;
}
/** Esconde la entrada y la salida esperada, para que quepa más código, o las vuelve a enseñar. Los números de los casos se ven siempre. */
function pliega(si) {
  if ($('cajas').hidden === si) return;
  $('cajas').hidden = si; $('caso-pliega').setAttribute('aria-expanded', String(!si));
  $('caso-pliega').title = si ? 'Ver la entrada y la salida esperada' : 'Esconder la entrada y la salida esperada, y dejar más sitio al código';
  alPlegar(si);
}
function ve(i) { cual = i; $('entrada').value = lista[i].entrada; $('esperada').value = lista[i].esperada; pinta(); }
/** Al pegar el ejemplo de un enunciado con sus títulos, cada cosa va a su caja; si trae varios, cada uno a su caso. Lo que ya hubiera escrito no se pisa. */
function pegan(e) {
  const t = e.target, d = e.clipboardData, suyos = d && !$('caja-espera').hidden && Pegado.ejemplos(d.getData('text/plain'), d.getData('text/html')), c = lista[cual];
  if (!suyos) return;
  const solo = suyos.length > 1 || suyos[0].entrada && suyos[0].esperada ? '' : suyos[0].entrada ? 'entrada' : 'esperada';
  if (solo) {                                                                    // se ha copiado solo la entrada, o solo la salida
    const caja = $(solo);
    if (caja !== t && caja.value.trim()) return;
    caja.setRangeText(suyos[0][solo], caja.selectionStart, caja.selectionEnd, 'end');
    e.preventDefault(); caja.oninput(); return;
  }
  const cambia = t.id === 'entrada' && c.entrada.trim() && !t.selectionStart && t.selectionEnd === t.value.length;      // la ha elegido entera para poner otra
  if (cambia || !c.esperada.trim() && (!c.entrada.trim() || c.entrada === muestra)) { lista[cual] = suyos[0]; dio[cual] = null; }
  const esta = x => lista.findIndex(y => y.entrada.trim() === x.entrada);
  for (const x of suyos) if (esta(x) < 0 && lista.length < MAXIMO) lista.push(x);
  if (esta(suyos[0]) < 0) return;                                                // no cabía
  e.preventDefault(); ve(esta(suyos[0])); avisa(true);
}

/** `deMuestra`: la entrada del programa con el que se empieza, que no la ha escrito nadie. `plegado`: si la última vez se quedó así. */
function montar(alCambiar, deMuestra, plegado, cambiaDeSitio) {
  avisa = alCambiar; muestra = deMuestra;
  pliega(plegado); alPlegar = cambiaDeSitio;
  $('caso-pliega').onclick = () => pliega(!$('cajas').hidden);
  $('entrada').oninput = () => { lista[cual].entrada = $('entrada').value; delete lista[cual].hallado; dio[cual] = null; pinta(); avisa(true); };
  $('esperada').oninput = () => {
    const juez = dio[cual] && typeof dio[cual].pega === 'string';
    if (juez) delete dio[cual].pega;
    lista[cual].esperada = $('esperada').value; pinta(); avisa(juez);          // si solo hay que comparar, no hace falta volver a ejecutar
  };
  $('entrada').onpaste = $('esperada').onpaste = pegan;
  $('pestanas').onclick = e => { const b = e.target.closest('button'); if (b && +b.dataset.i !== cual) { ve(+b.dataset.i); avisa(true); } };
  $('caso-mas').onclick = () => { pliega(false); lista.push({entrada: '', esperada: ''}); ve(lista.length - 1); $('entrada').focus(); avisa(true); };
  $('caso-menos').onclick = () => { lista.splice(cual, 1); dio.splice(cual, 1); ve(Math.min(cual, lista.length - 1)); avisa(true); };
}
/** Cambia todos los casos. Acepta lo que haya guardado en el navegador, aunque esté mal. */
function pon(casos) {
  const s = x => typeof x === 'string' ? x : '';
  lista = (Array.isArray(casos) ? casos : []).slice(0, MAXIMO).map(c => ({entrada: s(c && c.entrada), esperada: s(c && c.esperada)}));
  if (!lista.length) lista = [{entrada: '', esperada: ''}];
  dio = []; ve(0);
}
/** Lo que ha escrito el programa: con el caso que se ve y con los demás, en orden. Devuelve cuántos bien y cuántos mal.
 * `pegas`: en el mismo orden, qué dice el juez de cada salida, si el problema admite varias respuestas. */
function recibe(suya, otras, pegas) {
  let k = 0;
  const con = (r, i) => r && pegas && typeof pegas[i] === 'string' ? {...r, pega: pegas[i]} : r || null;
  dio = lista.map((_, i) => i === cual ? con(suya, 0) : con((otras || [])[k++], k));
  return cuenta();
}
function cuenta() { const vs = pinta(); return {bien: vs.filter(v => v.bien === true).length, mal: vs.filter(v => v.bien === false).length}; }
/** Pone un caso más, encontrado aquí, y se queda en él. Si ya estaba, va a ese; si no cabe, en lugar de otro encontrado antes que de uno escrito. */
function mete(c) {
  let i = lista.findIndex(x => x.entrada.trim() === c.entrada.trim());
  if (i < 0) {
    if (lista.length >= MAXIMO) { const sobra = lista.findIndex(x => x.hallado), j = sobra < 0 ? lista.length - 1 : sobra; lista.splice(j, 1); dio.splice(j, 1); }
    i = lista.push({entrada: c.entrada, esperada: c.esperada, hallado: true}) - 1;
  }
  pliega(false); ve(i);
}
/** Rellena la salida que se espera en el caso que se ve. */
function espera(texto) { $('esperada').value = texto; $('esperada').oninput(); }
/** Qué tiene de malo lo que sale con el caso que se ve, o '' si está bien o no se sabe. */
const falla = () => { const v = veredicto(cual); return v.bien === false ? v.texto : ''; };
return {montar, pliega, pon, recibe, cuenta, compara, espera, mete, falla, noLee, actual: () => lista[cual], todos: () => lista, entrada: () => lista[cual].entrada, otras: () => lista.filter((_, i) => i !== cual).map(c => c.entrada),
        esperadas: () => [lista[cual], ...lista.filter((_, i) => i !== cual)].map(c => c.esperada)};
})();
