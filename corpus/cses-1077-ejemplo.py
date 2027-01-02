"""---
titulo: Ventana que se desliza: igualarlos con el menor coste
problema: https://cses.fi/problemset/task/1077
original: Sliding Window Cost
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  lado: lista  # 1d list
  hay: lista  # 1d cuenta list
  suma: lista  # 1d cuenta list
  bajos: monticulo  # 2d dos_indices heapq parejas tuple_list
  altos: monticulo  # 2d dos_indices heapq parejas tuple_list
entrada: |
  6 3
  4 1 7 3 3 9
salida: |
  6 6 4 6
---"""
# Lo mejor es llevarlos todos a la mediana. Se guardan en dos montículos: los bajos, con la mediana arriba, y los altos. Con lo que suma cada mitad, el coste es una cuenta. El que sale
# de la ventana no se busca: se descuenta, y se tira cuando llega arriba.
from heapq import heappush, heappop


def limpia(h):
    while h and h[0][1] <= i - k:
        heappop(h)


def pasa(de, a, d):                         # el primero de un montículo, al otro
    limpia(de)
    v, j = heappop(de)
    heappush(a, (-v, j))
    lado[j] = 1 - d
    for m, s in ((d, -1), (1 - d, 1)):
        hay[m] += s
        suma[m] += s * x[j]


n, k = map(int, input().split())
x = list(map(int, input().split()))
bajos, altos = [], []                       # (-valor, sitio) y (valor, sitio)
lado = [0] * n                              # 0, en los bajos; 1, en los altos
hay, suma = [0, 0], [0, 0]                  # de los que siguen en la ventana
for i in range(n):
    if not bajos or x[i] <= -bajos[0][0]:
        heappush(bajos, (-x[i], i))
    else:
        heappush(altos, (x[i], i))
        lado[i] = 1
    hay[lado[i]] += 1
    suma[lado[i]] += x[i]
    if i >= k:
        sale = i - k
        hay[lado[sale]] -= 1
        suma[lado[sale]] -= x[sale]
    while hay[0] > hay[1] + 1:
        pasa(bajos, altos, 0)
    while hay[0] < hay[1]:
        pasa(altos, bajos, 1)
    limpia(bajos)
    if i >= k - 1:
        mediana = -bajos[0][0]
        print(mediana * hay[0] - suma[0] + suma[1] - mediana * hay[1], end=" ")
print()
