# Contribuir

Se puede añadir una solución, un caso con el que falla otra, una explicación, un dibujo o un aviso. O contar [qué no se ve
bien](https://github.com/SebasMusk/dsa_visualizer/issues/new/choose), que también ayuda.

- [Añadir una solución](#añadir-una-solución), sin saber git o [con git](#con-git)
- [Añadir casos](#añadir-casos)
- [Mejorar las explicaciones](#mejorar-las-explicaciones)
- [Añadir un dibujo](#añadir-un-dibujo)
- [Añadir un aviso](#añadir-un-aviso)
- [Arreglar algo](#arreglar-algo)

## Añadir una solución

1. Abre el visualizador, pega tu solución y una entrada **pequeña** (con 6 u 8 elementos se ve
   mejor que con 100) y ejecútala.
2. Pulsa **Contribuir**. Elige el tema y el nivel, cuenta la idea en una o dos frases, comprueba que cada estructura
   se dibuja como toca y cambia lo que esté mal: de ahí aprende el visualizador.
3. Pulsa **Preparar** y luego **Proponer en GitHub**. Se abre GitHub con el archivo ya escrito. Si es la primera vez,
   pulsa *Fork this repository*; después, *Commit changes…*, *Propose changes* y *Create pull request*.

No hace falta saber git, solo tener una cuenta en GitHub.

### Con git

Haz un [fork](https://github.com/SebasMusk/dsa_visualizer/fork) y trabaja en una rama, una por propuesta:

```
git clone https://github.com/TU-USUARIO/dsa_visualizer
cd dsa_visualizer
git switch -c cf-1167c
python3 app.py                                            # Contribuir, Preparar y «Guardar en mi copia»
python3 contribuir.py corpus/cf-1167c-tu-usuario.cpp      # lo mismo que va a comprobar GitHub
git add corpus
git commit -m "Una solución de News Distribution"
git push -u origin cf-1167c                               # contesta con el enlace para abrir el pull request
```

También puedes escribir el archivo a mano, con la ficha al principio: mira cualquiera de los que hay. Con
`python3 contribuir.py --arregla corpus/cf-1167c-tu-usuario.cpp` se rellena sola la salida y los dibujos.

### Qué pasa después

- GitHub la ejecuta y comprueba que compila, que acaba bien, que da la salida que dice y, si ya hay otra solución de ese
  problema, que acierta también sus casos. Tarda unos cinco minutos. Si es lo primero que propones, antes tiene que darle
  permiso alguien del club.
- Si sale en rojo, entra en los detalles: dice con qué entrada ha fallado. Para corregirla, edita el archivo en la misma
  rama; no hace falta abrir otra propuesta.
- Cuando alguien del club la acepta, sale en la galería y mejora los dibujos de todo el mundo.

### Qué se puede enviar

- Código **tuyo**. Si llevas una plantilla de otros (KACTL, la de tu equipo…), dilo en un comentario.
- De concursos **ya terminados**. Nada de un concurso en marcha, ni aunque sea virtual.
- Sin copiar el enunciado: pon el enlace. La entrada, mejor inventada por ti.
- Con la idea al principio, en un comentario de una o dos frases: es la pista que se da a quien intenta el ejercicio. La
  aplicación lo pone por ti.
- Aceptas que se comparta con la [licencia MIT](LICENSE).

¿No sabes por dónde empezar? En *Ejercicios* se ve cuántos hay de cada tema: los que menos tienen son
los que más falta hacen. Dos soluciones distintas al mismo problema son bienvenidas.

Cada ejercicio está en C++ y en Python: son dos archivos con el **mismo título**, la misma entrada y la misma idea, y la aplicación
los junta en uno. Si la tuya está solo en un lenguaje, también vale; si le añades la otra, pon ese mismo título. También corregir una que ya está: edita
su archivo en GitHub y cambia el dibujo en `vistas`.

## Añadir casos

**Comprobar** prueba una solución con los casos de `casos/`, que están por temas: de cada ejercicio, unas decenas de
entradas con la salida que se espera, de la más corta a la más larga. Valen para todas las soluciones del mismo problema,
también para las que lleguen nuevas. Si con los que hay se cuela una solución que está mal, añade el caso con el que falla:
cuanto más pequeño, mejor.

En algunos problemas valen varias respuestas, como cualquier camino que sea el más corto. Ahí no se compara: decide una
función de `jueces.py`, que además dice qué le pasa a la que no vale. Son cortas; para escribir otra, mira las que hay.

Un problema interactivo lleva su juez en la ficha, en `juez: |`: el programa de Python que contesta (lo cuenta
[charla.py](charla.py)). En `entrada` va lo que solo sabe él, y en sus casos también; la salida que se espera sobra. Que cuente
las preguntas: si se pasa del límite del enunciado, no vale.

## Mejorar las explicaciones

Lo que se cuenta de cada tema, y los ejercicios por los que conviene empezar, está en
[docs/ruta.md](docs/ruta.md). Es un texto normal: se puede cambiar desde la misma página de GitHub, con el lápiz.
Cada línea lleva un ejercicio y qué se aprende con él. La explicación de un ejercicio es el comentario con el que
empieza su archivo.

## Añadir un dibujo

Un dibujo es un archivo en `web/dibujos/`, y se apunta solo. El mínimo es este:

```js
Visor.dibujo({
  id: 'puntos',                                   // el nombre que se guarda en las fichas
  nombre: 'Puntos',                               // el que se lee en el desplegable
  vale: v => Array.isArray(v) && v.every(p => Array.isArray(p) && p.length === 2),
  alto: (v, ancho) => 200,                        // en píxeles
  pinta(L, v, ctx) {                              // L es el lienzo; ctx.hl, lo que hay que resaltar
    v.forEach(([x, y], i) => L.pon('circle', 'p' + i, {cx: 20 + 10 * x, cy: 180 - 10 * y, r: 5, fill: '#00d4d4'}));
  },
});
```

Cada elemento lleva un identificador (`'p' + i`): el lienzo lo reutiliza de un paso al siguiente y
borra lo que no se vuelve a pintar. `L.red(nodos, aristas)` dibuja cualquier cosa con nodos y mueve
los que cambian de sitio; `web/dibujos/grafos.js` es un buen ejemplo. Añade el `id` a `DIBUJOS`, en
`vistas/reglas.py`, y su nombre a `NOMBRES`, en `galeria.py`.

Para que se elija solo, añade una regla en `vistas/reglas.py`. Si el código hace algo que todavía no
se detecta, el sitio es `vistas/hechos.py`, y sirve a la vez para C++ y Python.

## Añadir un aviso

¿Has perdido una tarde por un despiste que ni daba error ni se veía? Seguramente le pase a alguien más. Los avisos están en
`avisos/`: `cpp.py`, `python.py` y, para lo que no acaba nunca, `bucles.py`. Lo que solo se puede sospechar cuando ya se sabe que la
salida está mal, como una cuenta que se suma siempre, va en `salida.py`. Una regla son unas pocas líneas que miran el código y dicen
en qué línea está y qué pasa:

```python
def _varios(p):
    for m in re.finditer(r"[\w\])]\s*=\+\s*[\w(]", p.limpio):           # x =+ 1
        yield p.linea(m.start()), "=+ no suma, solo guarda: ¿era +=?", None
```

`p.limpio` es el programa sin comentarios ni textos, y `p.en(i)`, lo que hay en la letra `i` según el analizador, con su tipo. Lo
tercero, si hace falta, es una función que mira en la traza si de verdad ha pasado. Un aviso de más molesta más de lo que ayuda uno de menos,
así que cada regla lleva en `tests/test_avisos.py` un caso en el que avisa y otro parecido, pero correcto, en el que no. Y
`python3 contribuir.py` comprueba que no salta en ninguna de las soluciones que ya hay.

## Arreglar algo

`python3 -m unittest` pasa todas las pruebas, en un cuarto de hora, y `python3 -m unittest tests.test_cpp`, solo las de C++.
Si has encontrado un programa que se rompe al dibujarlo, añádelo a `tests/test_cpp.py` o a `tests/test_python.py`:
aunque no sepas arreglarlo, ya es media solución.

Qué hay en cada archivo está en [docs/por_dentro.md](docs/por_dentro.md). Para cambios grandes, cuéntalo antes en una
[incidencia](https://github.com/SebasMusk/dsa_visualizer/issues/new/choose): así no se trabaja dos veces en lo mismo.

Si llevas el repositorio, lo que hay que hacer cuando llega una propuesta está en [docs/mantener.md](docs/mantener.md).
