"""---
titulo: Tabla dispersa: mínimos que no cambian
problema: https://cses.fi/problemset/task/1647
original: Static Range Minimum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  tabla: rejilla  # 2d_desigual crece dos_indices list no_nodos
  antes: lista  # 1d list
entrada: |
  8 4
  3 2 4 5 1 1 5 3
  2 4
  5 6
  1 8
  3 3
salida: |
  2
  1
  1
  4
---"""
# tabla[k][i]: el mínimo de los 2^k que empiezan en i. Dos trozos que se pisan cubren cualquier rango.
n, q = map(int, input().split())
tabla = [list(map(int, input().split()))]
k = 1
while 1 << k <= n:
    antes, medio = tabla[k - 1], 1 << k - 1
    tabla.append([min(antes[i], antes[i + medio]) for i in range(n - (1 << k) + 1)])
    k += 1
for _ in range(q):
    a, b = map(int, input().split())
    a -= 1                                  # el rango es [a, b)
    k = (b - a).bit_length() - 1
    print(min(tabla[k][a], tabla[k][b - (1 << k)]))
