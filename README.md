# DSA Visualizer

Escribes tu solución en C++ o en Python y ves, al lado, qué hace con tus datos: el grafo que
recorre, el DSU que junta, el árbol de segmentos que rellena, los punteros que mueve. Y junto a
cada línea, los valores que ha ido tomando. Pensado para el Club de Algoritmia de la Universidad
de Sevilla (CAUS).

![A la izquierda, el código de Dijkstra con los valores de cada línea; a la derecha, el grafo, las distancias y la cola de prioridad](docs/captura.png)

- **En vivo.** El dibujo se actualiza cuando dejas de escribir, aunque el programa esté a medias.
- **Las cuentas, con sus números.** Debajo de `dp[i][j] = max(dp[i-1][j], dp[i-1][j-p] + v)` pone
  `dp[3][6] = max(5, 0 + 8) → 8`; y junto a cada `if` y cada `while`, con qué valores ha decidido.
- **Te pregunta.** Con «Pregúntame», la animación se para antes de las líneas que importan y dices tú
  cuánto va a valer `dp[i][j]`, si se cumple un `if` o qué sale de la cola. También con tu código.
- **Dónde está mirando.** En una búsqueda binaria se apaga lo que ya está descartado; si busca la respuesta, y no
  en una lista, se ve cómo se van cerrando los dos lados. En un mergesort o un quicksort se apaga lo que no es
  cosa de esa llamada.
- **La recursión, por dentro.** En un DFS, en un árbol de segmentos o en una DP con `memo`, de un color lo que está a
  medias y de otro lo que ya ha acabado. Con un `@cache` de Python, la tabla que se va llenando. Y en una vuelta
  atrás, el árbol de llamadas con lo que elige cada una.
- **Tu código, tal cual.** Con tu plantilla, tus macros y tus nombres, y guardes como guardes el grafo: en listas, en
  un `struct`, con objetos o con punteros. No hay que añadir nada. Compila con C++20, y si usas algo de C++23, con C++23.
- **Aunque precalcules un millón.** De un bucle largo se ven las primeras vueltas, y luego «⋯ 999 980 vueltas más,
  de golpe». De un `cnt[1000001]`, solo las casillas que tocas, y de un árbol de segmentos con `4 * N`, los nodos por
  los que pasas.
- **Los errores, explicados.** También los de escribir: «entre `n` y `m` falta algo: ¿un `>>`?», «al `for` le falta el `in`», «`from` es una palabra de
  Python». En su línea, en castellano y con números: «`v[i + 1]`: `i + 1` vale 5, y `v` tiene 5 (del 0 al 4)»,
  «`p->sig` es nulo», «`a * b` da 10.000.000.000, y en un `int` no cabe», «`x` es None, porque `f()` no devuelve nada». Y si un
  bucle no acaba, por qué: «la condición mira `i`, y dentro no cambia», «`q` crece más deprisa de lo que se vacía», «repite cuentas: `f(3)` se ha calculado ya 87 veces».
- **Los despistes, también.** Lo que compila y no falla, pero no hace lo que parece: `if (x = 5)`, el `;` detrás del `for`,
  un `scanf("%d")` para un `long long`, `getline` justo después de `cin >>`, `1/2 * b * h`, `[[0] * m] * n` o un `n = input()` sin
  `int`. Y lo que solo se ve al ejecutarlo: un `int veces[10]` que nadie ha puesto a cero, o un `lower_bound` en una lista sin ordenar.
  Marca la línea y dice qué pasa.
- **Encuentra con qué falla.** «Buscar un fallo» prueba tu programa con mil entradas pequeñas al azar y
  se queda con la más corta que salga mal. Sabe cómo son por tu ejemplo y, si es uno de los ejercicios de aquí,
  también cuál es: compara con su solución.
