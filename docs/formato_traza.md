# El formato de la traza

Una traza es lo que ha hecho un programa, paso a paso, en JSON. La escriben los trazadores
(`cpp/` y `instrumentor.py`) y la lee el visor (`web/visor.js`), que no sabe nada más: para añadir
un lenguaje basta con producir esto.

```python
from traza import trazar
t = trazar("cpp", codigo, entrada)        # o "python"
```

La de estas cuatro líneas de Python es así:

```python
a = [3, 1]
for i in range(2):
    a[i] += 1
print(a)
```

```json
{
  "formato": 1,
  "lenguaje": "python",
  "codigo": ["a = [3, 1]", "for i in range(2):", "    a[i] += 1", "print(a)"],
  "entrada": "",
  "salida": "[4, 2]\n",
  "variables": {
    "a": {"tipo": "list", "senales": ["1d", "cuenta", "list"], "indices": {"i": [[2, 3]]}, "accesos": [[["i"], [3]]]}
  },
  "pasos": [
    {"linea": 2, "salida": 0, "tras": 1, "cambia": {"a": [3, 1]}},
    {"linea": 3, "salida": 0, "tras": 2, "cambia": {"i": 0}},
    {"linea": 2, "salida": 0, "tras": 3, "cambia": {"a": [4, 1]}},
    {"linea": 3, "salida": 0, "tras": 2, "cambia": {"i": 1}},
    {"linea": 2, "salida": 0, "tras": 3, "cambia": {"a": [4, 2]}},
    {"linea": 4, "salida": 7, "tras": 4},
    {"linea": 4, "salida": 7, "fin": true}
  ],
  "error": null,
  "truncada": false,
  "ms": 2
}
```

## Los pasos

Cada paso guarda **solo lo que cambia** respecto al anterior. `tras` es la línea que acaba de hacer
esos cambios y `linea`, la siguiente que va a correr. Se cuentan desde 1. Si una línea no cambia nada
(un `if`, por ejemplo), no hay paso. Tampoco si solo declara una variable sin darle valor, como `int n;`.

| Campo | |
|---|---|
| `linea` | la línea que va a correr ahora. 0 si no se sabe. En una llamada, la de la función |
| `salida` | cuántos caracteres de `salida` se han escrito ya |
| `cambia` | `{variable: valor nuevo}` |
| `mide` | cuántos elementos tienen las de `cambia` que no han viajado enteras, si no son los `n` de siempre: `{"cola": 2}` cuando `cola`, que ha llegado a tener 100, tiene 2 |
| `orden` | de los mapas de `cambia` que guardan el orden (un `OrderedDict`), sus claves tal como están: `{variable: [clave, …]}`. Un objeto de JSON no lo conserva en todas partes |
| `tras` | la línea que ha hecho esos cambios. Es la que ha corrido antes *en esa misma función*: al volver de una llamada, la línea que llamó |
| `vuelven` | de las que hay en `cambia`, las que en realidad no han cambiado: se vuelven a ver al terminar una función que tenía otra con el mismo nombre |
| `si` | qué han decidido los `if` y los `while` desde el paso anterior: `[[línea, true o false], …]` |
| `vueltas` | qué vueltas han empezado desde el paso anterior en los bucles que recorren algo, `for x in X`: `[[línea del bucle, número de vuelta], …]`. La primera es la 1 |
| `quita` | variables que dejan de existir |
| `nivel` | profundidad de la llamada. No está si es 0 |
| `llamada` | `{"tipo": "entra", "texto": "find(x=3)", "args": ["x"]}` o `{"tipo": "sale", "texto": "find(x=3) → 1", "valor": "1"}`. Si devuelve un booleano, además `"ret": true` o `false`; si devuelve un nodo, `valor` es su referencia |
| `son` | al entrar en una función, cuáles de las que ya se ven son las que recibe: en `por(r, base)`, `{"a": "r", "b": "base"}`. Si es un objeto, el objeto entero: `{"this": "rojo"}` (o `"self"`) quiere decir que `this.p` es `rojo.p`; si está en una lista, su casilla: `{"this": "d[1]"}`. Vale para toda la llamada, y se vuelve a decir si cambia: `auto& f = x > 0 ? suben : bajan;`. Con `null`, desde ahí ya no es la que recibió, sino una suya: `a = sorted(a)` |
| `nodos` | nodos con punteros que cambian: `{id: {"t": "Node", "c": {campo: valor}}}`. `null` si el nodo se ha borrado |
| `salta` | `[línea, cuántas]`: aquí han pasado de golpe tantas vueltas del bucle que empieza en esa línea, y lo que cambia lo han hecho entre todas. No lleva `tras` |
| `resalta` | resaltados puestos a mano con `StateTracker`: `{variable: {"current": […], "visited": […]}}` |
| `extra` | otros datos que enseñar, también de `StateTracker` |
| `fin` | `true` en el último paso |
| `error` | en el último paso, qué ha fallado |

