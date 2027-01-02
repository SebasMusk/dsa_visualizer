/* galeria.js — la lista de soluciones y, al abrir una, su animación. */
(() => {
'use strict';
const $ = id => document.getElementById(id), {esc} = Visor.util, trazas = new Map();
let I = {soluciones: [], nombres: {}, temas: [], niveles: {}, saber: {}}, filtro = '', abierta = null;
const JUEZ = u => { try { return new URL(u).hostname.replace(/^(www|open)\./, ''); } catch (e) { return ''; } };
const lenguaje = s => s.lenguaje === 'cpp' ? 'C++' : 'Python';
const llano = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const segura = u => /^https:\/\//.test(u) ? esc(u) : '';

/** Las trazas de un tema van juntas en un archivo por lenguaje. */
async function traza(id) {
  const {tema, lenguaje: l} = I.soluciones.find(s => s.id === id), donde = tema + '-' + l;
  if (!trazas.has(donde)) trazas.set(donde, fetch('datos/' + encodeURIComponent(donde) + '.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }));
  return (await trazas.get(donde))[id];
}
/** Un ejercicio está en uno o en los dos lenguajes: de cada uno, la primera de estas soluciones. */
const unaDeCada = v => [...new Map([...v].reverse().map(s => [s.grupo, s])).values()].reverse();
const enLosDos = s => I.soluciones.filter(x => x.grupo === s.grupo);
// Las miniaturas se dibujan cuando están a punto de verse, con el mismo código que la animación.
const vigia = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { vigia.unobserve(e.target); mini(e.target); } }, {rootMargin: '300px'});
async function mini(caja) {
  try {
    const t = await traza(caja.dataset.id), svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    if (abierta) return vigia.observe(caja);                  // no se toca el visor mientras está en uso
    if (Visor.miniatura(t, svg, 400)) caja.replaceChildren(svg);
  } catch (e) { /* sin miniatura, la tarjeta sigue sirviendo */ }
}

function pinta() {
  const q = llano($('busca').value.trim()), nombreTema = Object.fromEntries(I.temas);
  const v = unaDeCada(I.soluciones.filter(s => (!filtro || s.etiquetas.includes(filtro) || s.lenguaje === filtro) &&
    llano([s.titulo, s.original, s.autor, s.archivo, lenguaje(s), nombreTema[s.tema], ...s.etiquetas.map(e => I.nombres[e])].join(' ')).includes(q)));
  const tarjeta = s => '<li><a href="#' + esc(s.id) + '"><div class="mini" data-id="' + esc(s.id) + '"></div><h3>' + esc(s.titulo) + '</h3><p><i class="nivel n' + s.nivel + '">' + esc(I.niveles[s.nivel] || '') + '</i><br>' +
    esc([enLosDos(s).map(lenguaje).join(' y '), s.etiquetas.map(e => I.nombres[e] || e).join(', ')].filter(Boolean).join(': ')) + (s.autor === 'ejemplo' ? '' : '<br>de ' + esc(s.autor)) + '</p></a></li>';
  const grupos = I.temas.map(([id, nombre]) => [id, nombre, v.filter(s => s.tema === id)]).filter(g => g[2].length);
  $('tarjetas').innerHTML = grupos.map(([id, nombre, suyas]) => '<section data-t="' + esc(id) + '"><h2>' + esc(nombre) + '</h2>' + (q || filtro ? '' : (I.saber[id] || []).map(p => '<p class="saber">' + esc(p).replace(/`([^`]+)`/g, '<code>$1</code>') + '</p>').join('')) + '<ul>' + suyas.map(tarjeta).join('') + '</ul></section>').join('');
  $('temas').innerHTML = grupos.map(([id, nombre, suyas]) => '<button type="button" data-t="' + esc(id) + '">' + esc(nombre) + '<i>' + suyas.length + '</i></button>').join('');
  $('nada').hidden = v.length > 0;
  document.querySelectorAll('.mini').forEach(m => vigia.observe(m));
}
function chips() {
  const n = {}, de = {};
  for (const s of I.soluciones) for (const e of [...s.etiquetas, s.lenguaje]) (de[e] = de[e] || new Set()).add(s.grupo);
  for (const e in de) n[e] = de[e].size;
  const orden = [...Object.keys(n).filter(e => e !== 'cpp' && e !== 'python').sort((a, b) => n[b] - n[a]), 'cpp', 'python'].filter(e => n[e]);
  $('chips').innerHTML = orden.map(e => '<button type="button" data-e="' + esc(e) + '" aria-pressed="' + (e === filtro) + '">' + esc(e === 'cpp' ? 'C++' : e === 'python' ? 'Python' : I.nombres[e] || e) + '<i>' + n[e] + '</i></button>').join('');
}
$('chips').onclick = e => { const b = e.target.closest('button'); if (b) { filtro = filtro === b.dataset.e ? '' : b.dataset.e; chips(); pinta(); } };
$('busca').oninput = pinta;
$('temas').onclick = e => { const b = e.target.closest('button'); if (b) document.querySelector('section[data-t="' + b.dataset.t + '"]').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); };

async function abre() {
  const id = decodeURIComponent(location.hash.slice(1)), s = I.soluciones.find(x => x.id === id);
  Visor.parar();
  abierta = s || null;
  $('indice').hidden = !!s; $('detalle').hidden = !s;
  if (!s) { document.title = 'Galería del visualizador'; document.querySelectorAll('.mini:empty').forEach(m => vigia.observe(m)); return; }
  $('d-titulo').textContent = s.titulo;
  const van = unaDeCada(I.soluciones), queViene = van[van.findIndex(x => x.grupo === s.grupo) + 1], sigue = queViene && (enLosDos(queViene).find(x => x.lenguaje === s.lenguaje) || queViene);
  $('d-lenguajes').innerHTML = enLosDos(s).map(x => '<a href="#' + esc(x.id) + '"' + (x === s ? ' aria-current="true"' : '') + '>' + lenguaje(x) + '</a>').join('');
  $('d-sigue').hidden = !sigue;
  if (sigue) { $('d-sigue').href = '#' + encodeURIComponent(sigue.id); $('d-sigue').title = sigue.titulo; }
  $('d-datos').innerHTML = [s.autor === 'ejemplo' ? 'Ejemplo del proyecto' : 'De <a href="https://github.com/' + encodeURIComponent(s.autor) + '">' + esc(s.autor) + '</a>',
    segura(s.problema) && '<a href="' + segura(s.problema) + '">Enunciado en ' + esc(JUEZ(s.problema)) + (s.original ? ': ' + esc(s.original) : '') + '</a>',
    '<a href="https://github.com/' + esc(I.repo) + '/blob/main/corpus/' + encodeURIComponent(s.archivo) + '">Ver o corregir en GitHub</a>'].filter(Boolean).join('. ') + '.';
  $('d-idea').textContent = s.idea || ''; $('d-idea').hidden = !s.idea;
  scrollTo(0, 0);
  try {
    const t = await traza(id);
    if (abierta !== s) return;
    $('d-entrada').textContent = t.entrada; $('d-ent').hidden = !t.entrada.trim();
    Visor.cargar(t);
  } catch (e) { $('right').innerHTML = '<div class="nodata">No se ha podido cargar esta solución.</div>'; }
}
Visor.montar({});
addEventListener('hashchange', abre);
fetch('datos/indice.json').then(r => r.json()).then(d => { I = d; chips(); pinta(); abre(); })
  .catch(() => { $('nada').hidden = false; $('nada').textContent = 'No se ha podido cargar la galería.'; });
})();
