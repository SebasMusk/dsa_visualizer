# Para quien lleva el repositorio

## Cuando llega una propuesta

1. En *Pull requests*, ábrela y mira **Files changed**. Lee el código: es lo único que no puede hacer la máquina. Si solo toca `corpus/` y `casos/`, es una
   solución. Si toca algo más, con calma, y si toca `.github/workflows/`, todavía con más.
2. Si es de alguien que no había propuesto nada, GitHub no ejecuta nada hasta que le das permiso: **Approve workflows to run**.
3. Mira cómo se ve sin ejecutarla en tu ordenador: en *Checks*, entra en **Soluciones**, y abajo del todo de *Summary*, en *Artifacts*, está
   `animaciones.html`.
4. Si está en verde y se ve como toca, **Merge pull request**. Lo demás va solo: sale en la galería en unos minutos, y a cada uno le llega con `git pull`.

Si falta algo, dilo en la propia propuesta. Quien la ha hecho lo corrige en la misma rama, y se vuelve a comprobar.

## Qué se comprueba

| | cuándo | tarda |
|---|---|---|
| **Soluciones** | siempre. Ejecuta todo `corpus/` con sus casos, mira que las fichas estén bien y deja las animaciones | unos 5 minutos |
| **Pruebas** | si cambia el programa, y no solo soluciones, casos o textos. En Linux y en Windows | una media hora |
| **En un Mac** | igual, pero solo en las propuestas, en un Mac con Apple Silicon | entre media hora y una hora |
| **Galería** | al unir algo a `main`: la vuelve a dibujar y la publica | unos 5 minutos |

Si «En un Mac» sale en rojo y dentro pone *not acquired by Runner*, no ha fallado nada: GitHub no tenía un Mac libre. Se vuelve a lanzar más tarde con *Re-run jobs*.

## Lo que se ajusta una vez

Todo esto está en *Settings*:

- **La galería:** *Pages* → *Source* → **GitHub Actions**. Sin esto no se publica. Si ya se había unido algo, en *Actions* → *Galería* → *Run workflow*.
- **Quién puede aceptar propuestas:** *Collaborators* → *Add people*. Conviene que haya al menos dos personas.
- **Que nadie escriba en `main` sin querer:** *Rules* → *Rulesets* → *New branch ruleset*, para la rama por defecto, con *Require a pull request before
  merging* y *Require status checks to pass*. Como obligatorias, pon solo las que se pasan siempre: `soluciones (cpp)`, `soluciones (py)` y `fichas`. Si pones
  otra, una propuesta que solo trae una solución se queda esperándola y no se puede unir.

## Las imágenes del README

Salen de la propia aplicación. Si cambia su aspecto, `python3 docs/imagenes.py` las vuelve a hacer: necesita `pip install playwright pillow` y, para la
animación, `ffmpeg` y `gifsicle`.

## Seguridad

Las comprobaciones ejecutan el código de cada propuesta. Lo hacen en una máquina de GitHub de usar y tirar, sin permisos ni contraseñas, así que no puede tocar
nada. Para que siga siendo verdad, en `.github/workflows/` no cambies `pull_request` por `pull_request_target`, ni añadas permisos de escritura o secretos a lo que
ejecuta soluciones: le daría al código de cualquiera permiso para escribir aquí.

En tu ordenador, en cambio, un programa se ejecuta con tus permisos. Antes de abrir en la aplicación la propuesta de alguien, léela.