Si el problema es interactivo, la traza lleva además `juez`: lo que le ha ido contestando al programa y qué le ha parecido
([charla.py](../charla.py)). `{"dice": [[6, "NO\n"], [12, "YES\n"]], "mal": null}`: el número es cuánto había escrito el
programa cuando le contestó, en caracteres de `salida`. En `mal`, qué está mal, como `"demasiadas preguntas"`. Y si los
dos se quedan esperando a que hable el otro, hay un `error` con `"tipo": "espera"`.

`constantes` dice cuánto vale lo que no cambia nunca, `{"N": 200005, "LOG": 18}`: en C++, los `const int N = 2e5 + 5`, los `#define` y los
`enum`. No son variables ni se dibujan, pero hacen falta para saber qué casilla es `t[i + N]`. Un `const int m = (a + b) / 2`, que cada
vez vale una cosa, es una variable como las demás.

`ramas` dice, de cada línea en la que una función se llama a sí misma dentro de un `for`, por dónde va ese `for`: `{"12": ["x"]}` en
`for x in …: …; sigue()`. En el árbol de llamadas es lo que ha elegido cada una.

`giros` dice en qué líneas se hace un producto vectorial y con qué puntos: `{"7": [[["a", "b"], ["a", "c"]]]}` si se mira a qué lado de la
recta que va de `a` a `b` queda `c`. En una línea puede haber varios. Si las coordenadas van sueltas, cada punto es `"(x1,y1)"`.

`busquedas` dice qué búsquedas binarias hay en las que no se mira en ninguna lista, sino que se pregunta si vale la respuesta: entre qué dos se
busca, con cuál se prueba (con dos, si es ternaria) y en qué líneas, `[{"lo": "lo", "hi": "hi", "mid": ["m"], "lineas": [3, 9]}]`. Con
`"guarda": "mejor"`, dónde se va dejando la mejor. Si se busca a saltos, `while (vale(x + b)) x += b`, son cuentas: `"lo": "x"`,
`"hi": "x+2*b"`, `"mid": ["x+b"]` y `"salto": "b"`; y `"repite"`, si con el mismo salto se prueba más de una vez.

La traza lleva además `letras` si en algún campo de los nodos cada posición es una letra: con `u->hijo[c - 'a']`,
`{"hijo": "a"}`.

Las variables de una clase o un struct van campo a campo: `dsu.parent`, `dsu.size`. Dentro de sus métodos también,
y si el objeto no tiene nombre a la vista, se llaman `this.parent` (en Python, `self.parent`). Si se ven a la vez una
lista `v` y un número `v` (el parámetro de una función, por ejemplo), la lista se llama `v[]`. Si un struct hereda de una
estructura de la librería, `struct Rectas : multiset<Recta>`, lo que hay en ella se llama como el objeto; y dentro de otra cosa, `dentro`. Y si varias
llamadas abiertas tienen una lista con el mismo nombre, se ve la de la última.

## Los valores

