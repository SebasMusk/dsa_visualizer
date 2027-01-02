/* retoques.js — «¿En qué línea está?»: el programa, cambiándole cada vez una cosa pequeña, hasta que salgan bien todos los casos.
 *
 * Los cambios los hace y los prueba el servidor (ver retoques/), por tandas. Aquí se cuenta cómo va. Primero se dice la línea; el cambio, solo si se
 * pide: encontrarlo uno es la mitad de aprender.
 */
const Retoques = (() => {
'use strict';
const $ = id => document.getElementById(id), FALLO = 'El visualizador no responde. ¿Sigue abierto en la terminal?';
let de, turno = 0, vistos = '';

const di = (...trozos) => $('l-dice').replaceChildren(...trozos);
const boton = (texto, clase, hace) => Object.assign(document.createElement('button'), {type: 'button', className: clase, textContent: texto, onclick: hace});
const casos = n => n === 1 ? 'sale lo que se espera' : 'pasan los ' + n + ' casos';
/** Un cambio: en qué línea, con un botón para ir y otro para ver cuál es. Delante va `nexo`, «O», «Y» o nada, y detrás lo que se consigue con él. */
function cambio(x, nexo, consigue) {
  const fila = document.createElement('div'), como = document.createElement('pre'), ir = boton('línea ' + x.linea, 'enlace', () => { $('d-linea').close(); de.ve(x.linea); });
  const ve = boton('Ver el cambio', 'enlace', () => { como.hidden = !como.hidden; ve.textContent = como.hidden ? 'Ver el cambio' : 'Taparlo'; });
  const donde = {vuelta: ' algo más al empezar cada vuelta del bucle de la ', entra: ' algo más al empezar la función de la ', delante: ' algo más justo antes de la ', detras: ' algo más justo detrás de la '}[x.donde];
  const hace = donde ? 'con' : 'cambiando';
  const p = document.createElement('p');
  p.append(nexo ? nexo + ' ' + hace : hace[0].toUpperCase() + hace.slice(1), donde || ' algo pequeño en la ', ir, ', ' + consigue + '. ', ve);
  como.hidden = true;
  const pon = (clase, texto) => como.append(Object.assign(document.createElement('span'), {className: clase, textContent: texto + '\n'}));
  if (x.pon) pon('mas', '+ ' + x.pon);
  else { pon('menos', '- ' + x.antes); if (x.luego) pon('mas', '+ ' + x.luego); }
  fila.append(p, como);
  return fila;
}
/** Los cambios con los que pasan todos. Si son los mismos que ya se ven, no se tocan: puede que se esté mirando uno. */
function salen(r) {
  const son = JSON.stringify([r.casos, r.sirven]);
  if (son === vistos) return;
  vistos = son;
  $('l-sirven').replaceChildren(...r.sirven.map((x, i) => cambio(x, i ? 'O' : '', casos(r.casos))));
}
/** Lo que hay de raro en el programa, aunque no se sepa qué línea falta: «línea 12: mejor vale siempre 0, ninguna línea le da otro valor». */
function pistas(van) {
  if (!van || !van.length) return [];
  const p = Object.assign(document.createElement('p'), {textContent: van.length > 1 ? 'Fíjate en esto:' : 'Fíjate en esto: '}), ir = x => boton('línea ' + x.linea, 'enlace', () => { $('d-linea').close(); de.ve(x.linea); });
  if (van.length === 1) { p.append(ir(van[0]), ', ' + van[0].dice + '.'); return [p]; }
  const ul = document.createElement('ul');
  for (const x of van) { const li = document.createElement('li'); li.append(ir(x), ', ' + x.dice + '.'); ul.append(li); }
  return [p, ul];
}
async function abre() {
  const mio = ++turno, d = de.actual(), pide = {lenguaje: d.lenguaje, codigo: d.codigo, ejercicio: d.ejercicio, casos: de.casos(), archivo: de.archivo()};
  $('l-sirven').replaceChildren(); vistos = ''; $('l-ojo').textContent = ''; di('Ejecutando el programa con todos los casos…');
  $('d-linea').showModal();
  let r, parece = '', casi = null;
  const busca = async mas => {
    r = {probados: 0};
    do {
      r = await de.pide('/api/linea', {...pide, ...mas, desde: r.probados}).catch(() => ({fallo: FALLO}));
      if (r.hay && !r.acaba && mio === turno) {
        di('Probando cambios pequeños: ' + r.probados + ' de ' + r.hay + '…');
        if (r.sirven.length) salen(r);                                                      // lo que ya hay, sin esperar a los demás
      }
    } while (r.hay && !r.acaba && mio === turno);
  };
  await busca({});
  const parecen = r.parecen || [];                                                        // un programa pegado: por sus casos se sabe qué ejercicio puede ser, y entonces se prueba también con los de ese
  for (const x of parecen) {
    if (mio !== turno || parece) break;
    await busca({archivo: x.archivo, uno: parecen.length > 1});
    if (r.hay && (r.sirven.length || r.dos)) parece = x.titulo;
    else if (r.hay && r.mejora && !casi) casi = {r, titulo: x.titulo};
  }
  if (parecen.length && !parece && mio === turno) {                                       // o no era ese ejercicio: solo con los casos que hay
    await busca({solo: true});
    if (casi && !(r.sirven || []).length && !r.dos) { r = casi.r; parece = casi.titulo; }
  }
  if (mio !== turno) return;
  if (!(r.sirven || []).length) { $('l-sirven').replaceChildren(); vistos = ''; }
  const con = parece ? 'Por tus casos, parece «' + parece + '»: he probado también con los de ese ejercicio. ' : '';
  if (r.bien) return di('Con estos casos sale bien: no hay nada que buscar.');
  if (!r.hay) return di(r.fallo || (r.no_compila || {}).mensaje || r.falta || 'Este programa no sé cambiarlo.');
  if (r.dos) {
    di(con + 'Con uno solo no se arregla: son dos cosas.');
    return $('l-sirven').replaceChildren(cambio(r.dos[0], '', 'pasan ' + r.dos[0].pasan + ' de los ' + r.casos + ' casos'), cambio(r.dos[1], 'Y además', casos(r.casos)));
  }
  if (r.mejora) {
    di(con + 'Con ningún cambio pequeño ' + casos(r.casos) + ', pero con uno pasan más que ahora. Ahí hay algo mal, y puede que no sea lo único.');
    return $('l-sirven').replaceChildren(cambio(r.mejora, '', 'pasan ' + r.mejora.pasan + ' de los ' + r.casos + ' casos, y ahora ' + r.mejora.pasaban), ...pistas(r.pistas));
  }
  if (!r.sirven.length) {
    $('l-sirven').replaceChildren(...pistas(r.pistas));
    return di('He probado ' + r.probados + ' cambios pequeños, y con ninguno ' + casos(r.casos) + '. Será algo que falta, o más de una cosa a la vez.');
  }
  di(con);
  salen(r);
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
