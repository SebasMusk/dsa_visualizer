# Cómo está hecho

Un programa entra por un trazador, el de C++ o el de Python, que lo ejecuta y apunta lo que pasa en cada paso. Sale una **traza**, un JSON igual para los dos
lenguajes. El visor la dibuja, y no sabe de qué lenguaje viene. Eso es lo que une las piezas, y está descrito en
[el formato de la traza](formato_traza.md): con él se puede añadir otro lenguaje o hacer otro visor.

```
  tu programa ──► cpp/            ──► traza ──► vistas/        ──► web/
  y su entrada    instrumentor.py     (JSON)    qué dibujo es      lo dibuja
```

## Cómo sabe qué dibujar

Un DSU y una lista cualquiera guardan lo mismo: números. La diferencia está en el código, así que el visualizador lo lee. Si encuentra
`p[x] = find(p[x])`, es un DSU; si un índice avanza con `i += i & -i`, un Fenwick. Da igual cómo se llamen las variables.

Cuando alguien contribuye, corrige lo que haya salido mal, y esas correcciones se quedan:

1. Si tu plantilla ya la ha usado otra persona, sus estructuras se dibujan como ella las corrigió.
2. Para lo que nadie ha visto, deciden las reglas del código.
3. Hay también un modelo estadístico, que solo opina si acierta más que las reglas en programas que se le han escondido. Hoy todavía no:
   `python3 -m vistas.aprender` enseña cómo va.

## Qué hay en cada archivo

| | |
|---|---|
| `app.py`, `obrero.py` | el servidor local, y el proceso aparte que ejecuta los programas. `arranque.py` instala lo que falta la primera vez |
| `diagnostico.py` | qué hay en este ordenador y cuánto tarda cada pieza |
| `recibidor.py`, `archivo.py` | lo que llega de fuera: los problemas de Competitive Companion, y el programa que se escribe en otro editor |
| `traza.py` | ejecuta un programa y devuelve su traza |
| `lectura.py` | si el programa ha leído la entrada entera y, si no, en qué línea se ha quedado |
| `cpp/` | el trazador de C++: mete sondas en el código con libclang y lo compila |
| `instrumentor.py`, `tracker.py` | el trazador de Python |
| `charla.py` | los problemas interactivos: el juez que contesta |
| `sintaxis_python.py`, `errores_python.py` | sus errores, en castellano y en su línea: los de escribir y los de ejecutar. Los de C++, en `cpp/errores.py` |
| `retoques/` | en qué línea está el fallo: los cambios pequeños que se prueban en cada lenguaje, y la línea que falta (`cabos.py`) |
| `avisos/` | por qué falla: qué trozo de la línea, por qué no acaba un bucle, de dónde sale el dato que está mal, por qué no escribe nada y los despistes que no dan error |
| `leetcode.py` | el juez de una clase `Solution` sin `main`; la parte de C++, en `cpp/leetcode.hpp` |
| `vistas/` | qué dibujo le toca a cada variable |
| `web/` | el editor, el visor y los dibujos, sin dependencias ni compilación |
| `corpus/` | las soluciones, una por archivo |
| `contribuir.py` | comprueba las soluciones y prepara las nuevas |
| `casos/`, `jueces.py` | con qué se prueba cada ejercicio, y quién decide cuando valen varias respuestas |
| `generador.py`, `reconoce.py` | para buscar un fallo: saca del ejemplo el programa que hace entradas al azar, y mira de qué ejercicio son los casos |
| `docs/ruta.md` | por qué ejercicios empezar en cada tema |
| `galeria.py` | la web con todas las soluciones dibujadas |
| `js_renderer.py` | la animación en un solo archivo HTML, la que descarga el botón **⤓** |

## Para trabajar en él

```
source .venv/bin/activate  # una vez en cada terminal; en Windows, .venv\Scripts\activate
python3 -m unittest        # las pruebas (un cuarto de hora)
python3 contribuir.py      # comprueba todas las soluciones del corpus (otros diez minutos)
python3 galeria.py         # crea la galería en _sitio/
```

Las pruebas del navegador se saltan si no está [Playwright](https://playwright.dev/python/): `pip install playwright`. Las reglas del proyecto, las que no se ven leyendo el
código, están en [CLAUDE.md](../CLAUDE.md). Valen para personas, y también para quien trabaje con un asistente de programación.