| En el programa | En la traza |
|---|---|
| número, booleano, cadena | igual |
| entero de más de 15 cifras | cadena: `"1000000007000000009"`. JavaScript perdería cifras |
| infinito y NaN | `"∞"`, `"-∞"`, `"NaN"` |
| `vector`, array, `deque`, `stack`, `queue`, `set`, `list`, `tuple`, `pair`… | lista. Los `set` de Python, ordenados |
| `priority_queue` | lista, en el orden en que van a salir |
| `map`, `dict` | objeto. Las claves, siempre como cadena |
| struct dentro de una lista | objeto con sus campos |
| puntero u objeto enlazado | `{"@": id}`, con el nodo en `nodos`. Nulo: `null` |
| iterador de C++, o puntero a un elemento | `{"@": ["v", 2]}`: el elemento 2 de `v`. En un mapa, la clave: `{"@": ["m", "ana"]}`. En `v.end()`, `{"@": ["v", null]}`. Dentro de otra cosa, y si recorre una fila, como `g[u].begin()`, un texto con lo que hay ahí: `"→ 7"`, y `"→ end()"` si ya no queda nada |
| puntero al principio de un `new T[n]` o un `malloc` | lista: la memoria pedida, entera |
| puntero a un objeto que no es un nodo (`Grafo* g = new Grafo(5)`) | sus campos, como si fuera el objeto: `g.n`, `g.ady`. En una lista, `vector<Edge*> g[N]`, también: `[[{"to": 1, "cap": 3}], …]`, aunque la arista señale a la contraria (`e->rev`) o a los nodos que une ([plegar.py](../vistas/plegar.py)) |
| puntero a una variable suelta | un texto con lo que hay ahí: `"→ 7"` |
| mapa cuya clave es una pareja, o un struct u objeto con varios campos | la clave, como una pareja: `{"[1,2]": 3}` en C++ y `{"(1, 2)": 3}` en Python |
| `multimap` | objeto con listas: `{"1": [2, 3]}` |
| `optional`, `variant` | lo que tengan dentro. Un `optional` vacío, `null` |
| `char s[N]` | un texto. Si empieza en la posición 1 (`scanf("%s", s + 1)`), con un carácter 0 delante, `"\u0000hola"`, para que `s[1]` siga siendo la `h` |
| variable de C++ sin inicializar | `"¿?"` |
| puntero a memoria ya liberada | `"memoria liberada"`, y dentro de otra cosa, `"liberada"` |

De las listas de más de 300 elementos (64 en las filas de una matriz) viaja solo el principio, y se
quita la cola repetida: de un `int a[200005]` con 6 valores, viajan esos 6. El tamaño real queda en
`n`. Si el programa llena una tabla de 505 x 505 y luego usa cinco filas, viajan esas cinco. De una
lista más larga, solo las casillas por las que pasa el programa en los pasos que se ven
([recorte.py](../vistas/recorte.py)). Si no son las primeras, `casillas` dice cuáles son: de un
`cnt[1000001]` con un 7 y un 500000, viaja `[0, 0, 0, 0, 0, 0, 0, 1, 1]` y `casillas` es `[0, 1, 2, 3,
4, 5, 6, 7, 500000]`.

## Los bucles largos

Una traza no pasa de 1500 pasos. Si un programa da más, porque empieza calculando un millón de
factoriales, por ejemplo, no se corta por ahí: de los bucles que más vueltas dan se enseñan las
primeras (24 como mucho, o 12 si está dentro de otro), y las demás pasan de golpe en un solo paso, con
`salta`. Los que dan más de 200 se acortan aunque quepan. En C++, si el bucle acaba con un `break` o un
`return`, o el programa se rompe en una vuelta que no se enseña, se ve también esa. Solo hay
`"truncada": true` si ni así cabe, que es lo que pasa cuando lo que se repite no son vueltas de un
bucle, sino llamadas.

Lo mismo pasa al subir por un Fenwick o por un árbol de segmentos de 200000 hojas cuando solo se usan seis:
las vueltas por nodos que no se dibujan van en un solo paso.

## Las variables

`variables` dice qué se sabe de cada una sin mirar los pasos:

