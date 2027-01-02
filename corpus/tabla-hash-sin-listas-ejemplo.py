"""---
titulo: Tabla hash sin listas
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  tabla: lista  # 1d list no_enteros
entrada: |
  9
  mete 25
  mete 14
  mete 36
  mete 4
  busca 36
  mete 15
  busca 47
  mete 3
  busca 14
salida: |
  sí
  no
  sí
---"""
# Si el sitio de x está ocupado, se prueba el siguiente, y el siguiente… hasta encontrarlo o dar con un hueco.
M = 11
tabla = [None] * M


def sitio(x):
    i = x % M
    while tabla[i] is not None and tabla[i] != x:
        i = (i + 1) % M
    return i


for _ in range(int(input())):
    orden, x = input().split()
    x = int(x)
    if orden == "mete":
        tabla[sitio(x)] = x
    else:
        print("sí" if tabla[sitio(x)] == x else "no")