- **Y en qué línea.** «¿En qué línea está?» prueba en tu programa cientos de cambios pequeños, uno a uno: un `<` por un `<=`, una casilla
  más allá, una `i` por una `j`, un `else`, un `continue` o un `return` que faltaba, marcar lo que ya se ha visto, apuntar la arista también al revés, mirar la
  última racha al salir del bucle… Si con uno pasan todos los casos, el fallo está ahí. Te dice la línea, y el cambio solo si se lo pides.
  Y si hay dos fallos a la vez, los dos.
- **También si lo que falta es una línea entera.** Se te olvida `q.push(v)`, `dist[v] = dist[u] + 1`, `padre[b] = a`, `i++` o llamar a `criba()`. Una
  línea que no está deja cabos sueltos: una variable que se mira y a la que nadie da otro valor, una que se calcula y nadie usa, una cola de
  la que se saca y no se mete. Con ellos escribe las que podrían ser y las prueba. Y si no da con ella, te enseña los cabos: «línea 12, mejor vale siempre 0: ninguna
  línea le da otro valor».
- **Te dice si ha leído bien.** «Leída entera», «sobra desde la línea 3», «le falta un número en la línea 7»: muchas veces
  el fallo está ahí.
- **Dice si entra en tiempo.** «¿Cuánto tarda?» lo mide con entradas cada vez más grandes: «Al doblar n,
  tarda 4 veces más: crece como n². En un segundo da tiempo hasta n = 70 000». Y con las que ponen los
  jueces para pillarte: los datos ya ordenados, todos iguales, un árbol en fila.
- **También los interactivos.** Si tu programa pregunta y un juez le contesta, aquí también: se ve la
  conversación entera, y si te falta vaciar la salida, te lo dice.