| Campo | |
|---|---|
| `tipo` | `list`, `tuple_list`, `structs`, `weighted_adj`, `set`, `map`, `deque`, `stack`, `heap`, `str`, `ptr`, `iter`, `tuple`, o `""` si es un número |
| `clase` | struct o clase a la que pertenece: `UF` |
| `n` | tamaño real, si se ha recortado. Si cambia, el mayor: en cada paso, `mide` |
| `casillas` | de una lista enorme, qué casillas son las que han viajado, si no son las primeras |
| `niveles` | de un árbol de segmentos enorme, qué niveles se dibujan: `[0, 14, 15, 16, 17]`. En los demás cada nodo tiene un solo hijo con algo, y no pasa nada nuevo |
| `mapas` | `true` si cada fila es un mapa, como en `map<int, int> g[N]`. Llega como una lista de parejas: `[[vecino, peso], …]` |
| `malla` | una tabla que no llega como tal. Una lista con una fila detrás de otra, `X[i*m + j]`: `{"columnas": "m"}`, cuánto mide cada fila; con `"base": 1`, si la primera casilla está en la posición 1. O un mapa con claves `(i, j)`: `{"filas": [0, 5], "columnas": [0, 4]}`, de cuál a cuál van en toda la traza. `partes` dice de cada índice qué fila y qué columna es, y en qué líneas señala ahí todo el rato: `[["i*m+j", "i", "j", [[4, 6]]], ["i*m+j-1", "i", "j-1", []]]`. `desde`, en qué número empiezan las filas y las columnas, si el programa las cuenta desde 1 |
| `recuerda` | no es una variable del programa: es lo que recuerda esa función de Python, con su `@cache`, `{argumentos: resultado}`. Se llama `f()`, y `f(i - 1, j)` cuenta como un acceso a `f()[(i-1,j)]` |
| `suelta` | `true` si se lee mejor como variable que como dibujo |
| `alias` | con qué otros nombres la usa el código: los de los parámetros que la reciben por referencia |
| `segun` | si no siempre se la recibe con el mismo nombre, o ese nombre es unas veces una y otras otra: lo que dicen `indices`, `accesos`, `pares`, `vueltas`, `recorre`, `visto`, `esperan`, `llaman`… de cada nombre por separado, `{"": {…}, "a": {…}}`. `""` es el suyo. También si hay varios objetos de la misma clase: `{"": {…}, "this.p": {…}, "otro.p": {…}}`. Con `son` se sabe cuáles valen en cada llamada |
| `vista` | dibujo que se propone: uno de `DIBUJOS`, en `vistas/reglas.py`. Si no está, decide el visor por la forma del valor |
| `por`, `motivo` | quién lo propone (`regla`, `memoria` o `modelo`) y por qué. Si la `vista` es `oculta`, `junta` (se ve en el dibujo que hacen varias listas juntas) o `sin usar` |
| `deriva` | no es una variable del programa: es el grafo que hacen entre todas las que dice, `["head", "nxt", "to"]`; o el que hay en un campo de una lista de structs, `red[].ady`, que deriva de `["red"]` |
| `nodo` | dónde es la posición de un nodo guardado en unas listas, como la `p` de `izq[p]`: `[[3, 16]]`. Ahí se dibuja como si fuera un puntero |
| `senales` | lo que hace el código con ella. Es lo que se guarda en el corpus |
| `indices` | qué nombres la recorren, y en qué líneas: `{"i": [[4, 6]]}`. Si el código solo usa `X[i - 1]`, lo que señala es `"i-1"` |
| `accesos` | qué casillas toca cada línea: `[[["i-1", "j-peso"], [14]], …]`, los índices y las líneas |
| `vueltas` | los bucles que van elemento a elemento: `[{"nombres": ["x"], "lineas": [4, 6]}]`. Con `"fila": ["i"]`, los que recorren `X[i]`. Con `"orden": ["1", 1]`, en qué posición empiezan (negativa, desde el final) y cuánto avanzan, si no es `["0", 1]`: en `reversed(X)`, `["-1", -1]` |
| `recorre` | en un grafo, nombres que toman vértices. También los que solo salen en otras listas que van por vértices: en `lca(a, b)`, la `a` de `prof[a]` |
| `pares` | en una matriz, qué dos nombres la indexan juntos: `[["i", "j", [[4, 6]]]]` |
| `base` | `0` si el Fenwick o el árbol de segmentos empieza en 0. Si no está, en 1 |
| `bits` | `true` si se usa como un conjunto de bits: `mask & (1 << i)` |
| `letra` | en `cnt[c - 'a']`, `"a"`: la letra de la posición 0. Con dos índices, es la del último |
| `letra_fila` | lo mismo, si la letra es la que elige la fila: `ady[c - 'a']`, `pos[c - 'a'].push_back(i)` |
| `campo` | si las filas de un grafo son structs, qué campo dice a dónde va la arista: `"to"` |
| `aristas_en` | si las filas de un grafo guardan números de arista, la lista donde están las aristas: `"aristas"` |
| `aristas` | en una lista de aristas, dónde están los extremos en cada elemento, cómo los llama el código y si importa el sentido: `{"campos": [[1], [2]], "nombres": ["a", "b"], "dirigida": false}` |
| `capacidad`, `flujo` | en una red de flujo, qué campo de cada arista dice cuánto cabe y, si se guarda aparte, cuánto pasa ya |
| `vuelta` | en una red de flujo, qué campo dice en qué puesto está la arista contraria: `rev` en `g[e.to][e.rev]`. No es un peso, y no se escribe |
| `simetrica` | `true` si una matriz de adyacencia se rellena en los dos sentidos |
| `visto` | en un grafo o en una rejilla, dónde apunta el programa a qué vértices o casillas ha llegado, y qué vale donde aún no: `{"lista": "dist", "vacio": -1}`. `"fuera"` si basta con estar (un `set`), y `null` si es el valor con el que nace. Si se busca desde los dos lados, lo visitado es lo de las dos listas: `"tambien": ["vuelta"]`. En un struct, el campo: `red[].visto` es el `visto` de cada elemento de `red`. En una rejilla, si es un `set`, `"donde": [[0], [1]]` dice en qué parte de cada elemento están la fila y la columna |
| `vistos` | si varias funciones, o varios bucles de la misma, recorren el mismo grafo y cada cual apunta a dónde ha llegado en una lista distinta: `[{"lista": "vis", "vacio": 0, "lineas": [7, 10]}, …]` |
| `llaman` | qué funciones se llaman a sí mismas con un sitio de esta estructura, y con qué cuentas se sabe cuál es: `[{"lineas": [3, 9], "en": ["u"]}]` en `void dfs(int u)`; `["f", "c"]` en una tabla y `["k/9", "k%9"]` en un sudoku. Así se ve en el propio dibujo qué llamadas siguen a medias y cuáles han acabado. Con `"sola": true`, ninguna lista apunta a qué vértices se ha llegado: lo dicen las llamadas |
| `esperan` | en un grafo o en una rejilla, en qué colas o pilas esperan los que faltan por visitar, y en qué parte de cada elemento está el vértice, o la fila y la columna: `{"pq": [[1]]}`, `{"cola": [[0], [1]]}`. `[]` es el elemento entero, y `[1, 0]`, el primero de su segunda parte |
| `grupo` | en un grafo, la lista que dice de qué grupo es cada vértice: su componente, su color… |
| `vivo` | en una pila, una cola o un montículo hechos a mano dentro de un array, entre qué índices está lo que hay: `{"desde": "ini", "hasta": "fin", "incluido": false}`. Con `"lineas": [3, 16]`, si esos nombres solo valen ahí (la `n` de una función); fuera, vale lo último que se supo. Con `"vuelta": true`, la cola es circular: del final del array se pasa al principio, y `cuantos` es la variable que lleva la cuenta, si la hay. `desde` puede ser una cuenta (`"i+1"`, si la `i` ya ha salido). Con `"hasta": null`, llega hasta el final de la lista: es una cola que solo crece. Con `"bucle": 7`, y nada más, es una lista que se recorre mientras crece, y ya han salido tantos como vueltas lleva el bucle de la línea 7 |
| `pareja` | en un emparejamiento, la lista que dice con quién va cada uno del lado derecho |
| `ventana` | el tramo que se está mirando, si avanza por la lista: `{"desde": "i-k+1", "hasta": "i", "lineas": [12, 18]}` |
| `trozos` | en qué trozo de la lista se está trabajando, según la función: lo que queda por mirar en una búsqueda binaria, o lo que le toca a cada llamada si se parte en dos. `[{"desde": "lo", "hasta": "hi-1", "nombres": ["lo", "hi"], "lineas": [8, 14]}, …]`, los dos incluidos. Lo de fuera se ve apagado |
| `rectas` | si cada elemento es la recta y = k·x + b, qué campos son k y b, y dónde se la evalúa: `{"campos": ["k", "b"], "x": "x"}` |
| `tramo` | en una lista de intervalos, dónde están el principio y el final, y la variable con la que se comparan: `{"campos": [[1], [0]], "nombres": ["l", "r"], "raya": "fin"}` |

