"""---
titulo: Películas para k amigos
problema: https://cses.fi/problemset/task/1632
original: Movie Festival II
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  pelis: lista  # 2d crece ordena parejas tuple_list
  libre: lista  # 1d crece list mengua
entrada: |
  6 2
  1 5
  8 10
  3 6
  2 9
  6 8
  4 7
salida: |
  4
---"""
# Por orden de final, como con uno solo. De los amigos que ya estén libres va el que se liberó más tarde:
# los que llevan más rato sin hacer nada sirven también para las que empiezan antes.
from bisect import bisect_right

n, k = map(int, input().split())
pelis = []                                  # (final, principio)
for _ in range(n):
    ini, fin = map(int, input().split())
    pelis.append((fin, ini))
pelis.sort()
libre = [0] * k                             # cuándo acaba lo que está viendo cada uno, en orden
vistas = 0
for fin, ini in pelis:
    i = bisect_right(libre, ini)
    if i == 0:                              # todos están ocupados
        continue
    libre.pop(i - 1)
    libre.append(fin)                       # acaba después que todos los demás: sigue en orden
    vistas += 1
print(vistas)
