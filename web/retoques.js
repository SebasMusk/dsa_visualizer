/* retoques.js — «¿En qué línea está?»: el programa, cambiándole cada vez una cosa pequeña, hasta que salgan bien todos los casos.
 *
 * Los cambios los hace y los prueba el servidor (ver retoques/), por tandas. Aquí se cuenta cómo va. Primero se dice la línea; el cambio, solo si se
 * pide: encontrarlo uno es la mitad de aprender.
 */
const Retoques = (() => {
'use strict';
const $ = id => document.getElementById(id), FALLO = 'El visualizador no responde. ¿Sigue abierto en la terminal?';
let de, turno = 0;

const di = (...trozos) => $('l-dice').replaceChildren(...trozos);
const boton = (texto, clase, hace) => Object.assign(document.createElement('button'), {type: 'button', className: clase, textContent: texto, onclick: hace});
const casos = n => n === 1 ? 'sale lo que se espera' : 'pasan los ' + n + ' casos';
/** Una línea en la que se puede arreglar, con un botón para ir y otro para ver cómo. */
function sirve(x, i, n) {
  const fila = document.createElement('div'), como = document.createElement('pre'), ir = boton('línea ' + x.linea, 'enlace', () => { $('d-linea').close(); de.ve(x.linea); });
  const ve = boton('Ver el cambio', 'enlace', () => { como.hidden = !como.hidden; ve.textContent = como.hidden ? 'Ver el cambio' : 'Taparlo'; });
  const donde = {vuelta: ' algo más al empezar cada vuelta del bucle de la ', delante: ' algo más justo antes de la ', detras: ' algo más justo detrás de la '}[x.donde];
  const frase = donde ? [i ? 'O con' : 'Con', donde, ir] : [i ? 'O cambiando' : 'Cambiando', ' algo pequeño en la ', ir];
  const p = document.createElement('p');
  p.append(...frase, ', ' + casos(n) + '. ', ve);
  como.hidden = true;
  const pon = (clase, texto) => como.append(Object.assign(document.createElement('span'), {className: clase, textContent: texto + '\n'}));
  if (x.pon) pon('mas', '+ ' + x.pon);
  else { pon('menos', '- ' + x.antes); if (x.luego) pon('mas', '+ ' + x.luego); }
  fila.append(p, como);
  return fila;
}
async function abre() {
  const mio = ++turno, d = de.actual(), pide = {lenguaje: d.lenguaje, codigo: d.codigo, ejercicio: d.ejercicio, casos: de.casos(), archivo: de.archivo()};
  $('l-sirven').replaceChildren(); $('l-ojo').textContent = ''; di('Ejecutando el programa con todos los casos…');
  $('d-linea').showModal();
  let r = {probados: 0};
  do {
    r = await de.pide('/api/linea', {...pide, desde: r.probados}).catch(() => ({fallo: FALLO}));
    if (mio !== turno) return;
    if (r.hay && !r.acaba) di('Probando cambios pequeños: ' + r.probados + ' de ' + r.hay + '…');
  } while (r.hay && !r.acaba);
  if (r.bien) return di('Con estos casos sale bien: no hay nada que buscar.');
  if (!r.hay) return di(r.fallo || (r.no_compila || {}).mensaje || r.falta || 'Este programa no sé cambiarlo.');
  if (!r.sirven.length) return di('He probado ' + r.probados + ' cambios pequeños, y con ninguno ' + casos(r.casos) + '. Será algo que falta, o más de una cosa a la vez.');
  di();
  $('l-sirven').replaceChildren(...r.sirven.map((x, i) => sirve(x, i, r.casos)));
  const pocos = 'Con ' + (r.casos === 1 ? 'un solo caso' : 'tan pocos casos') + ' puede ser casualidad', hay = r.lineas - r.sirven.length;
  $('l-ojo').textContent = hay > 0 ? 'Y hay ' + (hay === 1 ? 'otra línea' : 'otras ' + hay + ' líneas') + ' en las que también valdría cambiar algo. ' + pocos + ': pon alguno más para saber cuál es.'
    : r.casos < 5 ? pocos + ': con más, es más seguro.' : r.sirven.length > 1 ? 'Basta con uno de ellos.' : '';
}
/** `con`: lo mismo que Busca.montar, y además casos() → [[entrada, esperada], …], archivo(): el ejercicio que se está resolviendo, y ve(línea). */
function montar(con) {
  de = con;
  $('caso-linea').onclick = abre;
  $('d-linea').onclose = () => { turno++; };
}
return {montar};
})();