Los índices son expresiones del programa, con las funciones de una línea ya abiertas: de `h[izq(i)]` queda `2*i+1`. Las calcula `web/cuentas.js`, que entiende cuentas con enteros y
letras, casillas y campos; si hay otra cosa, no marca nada. Al enseñar un paso se calculan las de `tras` con
lo que valía todo justo antes, y si esa línea no toca la estructura, las de `linea`.

Los «campos» son caminos dentro del elemento: `[1, 0]` es el primero del segundo, y `["u"]`, el campo `u`.

Un trazador nuevo solo tiene que rellenar `tipo`, `clase` y `n`: el resto lo pone
`vistas.aprender.completa()`, a partir de los sucesos que describe `vistas/hechos.py`.

## Una estructura repartida en varias listas

En los concursos muchas estructuras no usan punteros, sino posiciones: el grafo de `head`, `nxt` y `to`, el árbol de
`izq` y `der`, la lista de `ne`. `vistas/juntas.py` las monta a partir de lo que valen esas listas en cada paso, y deja en la
traza algo que el visor ya sabe dibujar:

- de un **grafo**, una variable más, con los vecinos de cada vértice. Se llama como las listas de las que sale (`"head, nxt, to"`)
  y las nombra en `deriva`;
- de un **árbol** o una **lista**, `nodos`. Son como los de punteros, con `"deriva": true`; `"fuera": true` en los que ya no
  cuelgan de la cabeza de la lista. Su número es la posición, y sale también como un campo, `nº`.

