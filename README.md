# DSA Visualizer

Escribes tu solución en C++ o en Python y ves, al lado, qué hace con tus datos: el grafo que
recorre, el DSU que junta, el árbol de segmentos que rellena, los punteros que mueve. Pensado
para el Club de Algoritmia de la Universidad de Sevilla (CAUS).

![A la izquierda, el código de Dijkstra; a la derecha, el grafo, las distancias y la cola de prioridad](docs/captura.png)

- **En vivo.** El dibujo se actualiza cuando dejas de escribir, aunque el programa esté a medias.
- **Tu código, tal cual.** Con tu plantilla, tus macros y tus nombres. No hay que añadir nada.
- **Los errores, explicados.** Índices fuera de rango, desbordamientos, punteros nulos o variables
  sin inicializar, en su línea y en castellano.
- **Sin IA ni internet.** El programa se ejecuta en tu ordenador y se dibuja lo que pasa de verdad.

Para ver soluciones ya dibujadas sin instalar nada, está la
[galería](https://sebasmusk.github.io/dsa_visualizer/).

## Instalar

Hace falta Python 3.9 o posterior. Para C++, además, un compilador:

| | |
|---|---|
| Mac | `xcode-select --install` |
| Ubuntu o Debian | `sudo apt install clang python3-venv` |
| Windows | Con [WSL](https://learn.microsoft.com/es-es/windows/wsl/install), igual que en Ubuntu |

```
git clone https://github.com/SebasMusk/dsa_visualizer
cd dsa_visualizer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Se abre en el navegador. Las siguientes veces basta con `source .venv/bin/activate` y
`python3 app.py`; con `git pull` te llegan las soluciones nuevas del club.

Si en un Mac cada cambio tarda más de medio segundo, es que macOS examina cada programa recién
compilado. Se le puede decir que confíe en lo que lanza tu terminal: Ajustes, Privacidad y
seguridad, Herramientas para desarrolladores
([los pasos](https://nexte.st/docs/installation/macos/)).

## Usar

Escribe el código, pega la entrada del ejemplo y mira. **Ejecutar** (⌘ o Ctrl + Intro) lo enseña
desde el primer paso; con las flechas del teclado avanzas y retrocedes. Si una estructura no se
dibuja como debería, elige otro dibujo en el desplegable que tiene encima.

El botón **Ejemplos** abre las soluciones del club. **Contribuir** prepara la tuya para añadirla:
está contado en [CONTRIBUTING.md](CONTRIBUTING.md).

## Cómo sabe qué dibujar

Un DSU y una lista cualquiera guardan lo mismo: números. La diferencia está en el código, así que
el visualizador lo lee. Si encuentra `p[x] = find(p[x])`, es un DSU; si un índice avanza con
`i += i & -i`, un Fenwick. Da igual cómo se llamen las variables.

Cuando alguien contribuye, corrige lo que haya salido mal, y esas correcciones se quedan:

1. Si tu plantilla ya la ha usado otra persona, sus estructuras se dibujan como ella las corrigió.
2. Para lo que nadie ha visto, deciden las reglas del código.
3. Con 200 variables corregidas empezará a opinar un modelo estadístico, pero solo si acierta más
   que las reglas en programas que se le han escondido. `python3 -m vistas.aprender` enseña cómo va.

## Antes de ejecutar código de otra persona

Los programas se ejecutan en tu ordenador con tus permisos, tanto en C++ como en Python: **no hay
nada que los aísle**. Lee el código antes. Por eso el editor no ejecuta solo las soluciones de
otras personas, y te lo recuerda al abrirlas.

## Lo que no hace

- Dibuja los primeros 1500 pasos. Está pensado para el ejemplo del enunciado, no para el caso máximo.
- No entra en las lambdas sin nombre, como la que pasas a `sort`, ni en las macros que esconden
  llaves: se ejecutan bien, pero en un solo paso.
- Una estructura muy grande se dibuja recortada, y lo dice en su título.

## Por dentro

| | |
|---|---|
| `app.py` | el servidor local y el editor |
| `traza.py` | ejecuta un programa y devuelve su traza |
| `cpp/` | el trazador de C++: mete sondas en el código con libclang y lo compila |
| `instrumentor.py`, `tracker.py` | el trazador de Python |
| `vistas/` | qué dibujo le toca a cada variable |
| `web/` | el visor y los dibujos, sin dependencias ni compilación |
| `corpus/` | las soluciones, una por archivo |
| `galeria.py` | la web con todas las soluciones dibujadas |

Lo que une las piezas es [el formato de la traza](docs/formato_traza.md): con él se puede añadir
otro lenguaje o hacer otro visor.

```
python3 -m unittest        # las pruebas
python3 contribuir.py      # comprueba todas las soluciones del corpus
python3 galeria.py         # crea la galería en _sitio/
```

## Licencia

[MIT](LICENSE). El editor de texto es [CodeMirror 5](https://codemirror.net/5/), también MIT.
