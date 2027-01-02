# Guía de uso

Todo lo que se puede hacer, parte por parte. Si es la primera vez, con el [README](../README.md) basta: esto es para buscar algo concreto.

- [Escribir y ver](#escribir-y-ver)
- [Leer el dibujo](#leer-el-dibujo)
- [La entrada y los casos](#la-entrada-y-los-casos)
- [Cuando da error](#cuando-da-error)
- [Cuando la salida no es la que toca](#cuando-la-salida-no-es-la-que-toca)
- [Cuando tarda demasiado](#cuando-tarda-demasiado)
- [Problemas interactivos y de LeetCode](#problemas-interactivos-y-de-leetcode)
- [Los ejercicios](#los-ejercicios)
- [Con tu editor, en clase y para mandarlo](#con-tu-editor-en-clase-y-para-mandarlo)
- [Con el teclado](#con-el-teclado)
- [Si va lento o no arranca](#si-va-lento-o-no-arranca)

![A la izquierda, el código de Dijkstra con los valores de cada línea; a la derecha, el grafo, las distancias y la cola de prioridad](captura.png)

## Escribir y ver

Escribe el código a la izquierda y pega el ejemplo del enunciado en **Entrada**. Con **En vivo** puesto, el dibujo se
actualiza cuando dejas de escribir, aunque el programa esté a medias. **Ejecutar** (⌘ o Ctrl + Intro) lo enseña desde el primer paso.

- **Tu código, tal cual.** Con tu plantilla, tus macros y tus nombres, y guardes como guardes el grafo: en listas, en un
  `struct`, con objetos o con punteros. Compila con C++20 y, si usas algo de C++23, con C++23.
- **Los valores, junto a cada línea.** Los que ha ido tomando cada variable, y el último, el de ahora. Junto a cada `if` y cada `while`, con qué
  números ha decidido. En el desplegable de arriba se pueden dejar solo los de la línea actual, o quitarlos.
- **Las cuentas, con sus números.** Debajo de `dp[i][j] = max(dp[i-1][j], dp[i-1][j-p] + v)` pone `dp[3][6] = max(5, 0 + 8) → 8`.
- **Aunque precalcules un millón.** De un bucle largo se ven las primeras vueltas, y luego «⋯ 999 980 vueltas más, de golpe». De un
  `cnt[1000001]`, solo las casillas que tocas, y de un árbol de segmentos con `4 * N`, los nodos por los que pasas.

Lo que escribes se guarda solo, en *Ejercicios → Mis programas*. Abrir otra cosa no lo pisa.

## Leer el dibujo

El botón **?** explica los colores. En resumen: amarillo es lo que acaba de cambiar; rosa, dónde está el programa; verde, lo visitado; naranja, lo que
espera en la cola o en la pila.

- **Dónde está mirando.** En una búsqueda binaria se apaga lo que ya está descartado; si busca la respuesta, y no en una lista, se ve cómo se van
  cerrando los dos lados. En un mergesort o un quicksort se apaga lo que no es cosa de esa llamada.
- **La recursión, por dentro.** En un DFS, en un árbol de segmentos o en una DP con `memo`, de un color lo que está a medias y de otro lo que ya ha
  acabado. Con un `@cache` de Python, la tabla que se va llenando. Y en una vuelta atrás, el árbol de llamadas con lo que elige cada una.
- **Si no es el dibujo que toca**, elige otro en el desplegable que tiene encima. La próxima vez se acordará.
- **Pregúntame.** La animación se para antes de las líneas que importan y dices tú cuánto va a valer `dp[i][j]`, si se cumple un `if` o qué sale de la
  cola. Deja de preguntar por una línea cuando la aciertas dos veces seguidas. También con tu código.

## La entrada y los casos

El ejemplo se puede copiar **entero** de la página del problema, con sus títulos: la entrada y la salida van cada una a su sitio y, si hay varios
ejemplos, sale un caso por cada uno. Con la extensión [Competitive Companion](https://github.com/jmerle/competitive-companion) para Chrome o Firefox,
un clic en la página de un problema trae aquí su nombre y sus ejemplos.

Encima de la entrada pone si el programa la ha leído bien: «Leída entera», «sobra desde la línea 3», «le falta un número en la línea 7». Muchas veces el fallo está ahí.

Si está la salida que se espera, se comprueba con cada cambio y en todos los casos a la vez.

## Cuando da error

Lo dice en su línea, en castellano y con números:

- **Al ejecutarse:** «`v[i + 1]`: `i + 1` vale 5, y `v` tiene 5 (del 0 al 4)», «`p->sig` es nulo», «`a * b` da 10.000.000.000, y en un `int` no cabe»,
  «`x` es None, porque `f()` no devuelve nada».
- **Al escribirlo:** «entre `n` y `m` falta algo: ¿un `>>`?», «al `for` le falta el `in`», «`from` es una palabra de Python».
- **Si no acaba,** por qué: «la condición mira `i`, y dentro no cambia», «`q` crece más deprisa de lo que se vacía», «repite cuentas: `f(3)` se ha calculado ya 87 veces».
- **Los despistes que no dan error:** `if (x = 5)`, el `;` detrás del `for`, un `scanf("%d")` para un `long long`, `getline` justo después de `cin >>`,
  `1/2 * b * h`, `[[0] * m] * n` o un `n = input()` sin `int`. Y los que solo se ven al ejecutarlo: un `int veces[10]` que nadie ha puesto a cero, o un
  `lower_bound` en una lista sin ordenar.

## Cuando la salida no es la que toca

**Dice de dónde sale** el primer dato que está mal: «el 40 es `rooms`, y la línea 22 le suma 1 en todas las vueltas, sin mirar nada antes». Al pulsar
«línea 22» se va a ese momento. Y si no escribe nada, dice por qué no ha llegado a la línea que escribe.

**¿En qué línea está?** sale en cuanto un caso no coincide, se rompe o no acaba. En un segundo o dos ejecuta tu programa con cientos de cambios pequeños, uno a
uno: un `<` por un `<=`, una casilla más allá, una `i` por una `j`, un `else`, un `continue` o un `return` que faltaba, marcar lo que ya se ha visto, apuntar
la arista también al revés, mirar la última racha al salir del bucle… Si con uno pasan todos los casos, el fallo está ahí. Te dice la línea, y el cambio solo
si se lo pides. Si hay dos fallos a la vez, los dos.

También si lo que falta es **una línea entera**: `q.push(v)`, `dist[v] = dist[u] + 1`, el `sort`, el caso base, `suma -= a[i]`, `a--, b--` para contar desde 0 o
llamar a `criba()`. Una línea que no está deja cabos sueltos: una variable que se mira y a la que nadie da otro valor, una que se calcula y nadie usa, una cola
de la que se saca y no se mete. Con ellos escribe las que podrían ser y las prueba, y luego otras de las que se olvidan a menudo. Si no da con ella, te enseña
los cabos: «línea 12, mejor vale siempre 0: ninguna línea le da otro valor».

**Buscar un fallo** es para cuando el juez dice que está mal y no con qué. De tu ejemplo saca un programita de Python que hace entradas parecidas (`n` y `m`, y
luego `m` aristas; una permutación; un laberinto…): si no son como las del problema, lo cambias ahí mismo. Para saber qué tendría que salir compara con la
solución del ejercicio o con otro programa tuyo, lento pero seguro. Si has pegado un programa suelto, mira si tus casos son los de alguno de los
ejercicios («Por tus casos, parece *Contar habitaciones*») o se lo dices tú. La entrada que falla se queda como un caso más, y se ve paso a paso.

## Cuando tarda demasiado

**¿Cuánto tarda?** ejecuta tu programa sin dibujar nada, como en un juez, con entradas cada vez más grandes: «Al doblar n, tarda 4 veces más: crece como n². En
un segundo da tiempo hasta n = 70 000». Si con alguna se rompe (un array de 1000 y una `n` de 200 000), dice en qué línea. Al final repite con los datos
ordenados, al revés, todos iguales o unidos en fila: ahí se ven el quicksort que elige mal el pivote y la recursión que se pasa de honda.

## Problemas interactivos y de LeetCode

Si el problema es **interactivo**, pulsa «¿Es interactivo?» encima de la salida esperada. En vez de una salida se escribe el juez: unas líneas de Python que leen
con `input()` lo que dice tu programa y le contestan con `print()`. Ya viene uno puesto, el de adivinar un número, para cambiarle lo que haga falta. Donde iba la
entrada va lo que solo sabe él: el número escondido, por ejemplo. Se ve la conversación entera, y si te falta vaciar la salida, te lo dice.

Las clases que se entregan en **LeetCode** también valen, sin `main`: pega tu `class Solution` y pon la entrada como sale en el enunciado,
`nums = [2,7,11,15], target = 9`.

## Los ejercicios

En **Ejercicios** están las soluciones del club, por temas. Se buscan también por el nombre que tienen en su página («Counting Rooms»).

- Cada tema empieza por lo que hay que saber y unos pocos ejercicios en orden: es [la ruta](ruta.md).
- Ábrelas para ver cómo funcionan, o pulsa **Resolverlo yo** y escribe la tuya, con una **Pista** si te hace falta.
- **Comprobar** prueba la tuya con decenas de casos y, si falla con alguno, te lo enseña dibujado. **Siguiente** lleva al que toca después.
- Están todos en C++ y en Python. El botón del lenguaje, arriba, cambia de uno a otro sin salir del ejercicio y con los mismos casos.

## Con tu editor, en clase y para mandarlo

- **Con VS Code, Vim o el que uses:** `python3 app.py mia.cpp`. Se dibuja en la página, y otra vez cada vez que lo guardas. Solo lee ese archivo; en él no
  escribe nunca.
- **En clase, con un proyector:** amplía la página (⌘ o Ctrl con `+`) y pulsa **Casos**. Se esconden la entrada y la salida esperada, y queda más sitio
  para el código. Con **Ocultar código**, todo es para el dibujo.
- **Para mandárselo a alguien:** el botón **⤓** descarga la animación en un archivo que se abre en cualquier navegador, sin instalar nada.

## Con el teclado

| | |
|---|---|
| <kbd>←</kbd> <kbd>→</kbd> | un paso atrás o adelante, si no estás escribiendo |
| <kbd>Mayús</kbd> <kbd>→</kbd> | avanza sin entrar en la función a la que se llama |
| <kbd>Ctrl</kbd> o <kbd>⌘</kbd> <kbd>Intro</kbd> | ejecuta y lo enseña desde el principio |
| <kbd>S</kbd> y <kbd>N</kbd> | para contestar sí o no en «Pregúntame» |

Pulsar un número de línea lleva a la siguiente vez que corre.

## Si va lento o no arranca

`python3 diagnostico.py` dice qué hay en tu ordenador y cuánto tarda cada pieza. Si abres una incidencia, pega ahí lo que escribe.

- **En un Mac, cada cambio tarda más de medio segundo.** macOS examina cada programa recién compilado. Se le puede decir que confíe en lo que lanza tu
  terminal: Ajustes, Privacidad y seguridad, Herramientas para desarrolladores ([los pasos](https://nexte.st/docs/installation/macos/)).
- **En Windows, no encuentra el compilador.** Vale cualquier g++ de 64 bits desde el 8, también el de Code::Blocks o el de MSYS2. Si acabas de instalarlo, abre
  otra terminal.
- **Dice que ha llegado una versión nueva.** Has hecho `git pull` con el visualizador abierto: ciérralo en la terminal con Ctrl + C y vuelve a lanzarlo. Lo que has
  escrito se queda.
