# Por dónde ir

Los temas van en el orden en que se suelen aprender, que es más o menos el del [libro de CSES](https://cses.fi/book/): es gratis, está en
inglés y conviene tenerlo al lado. De cada tema, lo que hay que saber para empezar y unos pocos ejercicios que se apoyan cada
uno en el anterior. Una manera de usarlo: abre uno, mira cómo funciona paso a paso hasta que lo entiendas, y luego pulsa
**Resolverlo yo** y escríbelo sin mirar.

El editor lee este archivo. Si falta algo, o crees que otro orden es mejor, cámbialo aquí mismo y propón el cambio.

## Primeros pasos

Leer los datos, recorrerlos con un bucle y decidir con un `if`: con eso ya se resuelven bastantes problemas. Dos cosas
que conviene saber desde el principio. Una: un ordenador hace unos cien millones de operaciones sencillas por segundo,
así que con 10^6 números no da tiempo a mirar todas las parejas. Otra: en C++ un `int` no pasa de unos 2 · 10^9; para
más, `long long`.

En el libro: capítulos 1 y 2.

1. [Algoritmo raro: 3n + 1](../corpus/cses-1068-ejemplo.cpp). Un `while` y un `if`, nada más.
2. [El número que falta](../corpus/cses-1083-ejemplo.py). Una cuenta puede ahorrar buscar.
3. [La racha más larga](../corpus/cses-1069-ejemplo.cpp). Llevar la cuenta mientras se lee.
4. [Que no baje nunca](../corpus/cses-1094-ejemplo.py). Recorrer una lista recordando lo anterior.
5. [Quién pasa a la siguiente ronda](../corpus/cf-158a-ejemplo.cpp). Leer bien el enunciado y sus casos especiales.
6. [Cuántas cadenas de bits hay](../corpus/cses-1617-ejemplo.cpp). Números enormes: quedarse con el resto en cada paso.
7. [Una matriz en espiral](../corpus/una-matriz-en-espiral-ejemplo.cpp). Moverse por una tabla sin salirse.
8. [Dos grupos que suman lo mismo](../corpus/cses-1092-ejemplo.py). Construir una solución, y saber cuándo no la hay.

## Ordenar y buscar

Con los datos en orden casi todo es más fácil: los iguales quedan juntos, lo que se busca se encuentra por mitades y
dos punteros que solo avanzan sustituyen a dos bucles. En la práctica se llama a `sort`; lo que hay que aprender es a
ver cuándo ayuda.

En el libro: capítulos 3 y 8.

1. [Inserción](../corpus/insercion-ejemplo.cpp). Qué hace por dentro una ordenación sencilla.
2. [Ordenar por mezcla](../corpus/ordenar-por-mezcla-ejemplo.cpp). Cómo se ordena rápido: partir en dos y mezclar.
3. [Cuántos distintos](../corpus/cses-1621-ejemplo.cpp). Quitar los repetidos con un `set`.
4. [Búsqueda binaria](../corpus/busqueda-binaria-ejemplo.cpp). Descartar la mitad en cada paso.
5. [Pisos y solicitantes](../corpus/cses-1084-ejemplo.cpp). Dos listas en orden y un puntero en cada una.
6. [Dos punteros: pareja que suma x](../corpus/cses-1640-ejemplo.cpp). Dos punteros que se acercan.
7. [Trozos que suman x: dos punteros](../corpus/cses-1660-ejemplo.py). Un trozo que crece por un lado y encoge por el otro.
8. [Tramos que suman x](../corpus/cses-1661-ejemplo.cpp). Lo mismo cuando hay negativos: sumas acumuladas y un `map`.
9. [Clientes a la vez en un restaurante](../corpus/cses-1619-ejemplo.cpp). Convertirlo todo en sucesos y recorrerlos en orden.
10. [Máquinas de una fábrica: buscar la respuesta](../corpus/cses-1620-ejemplo.cpp). Buscar por mitades la propia respuesta.
11. [Adivinar un número con 30 preguntas](../corpus/cses-3112-ejemplo.cpp). Un problema interactivo: preguntar, leer la respuesta y vaciar la salida.

## Estructuras de datos

Una estructura de datos es una manera de guardar las cosas para que lo que más se repite salga barato. En C++ y en
Python casi todas vienen hechas, pero escribirlas una vez a mano es la mejor manera de saber qué cuesta cada una.

En el libro: capítulos 4 y 8.

1. [Un vector por dentro: crecer al doble](../corpus/un-vector-por-dentro-crecer-al-doble-ejemplo.cpp). Por qué añadir al final es barato.
2. [Contar palabras con un map](../corpus/contar-palabras-con-un-map-ejemplo.cpp). Un `map`: para cada clave, su valor.
3. [Paréntesis equilibrados](../corpus/parentesis-equilibrados-ejemplo.py). Una pila: el último en entrar es el primero en salir.
4. [Una cola circular en un array](../corpus/una-cola-circular-en-un-array-ejemplo.cpp). Una cola: el primero en entrar es el primero en salir.
5. [Dar la vuelta a una lista enlazada](../corpus/dar-la-vuelta-a-una-lista-enlazada-ejemplo.cpp). Punteros: cada nodo sabe cuál es el siguiente.
6. [Tabla hash con listas](../corpus/tabla-hash-con-listas-ejemplo.cpp). Cómo se encuentra algo sin ir mirando uno por uno.
7. [Un montículo a mano](../corpus/un-monticulo-a-mano-ejemplo.cpp). Lo que hay dentro de una `priority_queue`.
8. [Entradas para un concierto](../corpus/cses-1091-ejemplo.cpp). Un `multiset`: todo en orden, y se puede buscar en él.
9. [Menor más cercano: pila monótona](../corpus/cses-1645-ejemplo.cpp). Una pila en la que solo queda lo que aún sirve.
10. [Semáforos en una calle](../corpus/cses-1163-ejemplo.cpp). Dos conjuntos que se mantienen a la vez.

## Búsqueda completa y vuelta atrás

Probarlo todo es lo primero en lo que hay que pensar: si da tiempo, es la solución más segura. Con 20 elementos se
pueden mirar todos los subconjuntos (un millón), y con 10, todas las permutaciones (tres millones y medio). La vuelta
atrás construye la solución paso a paso y retrocede en cuanto ve que por ahí no hay salida.

En el libro: capítulo 5.

1. [Todos los subconjuntos](../corpus/todos-los-subconjuntos-ejemplo.py). En cada paso, dos llamadas: dentro o fuera.
2. [Todas las permutaciones](../corpus/todas-las-permutaciones-ejemplo.py). Poner, seguir y quitar.
3. [Repartir manzanas en dos montones](../corpus/cses-1623-ejemplo.cpp). Todos los subconjuntos sin recursión, con los bits de un número.
4. [Las torres de Hanói](../corpus/cses-2165-ejemplo.py). Una función que se llama a sí misma con un caso más pequeño.
5. [Cuatro reinas: vuelta atrás](../corpus/cses-1624-ejemplo.cpp). No probar lo que ya se sabe que está prohibido.
6. [Sudoku de 4 × 4](../corpus/sudoku-de-4-4-ejemplo.cpp). Pararse en la primera solución.
7. [Encontrarse a mitad de camino](../corpus/cses-1628-ejemplo.cpp). Cuando son demasiados, partir en dos mitades.
8. [Caminos que pasan por todas las casillas](../corpus/cses-1625-ejemplo.cpp). Podar: dejar un camino en cuanto no tiene arreglo.

## Voraces

Un algoritmo voraz elige en cada paso lo que mejor pinta tiene y no se arrepiente nunca. Suelen ser cortos y rápidos.
Lo difícil es estar seguro de que la elección es buena: antes de fiarte, busca un caso pequeño en el que falle.

En el libro: capítulo 6.

1. [Cuántas películas enteras](../corpus/cses-1629-ejemplo.cpp). De las que se pueden ver, la que antes acaba.
2. [Tareas y fechas de entrega](../corpus/cses-1630-ejemplo.py). Primero las cortas, y por qué.
3. [La menor suma que no se puede pagar](../corpus/cses-2183-ejemplo.py). Llevar la cuenta de hasta dónde se llega.
4. [Torres de cubos](../corpus/cses-1073-ejemplo.cpp). Gastar siempre lo que menos sirve.
5. [Dos amigos y una sola copia de cada libro](../corpus/cses-1631-ejemplo.py). A veces la respuesta es una sola cuenta.
6. [Películas para k amigos](../corpus/cses-1632-ejemplo.cpp). Varios a la vez: a quién le toca.
7. [Unir archivos: Huffman](../corpus/cses-1161-ejemplo.py). Unir siempre los dos más pequeños.

## Programación dinámica

Si un problema se resuelve con otros iguales más pequeños, y esos se repiten, se calcula cada uno una sola vez y se
guarda. Para dar con la solución hay que contestar a tres preguntas: qué guarda cada casilla, de qué casillas sale y
en qué orden se rellenan. El dibujo enseña justo eso: qué casillas se leen para rellenar la siguiente.

En el libro: capítulos 7 y 10.

1. [Fibonacci sin repetir cuentas](../corpus/fibonacci-sin-repetir-cuentas-ejemplo.py). Guardar lo que ya se ha calculado.
2. [De cuántas maneras suman n unos dados](../corpus/cses-1633-ejemplo.cpp). Sumar las maneras de llegar desde cada paso anterior.
3. [Monedas: DP en una lista](../corpus/cses-1634-ejemplo.cpp). Lo mismo, pero quedándose con lo mejor.
4. [Caminos en una rejilla con trampas](../corpus/cses-1638-ejemplo.cpp). Una tabla de dos dimensiones.
5. [El tramo que más suma](../corpus/cses-1643-ejemplo.py). Seguir con lo que había o empezar de nuevo.
6. [Mochila](../corpus/cses-1158-ejemplo.cpp). La mochila: cada cosa se coge o se deja.
7. [Subsecuencia común más larga](../corpus/cses-3403-ejemplo.cpp). Dos textos, y desandar la tabla para saber cuál era la solución.
8. [Distancia de edición](../corpus/cses-1639-ejemplo.cpp). Tres maneras de llegar a cada casilla.
9. [Subsecuencia creciente, en n²](../corpus/subsecuencia-creciente-en-n2-ejemplo.py). Mirar todas las posiciones anteriores.
10. [Subsecuencia creciente más larga](../corpus/cses-1145-ejemplo.cpp). La misma, mucho más rápido.
11. [Proyectos que no se pisan](../corpus/cses-1140-ejemplo.cpp). Ordenar primero y buscar por mitades dentro de la DP.
12. [Visitar todas las ciudades una vez](../corpus/cses-1690-ejemplo.cpp). Un conjunto entero como posición de la tabla.

## Consultas por rangos

Muchas preguntas sobre trozos de una lista: cuánto suman, cuál es el menor… Recorrer el trozo cada vez es demasiado
lento, así que se deja algo preparado. Si la lista no cambia, bastan unas sumas acumuladas o una tabla dispersa. Si
cambia, un Fenwick para sumas o un árbol de segmentos para casi todo lo demás.

En el libro: capítulos 9, 27 y 28.

1. [Sumas acumuladas](../corpus/cses-1646-ejemplo.cpp). Una suma cualquiera con una sola resta.
2. [Árboles en un rectángulo del bosque](../corpus/cses-1652-ejemplo.cpp). Lo mismo con rectángulos.
3. [Ventana que se desliza: la suma](../corpus/cses-3220-ejemplo.cpp). Una ventana que avanza: entra uno y sale otro.
4. [Tabla dispersa: mínimos que no cambian](../corpus/cses-1647-ejemplo.cpp). Mínimos: dos trozos que se pisan.
5. [Fenwick: sumas que cambian](../corpus/cses-1648-ejemplo.cpp). Un Fenwick, para cuando los números cambian.
6. [Árbol de segmentos recursivo](../corpus/arbol-de-segmentos-recursivo-ejemplo.cpp). El árbol de segmentos, escrito tal como se explica.
7. [Árbol de segmentos iterativo](../corpus/cses-1649-ejemplo.cpp). El mismo árbol sin recursión, que es como se suele escribir en un concurso.
8. [El mejor tramo, con cambios](../corpus/cses-1190-ejemplo.cpp). Nodos que guardan varios datos.
9. [Árbol de segmentos perezoso](../corpus/cses-1735-ejemplo.cpp). Cambiar un trozo entero dejando el trabajo para luego.
10. [Bloques de raíz de n](../corpus/cses-1648-ejemplo.py). Partir la lista en trozos de √n: se escribe en un momento y casi siempre basta.
11. [Algoritmo de Mo](../corpus/algoritmo-de-mo-ejemplo.cpp). Cambiar el orden de las consultas.

## Bits

Un número es también una fila de ceros y unos, y el ordenador hace cuentas con toda la fila a la vez. Sirve para
guardar conjuntos pequeños: el bit i dice si está el elemento i. Y el XOR tiene una gracia que da mucho juego: x ^ x =
0, así que lo que se repite desaparece.

En el libro: capítulo 10.

1. [Código Gray](../corpus/cses-2205-ejemplo.py). Qué hacen `>>` y `^`.
2. [Las dos cadenas de bits más parecidas](../corpus/cses-2136-ejemplo.cpp). Contar los unos de un número.
3. [Cuántos unos se escriben contando hasta n](../corpus/cses-1146-ejemplo.py). Mirar los números por columnas.
4. [Cuántos xor distintos se pueden sacar](../corpus/cses-3211-ejemplo.py). Quedarse con unos pocos números que dan todos los demás.
5. [El XOR más grande de un subconjunto](../corpus/cses-3191-ejemplo.cpp). Usar esos pocos para encontrar el mayor.
6. [El XOR más grande de un tramo](../corpus/cses-1655-ejemplo.cpp). Un trie con los bits de cada número.
7. [Sumas sobre subconjuntos (SOS)](../corpus/cses-1654-ejemplo.cpp). Sumar sobre todos los subconjuntos a la vez.

## Recorrer grafos

Un grafo son puntos y uniones: ciudades y carreteras, personas y amistades, casillas que se tocan. Se guarda apuntando
quiénes son los vecinos de cada uno. Hay dos maneras de recorrerlo. En profundidad (DFS): se sigue un camino hasta que
no se puede más. En anchura (BFS): se va por capas, y por eso encuentra el camino más corto.

En el libro: capítulos 11 y 12.

1. [Unir ciudades: componentes con DFS](../corpus/cses-1666-ejemplo.cpp). Un DFS recorre un grupo entero.
2. [Contar habitaciones](../corpus/cses-1192-ejemplo.py). Una rejilla también es un grafo.
3. [BFS y camino más corto](../corpus/cses-1667-ejemplo.cpp). Un BFS, y por dónde se ha ido.
4. [Laberinto](../corpus/cses-1193-ejemplo.cpp). Un BFS en una rejilla.
5. [Dos equipos: colorear un grafo](../corpus/cses-1668-ejemplo.cpp). Colorear al recorrer.
6. [Encontrar un ciclo](../corpus/cses-1669-ejemplo.cpp). Darse cuenta de que se ha cerrado un ciclo.
7. [Huir de los monstruos: BFS con varias salidas](../corpus/cses-1194-ejemplo.cpp). Un BFS que sale de varios sitios a la vez.

## Caminos mínimos

Cuando cada carretera tarda lo suyo, el BFS ya no vale. Lo normal es Dijkstra, siempre que no haya pesos negativos. Si
los hay, Bellman-Ford. Y si hacen falta las distancias entre todas las parejas y hay pocas ciudades, Floyd-Warshall,
que son tres bucles.

En el libro: capítulo 13.

1. [Dijkstra](../corpus/cses-1671-ejemplo.cpp). Dijkstra con un montículo.
2. [Dijkstra, y por dónde se va](../corpus/cf-20c-ejemplo.cpp). Recuperar el camino, no solo lo que mide.
3. [Romper los menos muros posibles: BFS 0-1](../corpus/romper-los-menos-muros-posibles-bfs-0-1-ejemplo.cpp). Si solo hay costes 0 y 1, basta una cola.
4. [Floyd-Warshall](../corpus/cses-1672-ejemplo.cpp). Todas las parejas a la vez.
5. [Bellman-Ford](../corpus/bellman-ford-ejemplo.py). Cuando hay pesos negativos.
6. [Un ciclo negativo](../corpus/cses-1197-ejemplo.cpp). Un ciclo que cada vez cuesta menos.
7. [Un vale de medio precio: Dijkstra con estado](../corpus/cses-1195-ejemplo.cpp). Añadir a cada ciudad lo que hace falta recordar.
8. [Cuántos caminos mínimos hay](../corpus/cses-1202-ejemplo.cpp). Contar caminos al mismo tiempo que se buscan.

## Grafos dirigidos

Las flechas solo se pueden seguir en un sentido. Si no hay ciclos, los nodos se pueden poner en fila de manera que
todas las flechas vayan hacia delante: es el orden topológico, y en ese orden funciona la programación dinámica. Si
hay ciclos, los nodos que se alcanzan unos a otros se juntan en uno, y lo que queda ya no los tiene.

En el libro: capítulos 16 y 17.

1. [Un ciclo en un grafo dirigido](../corpus/cses-1678-ejemplo.cpp). Tres colores para encontrar un ciclo.
2. [Orden topológico](../corpus/cses-1679-ejemplo.cpp). Poner las tareas en un orden en que se puedan hacer.
3. [De cuántas maneras se llega al final](../corpus/cses-1681-ejemplo.py). Contar caminos en un grafo sin ciclos.
4. [La ruta con más ciudades](../corpus/cses-1680-ejemplo.cpp). El camino más largo, en orden topológico.
5. [La tortuga y la liebre](../corpus/la-tortuga-y-la-liebre-ejemplo.py). Cuando de cada nodo sale una sola flecha.
6. [Muchos teletransportes: saltos de potencias de 2](../corpus/cses-1750-ejemplo.cpp). Dar muchísimos pasos de golpe.
7. [Componentes fuertes con Tarjan](../corpus/cses-1683-componentes-fuertes-con-tarjan-ejemplo.cpp). Los grupos que se alcanzan unos a otros.
8. [Recoger monedas: DP sobre las componentes](../corpus/cses-1686-ejemplo.cpp). Programación dinámica sobre esos grupos.
9. [La pizza gigante: 2-SAT](../corpus/cses-1684-ejemplo.cpp). «esto o aquello» convertido en flechas.

## Conectividad y árboles de expansión

Quién está conectado con quién, y cuál es la manera más barata de conectarlos a todos. Un DSU junta grupos y contesta
casi al instante si dos están en el mismo. Con él, el árbol de expansión mínimo son unas pocas líneas.

En el libro: capítulo 15.

1. [¿Están en el mismo grupo? DSU en una lista](../corpus/estan-en-el-mismo-grupo-dsu-en-una-lista-ejemplo.py). Un DSU en una lista.
2. [DSU en una clase](../corpus/cses-1676-ejemplo.py). Lo mismo en una clase, con las dos mejoras de siempre.
3. [Kruskal](../corpus/cses-1675-ejemplo.cpp). Kruskal: de la más barata a la más cara.
4. [Árbol de expansión mínimo con Prim](../corpus/cses-1675-arbol-de-expansion-minimo-con--ejemplo.cpp). Prim: un árbol que va creciendo.
5. [La red que se va rompiendo](../corpus/cses-1677-ejemplo.py). Si solo se sabe juntar, mirar la película al revés.
6. [Carreteras imprescindibles: puentes](../corpus/cses-2076-ejemplo.cpp). Qué uniones no se pueden perder.
7. [Ciudades imprescindibles: puntos de articulación](../corpus/cses-2077-ejemplo.cpp). Y qué nodos.

## Circuitos, flujos y emparejamientos

Pasar por todas las calles una sola vez, mandar todo lo que quepa por una red de tuberías o formar el mayor número de
parejas. Los dos últimos, aunque no lo parezcan, son el mismo problema.

En el libro: capítulos 19 y 20.

1. [El cartero: circuito de Euler](../corpus/cses-1691-ejemplo.cpp). Pasar por todas las calles y volver.
2. [Parejas de baile: Kuhn](../corpus/cses-1696-ejemplo.cpp). Formar parejas: si no hay sitio, que alguien se mueva.
3. [Flujo máximo con BFS: Edmonds-Karp](../corpus/cses-1694-ejemplo.cpp). El flujo máximo, buscando caminos con un BFS.
4. [Flujo máximo con Dinic](../corpus/cses-1694-flujo-maximo-con-dinic-ejemplo.cpp). Una manera más rápida de buscarlos.
5. [Cortar las menos calles posibles](../corpus/cses-1695-ejemplo.cpp). Lo mismo, visto como cortar por donde menos cueste.
6. [Repartir paquetes al menor coste](../corpus/cses-2121-ejemplo.cpp). Cuando además cada camino tiene un precio.
7. [Repartir tareas con el menor coste: el algoritmo húngaro](../corpus/cses-2129-ejemplo.cpp). Repartir tareas al menor coste.

## Árboles

Un árbol es un grafo sin ciclos: entre dos nodos hay un único camino. Casi todo se calcula con un DFS que pregunta
primero a los hijos. Para lo demás hay dos ideas que sirven casi siempre: los saltos de potencias de 2, para subir
deprisa, y poner los nodos en fila según se visitan, para que un subárbol sea un trozo de una lista.

En el libro: capítulos 14 y 18.

1. [Subordinados: DFS en un árbol](../corpus/cses-1674-ejemplo.cpp). Preguntar a los hijos y sumar al volver.
2. [Preorden, inorden y postorden](../corpus/preorden-inorden-y-postorden-ejemplo.py). En qué momento se apunta cada nodo.
3. [Árbol binario de búsqueda](../corpus/arbol-binario-de-busqueda-ejemplo.cpp). Un árbol que mantiene los datos en orden.
4. [El camino más largo: diámetro con dos BFS](../corpus/cses-1131-ejemplo.py). El camino más largo, con dos BFS.
5. [La suma de distancias desde cada nodo](../corpus/cses-1133-ejemplo.cpp). Mover la raíz de un nodo a su hijo.
6. [Sumas en un subárbol: recorrido de Euler](../corpus/cses-1137-ejemplo.cpp). Un subárbol es un tramo de una lista.
7. [El jefe que está k niveles por encima](../corpus/cses-1687-ejemplo.cpp). Subir k niveles en pocos saltos.
8. [LCA con saltos de potencias de 2](../corpus/cses-1688-ejemplo.cpp). El primer jefe que comparten dos.
9. [Distancia entre dos nodos](../corpus/cses-1135-ejemplo.cpp). La distancia entre dos nodos.
10. [Caminos de k aristas: descomposición en centroides](../corpus/cses-2080-ejemplo.cpp). Partir el árbol por el centro.
11. [El máximo de un camino: descomposición en caminos pesados](../corpus/cses-2134-ejemplo.cpp). Partirlo en cadenas.
12. [Treap](../corpus/treap-ejemplo.cpp). Un árbol de búsqueda que no se tuerce.

## Teoría de números

Divisores, primos y restos. Como las respuestas se hacen enormes, se suele pedir el resto al dividir por un primo como
10^9 + 7. Con los restos se suma, se resta y se multiplica como siempre; para dividir, se multiplica por el inverso.

En el libro: capítulos 21 y 23.

1. [Máximo común divisor: Euclides](../corpus/maximo-comun-divisor-euclides-ejemplo.cpp). El algoritmo de Euclides.
2. [Descomponer en factores primos](../corpus/descomponer-en-factores-primos-ejemplo.cpp). Basta con probar hasta la raíz.
3. [La criba de Eratóstenes](../corpus/la-criba-de-eratostenes-ejemplo.py). Todos los primos hasta n de una vez.
4. [Los divisores de un número, por parejas](../corpus/los-divisores-de-un-numero-por-parejas-ejemplo.py). Basta con mirar hasta la raíz.
5. [Cuántos divisores tiene](../corpus/cses-1713-ejemplo.cpp). Los de muchos números a la vez, como en la criba.
6. [Potencia rápida](../corpus/cses-1095-ejemplo.cpp). Elevar a un número enorme en pocos pasos.
7. [Inversos: dividir con módulo](../corpus/inversos-dividir-con-modulo-ejemplo.cpp). Dividir con restos.
8. [Euclides extendido](../corpus/euclides-extendido-ejemplo.py). De dónde sale un inverso.
9. [Teorema chino del resto](../corpus/teorema-chino-del-resto-ejemplo.py). Un número a partir de sus restos.
10. [Fibonacci gigante: potencias de matrices](../corpus/cses-1722-ejemplo.cpp). Potencias de una matriz.
11. [¿Es primo? Miller-Rabin](../corpus/es-primo-miller-rabin-ejemplo.py). Saber si un número enorme es primo.
12. [Multiplicar polinomios: NTT](../corpus/cses-2111-ejemplo.cpp). Multiplicar polinomios deprisa.

## Combinatoria, probabilidad y juegos

Contar sin enumerar. Casi todo sale de los números combinatorios y de un truco: si algo se ha contado de más, se
resta. En los juegos se gana si se puede dejar al otro en una posición perdedora, y cuando se juega a varios a la vez,
un XOR lo resume todo.

En el libro: capítulos 22, 24 y 25.

1. [El triángulo de Pascal](../corpus/el-triangulo-de-pascal-ejemplo.py). De cuántas maneras se eligen k entre n.
2. [Números combinatorios con factoriales](../corpus/cses-1079-ejemplo.cpp). Lo mismo con números grandes.
3. [Repartir manzanas: estrellas y barras](../corpus/cses-1716-ejemplo.cpp). Repartir cosas iguales.
4. [De cuántas formas se parte un polígono en triángulos](../corpus/de-cuantas-formas-se-parte-un-poligono-en-triangulos-ejemplo.py). Los números de Catalan, uno a partir de los anteriores.
5. [Cuántos paréntesis correctos: Catalan](../corpus/cses-2064-ejemplo.py). Paréntesis, árboles y muchas otras cosas que se cuentan igual.
6. [Nadie se lleva su regalo: desarreglos](../corpus/cses-1717-ejemplo.py). Contar a partir de casos más pequeños.
7. [Probabilidad de que n dados sumen entre a y b](../corpus/cses-1725-ejemplo.py). Probabilidades con una tabla.
8. [Quién gana con estos movimientos](../corpus/cses-1729-ejemplo.cpp). Qué posiciones se ganan y cuáles se pierden.
9. [El juego del Nim](../corpus/cses-1730-ejemplo.cpp). El Nim y el XOR.
10. [El juego de Grundy: partir montones](../corpus/cses-2207-ejemplo.cpp). Ponerle un número a cada juego.
11. [Collares distintos: Burnside](../corpus/cses-2209-ejemplo.py). Contar lo que es igual si se gira.

## Cadenas

Buscar un texto dentro de otro, palíndromos, trozos que se repiten. La idea que se repite es no volver a comparar lo
que ya se sabe que es igual: de ahí salen KMP, la función Z y Manacher. Para muchas palabras a la vez, un trie.

En el libro: capítulo 26.

1. [Trie con diccionarios](../corpus/trie-con-diccionarios-ejemplo.py). Un árbol de palabras.
2. [Buscar un patrón con hashing](../corpus/cses-1753-buscar-un-patron-con-hashing-ejemplo.cpp). Comparar textos comparando números.
3. [La función Z](../corpus/la-funcion-z-ejemplo.cpp). Reutilizar lo que ya se ha comparado.
4. [KMP](../corpus/cses-1753-ejemplo.cpp). Lo mismo, para no volver atrás al buscar.
5. [Trie en una matriz](../corpus/cses-1731-ejemplo.cpp). Un trie y una DP juntos.
6. [El palíndromo más largo: Manacher](../corpus/cses-1111-ejemplo.cpp). El palíndromo más largo.
7. [Muchos patrones a la vez: Aho-Corasick](../corpus/cses-2103-ejemplo.cpp). Buscar muchas palabras de una pasada.
8. [El array de sufijos](../corpus/el-array-de-sufijos-ejemplo.py). Todos los finales, en orden alfabético.
9. [Cuántos trozos distintos tiene: autómata de sufijos](../corpus/cses-2105-ejemplo.cpp). Todos los trozos de un texto en un autómata.

## Geometría

Casi todo se hace con una sola cuenta, el producto vectorial, que dice si se gira a la izquierda, a la derecha o se
sigue recto. Con enteros no hay errores de redondeo: los decimales, cuanto más tarde, mejor. Y muchos problemas salen
pasando una línea de izquierda a derecha.

En el libro: capítulos 29 y 30.

1. [A qué lado de una recta: producto vectorial](../corpus/cses-2189-ejemplo.cpp). El producto vectorial.
2. [¿Se cortan dos segmentos?](../corpus/cses-2190-ejemplo.cpp). Usarlo cuatro veces.
3. [El área de un polígono](../corpus/cses-2191-ejemplo.py). El área de cualquier polígono.
4. [¿Está dentro del polígono?](../corpus/cses-2192-ejemplo.cpp). Contar cortes para saber si se está dentro.
5. [La envolvente convexa](../corpus/cses-2195-ejemplo.cpp). Rodear los puntos con una goma.
6. [Los dos puntos más cercanos](../corpus/cses-2194-ejemplo.cpp). Barrer de izquierda a derecha.
7. [Cuántos cruces hay: línea de barrido](../corpus/cses-1740-ejemplo.cpp). Barrer con un Fenwick.
8. [La más alta de muchas rectas, en cada x](../corpus/cses-3427-ejemplo.cpp). La recta más alta en cada sitio.
