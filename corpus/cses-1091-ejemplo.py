"""---
titulo: Entradas para un concierto
problema: https://cses.fi/problemset/task/1091
original: Concert Tickets
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  precio: lista  # 1d fija list
  libre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta
entrada: |
  5 4
  5 3 7 8 5
  4 8 3 6
salida: |
  3
  8
  -1
  5
---"""
# Cada cliente se lleva la entrada más cara que puede pagar. Con los precios en orden, bisect dice cuál es; si ya está vendida, vale la siguiente más barata: libre[i] salta por
# encima de las vendidas, como en un union-find.
from bisect import bisect_right


def busca(i):                               # la primera sin vender, de la i hacia abajo. La 0 es que no queda ninguna
    while libre[i] != i:
        libre[i] = libre[libre[i]]
        i = libre[i]
    return i


n, m = map(int, input().split())
precio = [0] + sorted(map(int, input().split()))
libre = list(range(n + 1))
for maximo in map(int, input().split()):
    i = busca(bisect_right(precio, maximo) - 1)
    if i == 0:
        print(-1)
    else:
        print(precio[i])
        libre[i] = i - 1
