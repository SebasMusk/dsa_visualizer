"""---
titulo: La mediana de cada ventana
problema: https://cses.fi/problemset/task/1076
original: Sliding Window Median
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  es_menor: lista  # 1d list no_enteros
  menores: monticulo  # 2d dos_indices heapq parejas tuple_list
  mayores: monticulo  # 2d dos_indices heapq parejas tuple_list
entrada: |
  8 3
  2 4 3 5 8 1 2 1
salida: |
  3 4 5 5 2 1
---"""
# Dos montículos: en uno los menores, con el mayor de ellos arriba, que es siempre la mediana; en el otro, los mayores. El que sale de la ventana no se busca: se descuenta, y se tira
# cuando llega arriba.
from heapq import heappush, heappop


def limpia(h):
    while h and h[0][1] <= i - k:
        heappop(h)


n, k = map(int, input().split())
a = list(map(int, input().split()))
menores, mayores = [], []                   # (-valor, sitio) y (valor, sitio)
es_menor = [False] * n
hay = 0                                     # cuántos de los menores siguen en la ventana
for i in range(n):
    if not menores or a[i] <= -menores[0][0]:
        heappush(menores, (-a[i], i))
        es_menor[i] = True
        hay += 1
    else:
        heappush(mayores, (a[i], i))
    if i >= k and es_menor[i - k]:
        hay -= 1
    mitad = (min(i + 1, k) + 1) // 2
    while hay > mitad:
        limpia(menores)
        v, j = heappop(menores)
        heappush(mayores, (-v, j))
        es_menor[j] = False
        hay -= 1
    while hay < mitad:
        limpia(mayores)
        v, j = heappop(mayores)
        heappush(menores, (-v, j))
        es_menor[j] = True
        hay += 1
    limpia(menores)
    if i >= k - 1:
        print(-menores[0][0], end=" ")
print()
