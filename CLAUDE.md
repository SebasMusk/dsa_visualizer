# Para trabajar en este proyecto

Visualizador de programas de C++ y Python para programación competitiva. Lee primero `README.md`
(qué hace), `docs/por_dentro.md` (qué hay en cada archivo) y `docs/formato_traza.md` (lo que une los trazadores con el visor).

## Órdenes

```
python3 app.py                               # el editor, en http://127.0.0.1:8765
source .venv/bin/activate                    # para las pruebas; app.py, contribuir.py y galeria.py lo usan solos
python3 -m unittest                          # todas las pruebas (un cuarto de hora)
python3 -m unittest tests.test_cpp           # solo las de C++
python3 contribuir.py                        # ejecuta y comprueba todo corpus/
python3 contribuir.py --arregla corpus/*     # vuelve a escribir señales y salidas
python3 contribuir.py --animaciones=ver.html corpus/x.cpp    # cómo se ven, en un archivo que se abre solo
python3 -m vistas.aprender                   # cuánto aciertan las reglas y el modelo
```

## Reglas

- **El código del usuario no se toca ni se le pide que cambie.** Si un programa no se dibuja bien,
  se arregla el trazador, no el programa.
- **Nada por nombres si se puede saber por el código.** Qué es una estructura se decide en
  `vistas/hechos.py` y `vistas/reglas.py` mirando qué hace el programa con ella.
- **Las constantes de los concursos no estorban.** De un bucle de un millón de vueltas se ven unas
  pocas (`empieza` en `cpp/viz.cpp`, `_tighten` en `instrumentor.py`) y de un array de 200005, lo que
  se usa (`vistas/recorte.py`).
- **Una estructura hecha con varias listas** (`head`/`nxt`/`to`, `izq`/`der`) se reconoce en
  `hechos._repartidas` y se monta en `vistas/juntas.py`: el visor no sabe que no eran punteros. Y al
  revés: un puntero a algo que no es un nodo, como `Edge*`, se cambia por lo que lleva dentro en `vistas/plegar.py`.
- **Un aviso de más es peor que uno de menos.** Los despistes que no dan error (`avisos/`) no pueden salir en un
  programa que está bien: en el corpus no hay ninguno, y `contribuir.py` lo comprueba. Cada regla nueva, con un
  caso en el que avisa y otro parecido en el que no, en `tests/test_avisos.py`.
- **El visor solo conoce la traza.** Nada de Python ni de C++ en `web/`. Lo que falte se añade al
  formato y se documenta.
- **Un dibujo, un registro** en `web/dibujos/` con `Visor.dibujo({...})`. La geometría va en
  `web/colocar.js`, que no sabe de SVG.
- **Lo que escribe una persona no se pierde nunca.** Va a `web/mios.js`; abrir otra cosa no lo pisa.
- **Sin dependencias nuevas** salvo que no haya otra manera. Hoy solo hay una: `libclang`.
- Tiene que funcionar en **Mac con Apple Silicon**, en Linux y en Windows, con clang o con solo g++. Lo que
  cada sistema hace a su manera (señales, procesos, archivos, qué compilador) está en `cpp/sistema.py` y
  `cpp/sistema.hpp`, y en ningún otro sitio: lo comprueban las máquinas de `.github/workflows/pruebas.yml`. Lo
  que Apple no trae de g++ (`bits/stdc++.h`, `pb_ds`, `__gcd`…) está en `cpp/shim/`.
- **Mirar no rompe nada.** El trazador lee memoria que puede estar a medias o ser ya de otra cosa: siempre dentro
  de `mira` (`cpp/viz.cpp`), que si se rompe vuelve atrás y deja que el programa siga.
- **El reloj no dice si un programa no acaba.** En un ordenador ocupado corre aunque al programa no le dejen trabajar: los límites cuentan lo que
  trabaja el procesador (`le_deben` en `cpp/viz.cpp`, `_Clock` en `instrumentor.py`).
- `.github/workflows/` ejecuta código de cualquiera: siempre `pull_request`, nunca
  `pull_request_target`, y con permiso solo de lectura.
- `app.py` ejecuta código, así que solo atiende a su propia página (dirección, origen y llave). No
  lo abras a la red.

## Al cambiar algo

- `vistas/`: cambian las señales guardadas en el corpus. Pasa `python3 contribuir.py --arregla corpus/*`
  y mira el `git diff`: el dibujo que eligió cada persona no debe cambiar.
- `cpp/viz.hpp`: se compila con cada programa, así que cada línea cuesta tiempo en cada edición. Lo
  que no dependa de los tipos va en `cpp/viz.cpp`.
- Un programa que se rompía: a `tests/test_cpp.py` o `tests/test_python.py`, para que no vuelva.
- Un detector o un dibujo que falla no puede dejar a nadie sin ver su programa: se sigue sin él
  (`hechos.sin_fallar`, `intenta` en `web/visor.js`). En las pruebas, en cambio, el fallo se ve.
- Una entrada de ejemplo que `generador.py` no entiende («Buscar un fallo»): a `tests/test_generador.py`.
- Un fallo de los de siempre que «¿En qué línea está?» no encuentra: el cambio que lo arregla, en `retoques/de_cpp.py` y en
  `retoques/de_python.py`, y el programa, en `tests/fallos.py`. Si lo que falta es una línea entera, en `retoques/cabos.py`, que vale para los dos
  lenguajes: `cabos_cpp.py` y `cabos_python.py` solo dicen qué se hace con cada variable. Un cabo suelto en una solución que está bien es un fallo de ahí. La
  que se olvida a menudo y no deja ninguno va en `por_si_acaso`, que se prueba lo último: cada una tarda un poco más en decir que no se encuentra nada.
- Los trazadores: `tests/test_azar.py` hace programas al azar que van escribiendo lo que valen sus variables, y mira que la traza
  diga lo mismo. Si falla, imprime el programa y la semilla.
- Una solución nueva del corpus: comprobada contra una fuerza bruta, con un comentario al principio que
  diga la idea (es la pista del ejercicio) y sin copiar el enunciado. Con sus casos en `casos/<tema>.json`,
  de menor a mayor, y si admite varias respuestas, con su juez en `jueces.py`.

## Estilo

Textos, comentarios y commits en castellano. Un commit por parte, con un mensaje que diga qué cambia
para quien lo usa. Los mensajes de error dicen qué ha pasado y dónde, y no asustan.