Las listas de las que salen quedan con la vista `oculta`: en el visor se pueden volver a pedir pulsándolas.

## Si algo sale mal

`error` es `null` o `{"tipo", "mensaje", "linea"}`, y `original` si el mensaje es una traducción. El último
paso enseña cómo estaba todo al fallar, con las variables de la función que ha fallado. `truncada` es `true` si el programa dio más
pasos de los que caben (1500): el resto se ejecuta, pero no se dibuja.

Si se sabe qué trozo de la línea ha fallado, el mensaje también lo dice: «Índice fuera de rango. a[i + 1]: i + 1 vale 5, y «a» tiene 5 (del 0 al 4)»
(`avisos/cual.py` en Python y `cpp/cual.py` en C++).

Si el programa se ha pasado de tiempo en un bucle, o ha llenado la pila, el mensaje dice por qué si se sabe, y `linea` es la del bucle o la
de la llamada (`avisos/bucles.py`).

`avisos`, si está, son despistes que no dan error pero suelen ser un fallo, como `if (x = 5)`: `[{"linea": 5, "mensaje": "en este if, un solo =
guarda en lugar de comparar: ¿era ==?"}]`. Van por líneas, uno en cada una y cinco como mucho. Los pone `avisos/`.

`origen`, si está, dice de dónde sale el primer dato que no es el que se espera: `{"mensaje": "El «40» es rooms, y la línea 22 le suma 1 en todas las
vueltas…", "linea": 22, "paso": 16}`, con el paso contando desde 0. Solo lleva `mensaje` si los datos son los mismos y cambia cómo se escriben. Con
`"lee": true`, lo que pasa es que un dato se ha leído a medias, y eso explica también lo que ha quedado sin leer. Si no ha salido nada, dice por qué no
se ha llegado a la línea que escribe. Lo pone `app.py`, que sabe qué se espera, con `avisos/salida.py` y `avisos/nada.py`.

`a_ciegas`, si está, es la lista de funciones de C++ que se ejecutan sin poder seguirlas, porque sus llaves salen de una
macro o porque con las sondas dejaban de compilar. Se ve lo que hacen, pero no sus pasos.

`lectura` dice qué ha pasado con la entrada, si se sabe (en una clase de LeetCode o en un problema interactivo no se mira):

| | |
|---|---|
| `{}` | la ha leído entera |
| `{"sobra": "4 5\n6", "lineas": 2}` | ha quedado eso sin leer: el principio, y cuántas líneas |
| `{"falta": 16}` | en la línea 16 quería leer más y ya no quedaba nada. 0 si no se sabe en cuál |
| `{"falta": 5, "pone": "x"}` | esperaba un número y pone eso; de ahí en adelante no lee nada |
| `{"mal": 1, "pone": "3 1 2"}` | en Python: ha fallado al leer la línea 1 de la entrada, que pone eso. Vacío si está en blanco |
| `{"falta": 5, "grande": "99999999999"}` | ese número no cabe en la variable; de ahí en adelante no lee nada |

Leer hasta que no quede nada, como en `while (cin >> x)`, no es que falte: ver `lectura.py`.

Un programa que no compila no tiene traza: `trazar` lanza `NoCompila`, con `linea`, `mensaje` y el
mensaje `original` del compilador. Y si es una clase de LeetCode y en la entrada no está lo que recibe
su método, `FaltaEntrada`, con lo que hay que escribir.
