<div align="center">

<img src="web/logo.svg" width="84" height="84" alt="">

# DSA Visualizer

**Escribe tu solución en C++ o en Python y mira, al lado, qué hace con tus datos.**

[![Pruebas](https://github.com/SebasMusk/dsa_visualizer/actions/workflows/pruebas.yml/badge.svg?branch=main)](https://github.com/SebasMusk/dsa_visualizer/actions/workflows/pruebas.yml)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-2ea44f)](LICENSE)
[![Mac, Linux y Windows](https://img.shields.io/badge/Mac%20%C2%B7%20Linux%20%C2%B7%20Windows-00838f)](#instalarlo)

[Ver la galería](https://sebasmusk.github.io/dsa_visualizer/) · [Instalarlo](#instalarlo) · [Guía de uso](docs/guia.md) · [Contribuir](CONTRIBUTING.md)

<img src="docs/en-vivo.gif" alt="Se escribe un BFS en C++. Al leer las aristas aparece el grafo; luego, la lista de distancias y la cola. Al ejecutarlo se ve cómo lo va recorriendo.">

</div>

Un editor para programación competitiva que dibuja lo que hace tu programa mientras lo escribes. Está hecho para el Club de
Algoritmia de la Universidad de Sevilla (CAUS), y es libre: cualquiera puede usarlo, añadir sus soluciones y mejorarlo.

## Qué hace

- **Dibuja mientras escribes.** El grafo que recorre, el DSU que junta, el árbol de segmentos que rellena, la tabla de dp.
  Y junto a cada línea, los valores que ha ido tomando.
- **Con tu código tal cual.** No hay que añadir nada. Mira qué hace el programa con cada variable, no cómo se llama, y se
  entiende con tu plantilla, tus macros y tus `struct`.
- **Explica los errores** en castellano, en su línea y con números: «`v[i + 1]`: `i + 1` vale 5, y `v` tiene 5 (del 0 al 4)».
- **Ayuda a encontrar el fallo.** Busca una entrada pequeña con la que falla, y prueba cambios en tu programa hasta dar con la línea.
- **Trae más de 530 ejercicios resueltos**, cada uno en C++ y en Python: todos los de [CSES](https://cses.fi/problemset/),
  algunos de Codeforces y los de siempre.
- **Se ejecuta en tu ordenador.** Sin cuentas, sin internet y sin IA: lo que se dibuja es lo que ha pasado de verdad.

![Nueve dibujos: un árbol de segmentos, un grafo con pesos, un laberinto, un DSU, una vuelta atrás, un trie, un Fenwick, unos puntos y una tabla de dp](docs/dibujos.png)

Cada dibujo sale de lo que hace el código, como la línea que tiene debajo del nombre. Hay más en la
[galería](https://sebasmusk.github.io/dsa_visualizer/), que se ve sin instalar nada.

## Instalarlo

Hace falta Python 3.9 o posterior. Para C++, además, un compilador:

| | |
|---|---|
| Mac | `xcode-select --install` |
| Ubuntu o Debian | `sudo apt install clang python3-venv` |
| Windows | `winget install BrechtSanders.WinLibs.POSIX.UCRT`. Si ya tienes un g++ de 64 bits, vale desde el 8 |

Y luego:

```
git clone https://github.com/SebasMusk/dsa_visualizer
cd dsa_visualizer
python3 app.py
```

En Windows, la última línea es `py app.py`. Se abre en el navegador. La primera vez pregunta si puede instalar lo único que
necesita, libclang, en una carpeta `.venv` dentro del proyecto. Con `git pull` llega lo nuevo; si lo tenías abierto, vuelve a lanzarlo.

Si no tienes git, descárgalo con el botón verde de arriba, *Code → Download ZIP*.

Si algo no funciona o va lento, `python3 diagnostico.py` dice qué hay en tu ordenador y cuánto tarda cada pieza.

## Para empezar

1. Pulsa **Ejercicios**, abre uno que conozcas y dale a ▶. Con las flechas del teclado vas paso a paso.
2. Pulsa **Resolverlo yo** y escribe tu solución. **Comprobar** la prueba con decenas de casos y, si falla con alguno, te lo enseña dibujado.
3. O pega un programa tuyo y, en **Entrada**, el ejemplo del enunciado entero. La salida va sola a su sitio, y si no coincide te dice de dónde sale el dato que está mal.

Si no sabes por dónde seguir, [la ruta](docs/ruta.md) dice qué hay que saber de cada tema y por qué ejercicios empezar.
Y si prefieres VS Code o Vim, escribe ahí: `python3 app.py mia.cpp` lo dibuja cada vez que guardas.

## Cuando algo va mal

![A la izquierda, un programa que cuenta 31 habitaciones en vez de 3, y el mensaje que dice en qué línea se suman. A la derecha, el cambio que lo arregla y lo que tarda otro programa con entradas cada vez más grandes](docs/fallo.png)

| | |
|---|---|
| **¿En qué línea está?** | Prueba cientos de cambios pequeños, y las líneas que podrían faltar, hasta que pasan todos los casos. El cambio solo te lo enseña si se lo pides |
| **Buscar un fallo** | Compara tu programa con la solución, o con otro tuyo más lento, en mil entradas al azar, y se queda con la más corta que falle |
| **¿Cuánto tarda?** | Lo mide con entradas cada vez más grandes y dice hasta qué `n` da tiempo |
| **Pregúntame** | La animación se para antes de las líneas que importan y dices tú qué va a pasar |

También avisa de los despistes que no dan error, como `if (x = 5)`, dice por qué un bucle no acaba y vale para problemas
interactivos. Está todo en la [guía](docs/guia.md).

## Contribuir

- **Con una solución tuya**, sin saber git. Pulsa **Contribuir** en la aplicación: prepara el archivo y lo deja escrito en GitHub, listo para proponerlo.
- **Con un programa que no se ve bien.** [Cuéntalo aquí](https://github.com/SebasMusk/dsa_visualizer/issues/new/choose) con el código y la entrada.
- **Con un dibujo, un aviso o una explicación.** En [CONTRIBUTING.md](CONTRIBUTING.md) está el mínimo de cada cosa, y [cómo está hecho](docs/por_dentro.md) cuenta qué hay en cada archivo.

Cada propuesta se comprueba sola: que compila, que da la salida que dice y que no estropea ninguna de las demás.

## Antes de ejecutar código de otra persona

Los programas se ejecutan en tu ordenador con tus permisos, tanto en C++ como en Python: **no hay nada que los aísle**. Lee el
código antes. Por eso el editor no ejecuta solo las soluciones de otras personas, y te lo recuerda al abrirlas.

## Lo que no hace

- Dibuja 1500 pasos como mucho: está pensado para el ejemplo del enunciado, no para el caso más grande.
- En Python solo se pueden importar los módulos habituales en un concurso (collections, heapq, math, itertools…). `os`, `threading`, `re` o `numpy`, de momento, no.
- No entra en las lambdas sin nombre, como la que pasas a `sort`, ni en las macros que esconden llaves: se ejecutan bien, pero en un solo paso.
- Una estructura muy grande se dibuja recortada, y lo dice en su título.

## Más

| | |
|---|---|
| [Guía de uso](docs/guia.md) | todo lo que se puede hacer, parte por parte |
| [La ruta](docs/ruta.md) | qué hay que saber de cada tema y por qué ejercicios empezar |
| [Cómo está hecho](docs/por_dentro.md) | cómo sabe qué dibujar, qué hay en cada archivo y cómo se pasan las pruebas |
| [El formato de la traza](docs/formato_traza.md) | lo que une las piezas: con él se puede añadir otro lenguaje o hacer otro visor |
| [Contribuir](CONTRIBUTING.md) | cómo añadir soluciones, casos, dibujos y avisos |

**In English.** Write a competitive programming solution in C++ or Python and watch what it does with your data as you type: graphs,
DSU, segment trees, DP tables, pointers. It runs on your own computer and ships with 530+ solved exercises. The interface is in Spanish.

## Licencia

[MIT](LICENSE). El editor de texto es [CodeMirror 5](https://codemirror.net/5/), también MIT.