- **Para aprender.** Más de 530 ejercicios resueltos, cada uno en C++ y en Python: todos los de
  [CSES](https://cses.fi/problemset/), tema a tema, más algunos de Codeforces y los de siempre. Cada tema empieza por lo que hay que saber y unos pocos ejercicios en
  orden ([la ruta](docs/ruta.md)). Cada uno se puede intentar sin mirar, con una pista. **Comprobar**
  prueba la tuya con decenas de casos y, si falla con alguno, te lo enseña dibujado.
- **Sin IA ni internet.** El programa se ejecuta en tu ordenador y se dibuja lo que pasa de verdad.

Para ver soluciones ya dibujadas sin instalar nada, está la
[galería](https://sebasmusk.github.io/dsa_visualizer/).

## Instalar

Hace falta Python 3.9 o posterior. Para C++, además, un compilador:

| | |
|---|---|
| Mac | `xcode-select --install` |
| Ubuntu o Debian | `sudo apt install clang python3-venv` |
| Windows | `winget install BrechtSanders.WinLibs.POSIX.UCRT`. Si ya tienes un g++ de 64 bits, vale desde el 8, como el de Code::Blocks o el de MSYS2 |

```
git clone https://github.com/SebasMusk/dsa_visualizer
cd dsa_visualizer
python3 app.py
```

En Windows, la última línea es `py app.py`. Se abre en el navegador. La primera vez pregunta si puede instalar lo único que necesita, libclang,
en una carpeta `.venv` dentro del proyecto. Con `git pull` te llegan las soluciones nuevas del club; si lo tenías abierto,
vuelve a lanzarlo.

Si en un Mac cada cambio tarda más de medio segundo, es que macOS examina cada programa recién
compilado. Se le puede decir que confíe en lo que lanza tu terminal: Ajustes, Privacidad y
seguridad, Herramientas para desarrolladores
([los pasos](https://nexte.st/docs/installation/macos/)).

Si algo va lento o C++ no funciona, `python3 diagnostico.py` dice qué hay en tu ordenador y cuánto tarda
cada pieza.

## Usar

Escribe el código, pega el ejemplo del enunciado y mira. Se puede copiar entero de la página del problema, con sus
títulos: la entrada y la salida van cada una a su sitio y, si hay varios ejemplos, sale un caso por cada uno. Si está la salida que se espera,
se comprueba con cada cambio, y si no coincide dice de dónde sale el primer dato que está mal: «el 40 es `rooms`, y la
línea 22 le suma 1 en todas las vueltas, sin mirar nada antes». Al pulsar «línea 22» se va a ese momento. Y si no escribe nada, dice por qué
no ha llegado a la línea que escribe. Puedes tener varios casos a la vez. **Ejecutar** (⌘ o Ctrl + Intro)
enseña el programa desde el primer paso, y con las flechas del teclado avanzas y retrocedes. Si
una estructura no se dibuja como debería, elige otro dibujo en el desplegable que tiene encima: la
próxima vez se acordará. El botón **?** explica los colores.

Si el juez dice que está mal y no con qué, **Buscar un fallo**. De tu ejemplo saca un programita de
Python que hace entradas parecidas (`n` y `m`, y luego `m` aristas; una permutación; un laberinto…):
si no son como las del problema, lo cambias ahí mismo. Para saber qué tendría que salir compara con
la solución del ejercicio o con otro programa tuyo, lento pero seguro. Si has pegado un programa suelto, mira si
tus casos son los de alguno de los ejercicios («Por tus casos, parece *Contar habitaciones*») o se lo dices tú.
La entrada que falla se queda como un caso más, y se ve paso a paso. Y si ni así lo encuentras, **¿En qué línea está?**, que sale en
cuanto un caso no coincide, se rompe o no acaba: en un segundo o dos ejecuta tu programa con todos los cambios pequeños que se le
ocurren y te dice con cuál pasan todos los casos. También los del ejercicio, si por los tuyos se sabe cuál es.

Y si dice que tarda demasiado, **¿Cuánto tarda?**. Hace las entradas igual, pero grandes, y ejecuta tu
programa sin dibujar nada, como en un juez. Si con alguna se rompe (un array de 1000 y una `n` de
200 000), dice en qué línea. Al final repite con los datos ordenados, al revés, todos iguales o unidos en
fila: ahí se ven el quicksort que elige mal el pivote y la recursión que se pasa de honda.

Si el problema es **interactivo**, pulsa «¿Es interactivo?» encima de la salida esperada. En vez de
una salida se escribe el juez: unas líneas de Python que leen con `input()` lo que dice tu programa y
le contestan con `print()`. Ya viene uno puesto, el de adivinar un número, para cambiarle lo que haga
falta. Y donde iba la entrada va lo que solo sabe él: el número escondido, por ejemplo.

Para enseñárselo a alguien, el botón **⤓** descarga la animación en un archivo que se abre en
cualquier navegador, sin instalar nada. Y si es en clase, con un proyector, amplía la página (⌘ o Ctrl con `+`) y pulsa
**Casos**: se esconden la entrada y la salida esperada, y queda más sitio para el código.

Si prefieres escribir en tu editor de siempre, VS Code, Vim o el que sea, díselo al arrancar: `python3 app.py mia.cpp`. Se dibuja en la
página, y otra vez cada vez que lo guardas. Solo lee ese archivo; en él no escribe nunca.

Las clases que se entregan en LeetCode también valen, sin `main`: pega tu `class Solution` y pon la
entrada como sale en el enunciado, `nums = [2,7,11,15], target = 9`.

En **Ejercicios** están las soluciones del club, por temas; se buscan también por el nombre que
tienen en su página («Counting Rooms»). Ábrelas para ver cómo funcionan, o pulsa
**Resolverlo yo** y escribe la tuya; **Siguiente** lleva al que toca después. Están todos en C++ y en Python: el botón del
lenguaje, arriba, cambia de uno a otro sin salir del ejercicio y con los mismos casos. Lo que escribes se
guarda solo, en *Mis programas*.

Con la extensión [Competitive Companion](https://github.com/jmerle/competitive-companion) para
Chrome o Firefox, un clic en la página de un problema trae aquí su nombre y sus ejemplos.

**Contribuir** prepara tu solución para añadirla a las del club: está contado en
[CONTRIBUTING.md](CONTRIBUTING.md).

## Cómo sabe qué dibujar

Un DSU y una lista cualquiera guardan lo mismo: números. La diferencia está en el código, así que
el visualizador lo lee. Si encuentra `p[x] = find(p[x])`, es un DSU; si un índice avanza con
`i += i & -i`, un Fenwick. Da igual cómo se llamen las variables.

Cuando alguien contribuye, corrige lo que haya salido mal, y esas correcciones se quedan:

1. Si tu plantilla ya la ha usado otra persona, sus estructuras se dibujan como ella las corrigió.
2. Para lo que nadie ha visto, deciden las reglas del código.
3. Hay también un modelo estadístico, que solo opina si acierta más que las reglas en programas que
   se le han escondido. Hoy todavía no: `python3 -m vistas.aprender` enseña cómo va.

## Antes de ejecutar código de otra persona

Los programas se ejecutan en tu ordenador con tus permisos, tanto en C++ como en Python: **no hay
nada que los aísle**. Lee el código antes. Por eso el editor no ejecuta solo las soluciones de
otras personas, y te lo recuerda al abrirlas.

## Lo que no hace

- Dibuja 1500 pasos como mucho. Está pensado para el ejemplo del enunciado, no para el caso máximo.
- En Python solo se pueden importar los módulos habituales en un concurso (collections, heapq, math,
  itertools…). `os`, `threading`, `re` o `numpy`, de momento, no.
- No entra en las lambdas sin nombre, como la que pasas a `sort`, ni en las macros que esconden
  llaves: se ejecutan bien, pero en un solo paso.
- Una estructura muy grande se dibuja recortada, y lo dice en su título.

## Por dentro

| | |
|---|---|
| `app.py`, `obrero.py` | el servidor local, y el proceso aparte que ejecuta los programas. `arranque.py` instala lo que falta la primera vez |
| `diagnostico.py` | qué hay en este ordenador y cuánto tarda cada pieza |
| `recibidor.py`, `archivo.py` | lo que llega de fuera: los problemas de Competitive Companion, y el programa que se escribe en otro editor |
| `traza.py` | ejecuta un programa y devuelve su traza |
| `lectura.py` | si el programa ha leído la entrada entera y, si no, en qué línea se ha quedado |
| `cpp/` | el trazador de C++: mete sondas en el código con libclang y lo compila |
| `instrumentor.py`, `tracker.py` | el trazador de Python |
| `sintaxis_python.py`, `errores_python.py` | sus errores, en castellano y en su línea: los de escribir y los de ejecutar. Los de C++, en `cpp/errores.py` |
| `retoques/` | en qué línea está el fallo: los cambios pequeños que se prueban en cada lenguaje, y la línea que falta (`cabos.py`) |
| `avisos/` | por qué falla: qué trozo de la línea, por qué no acaba un bucle, de dónde sale el dato que está mal, por qué no escribe nada y los despistes que no dan error |
| `leetcode.py` | el juez de una clase `Solution` sin `main`; la parte de C++, en `cpp/leetcode.hpp` |
| `vistas/` | qué dibujo le toca a cada variable |
| `web/` | el editor, el visor y los dibujos, sin dependencias ni compilación |
| `corpus/` | las soluciones, una por archivo |
| `casos/`, `jueces.py` | con qué se prueba cada ejercicio, y quién decide cuando valen varias respuestas |
| `generador.py`, `reconoce.py` | para buscar un fallo: saca del ejemplo el programa que hace entradas al azar, y mira de qué ejercicio son los casos |
| `docs/ruta.md` | por qué ejercicios empezar en cada tema |
| `galeria.py` | la web con todas las soluciones dibujadas |

Lo que une las piezas es [el formato de la traza](docs/formato_traza.md): con él se puede añadir
otro lenguaje o hacer otro visor.

```
source .venv/bin/activate  # una vez en cada terminal
python3 -m unittest        # las pruebas (un cuarto de hora)
python3 contribuir.py      # comprueba todas las soluciones del corpus (otros diez minutos)
python3 galeria.py         # crea la galería en _sitio/
```

## Licencia

[MIT](LICENSE). El editor de texto es [CodeMirror 5](https://codemirror.net/5/), también MIT.
