/* mios.js — lo que se escribe, guardado en este navegador: abrir un ejercicio nunca hace perder nada.
 *
 * Un programa es {id, lenguaje, codigo, casos, ejercicio, cuando, nombre: el de su archivo, si se escribía en otro editor}. Cada uno va en su clave, para no reescribirlos
 * todos con cada tecla, y `viz.mios` los ordena: primero, el último que se ha tocado. No sabe nada de la página.
 */
const Mios = (() => {
'use strict';
const MAXIMO = 100, clave = id => 'viz.mio.' + id;
const lee = k => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } };
const indice = () => { const x = lee('viz.mios'); return Array.isArray(x) ? x.filter(i => typeof i === 'string') : []; };
const texto = x => typeof x === 'string' ? x : '';

function borra(id) {
  const d = lee(clave(id));
  try { localStorage.removeItem(clave(id)); localStorage.setItem('viz.mios', JSON.stringify(indice().filter(x => x !== id))); } catch (e) { /* modo privado */ }
  return d;
}
/** Guarda un programa y lo pone el primero. Si no cabe, se van los más antiguos. */
function guarda(d) {
  for (;;) {
    const ids = indice();
    try {
      localStorage.setItem(clave(d.id), JSON.stringify({...d, cuando: Date.now()}));
      if (ids[0] !== d.id) localStorage.setItem('viz.mios', JSON.stringify([d.id, ...ids.filter(x => x !== d.id)]));
      if (ids.length <= MAXIMO) return true;
      borra(ids[ids.length - 1]);
    } catch (e) {
      const viejo = ids.filter(x => x !== d.id).pop();
      if (!viejo) return false;
      borra(viejo);
    }
  }
}
/** Todos, del más reciente al más antiguo. */
const todos = () => indice().map(id => lee(clave(id))).filter(d => d && typeof d === 'object' && texto(d.codigo) && texto(d.id));

/** El nombre del ejercicio o el primer comentario: lo que se pondría de título. '' si no hay de dónde sacarlo. */
function titulo(d) {
  if (d.ejercicio && texto(d.ejercicio.titulo)) return d.ejercicio.titulo;
  if (texto(d.nombre)) return d.nombre;
  const m = /^[ \t]*(?:#(?!\s*(?:include|define|pragma|undef|if|ifdef|ifndef|else|elif|endif)\b)|\/\/)[ \t]*(\S.{2,})$/m.exec(d.codigo);
  return m ? m[1].trim() : '';
}
/** La primera línea que dice algo de un programa sin título: ni includes ni plantilla. */
const muestra = d => (d.codigo.split('\n').map(l => l.trim()).find(l => l && !/^(#|\/\/|using\b|import\b|from\b|typedef\b|int main|void solve|def (main|solve)|ios|cin\.tie|[{}]+;?$)/.test(l)) || '');
const nuevo = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
return {todos, guarda, borra, titulo, muestra, nuevo};
})();
