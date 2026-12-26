"""---
titulo: Tabla hash con listas
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  tabla: cubetas  # 2d_desigual cubetas fila_crece list no_nodos
entrada: |
  10
  mete 15
  mete 22
  mete 8
  mete 3
  mete 10
  busca 22
  mete 41
  busca 29
  mete 22
  mete 6
salida: |
  sí
  no
---"""
# La función h dice en qué lista mirar. Dos claves distintas pueden caer en la misma: por eso hay listas.
M = 7
tabla = [[] for _ in range(M)]


def h(x):
    return x % M


for _ in range(int(input())):
    orden, x = input().split()
    x = int(x)
    esta = x in tabla[h(x)]
    if orden == "busca":
        print("sí" if esta else "no")
    elif not esta:
        tabla[h(x)].append(x)
