"""---
titulo: Cortar palos para que queden casi iguales
problema: https://cses.fi/problemset/task/3401
original: Stick Difference
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  pq: monticulo  # 2d heapq tuple_list
  X: lista  # 1d crece list
  P: lista  # 1d crece list seguidos
  trozos: monticulo  # 2d heapq tuple_list
  ventana: cola  # 1d crece deque mengua
entrada: |
  3 4
  9 4 6
salida: |
  2 2 1 1
---"""
# Cortar siempre el más largo da el menor de los largos posibles, X; y a la vez se sabe cuánto mide como
# mucho el más corto, P. Con más cortes de los justos, el corto tampoco puede pasar de T: el número n + k
# de todos los trozos que se pueden sacar, de mayor a menor. Para cada k se busca entre los j primeros
# cortes el que deja menos diferencia, X - min(P, T).
from collections import deque
from heapq import heapify, heappop, heappush, heapreplace


def siguiente():                            # de todos los trozos que se pueden sacar, el siguiente más largo
    t, i, c = trozos[0]
    heapreplace(trozos, (-(a[i] // (c + 1)), i, c + 1))
    return -t


n, m = map(int, input().split())
a = list(map(int, input().split()))
X, P = [], []                               # cortando j veces el más largo: el más largo y el más corto
pq = [(-v, i, 1) for i, v in enumerate(a)]
heapify(pq)
corto = min(a)
for j in range(m + 1):
    largo, i, c = heappop(pq)
    X.append(-largo)
    P.append(corto)
    if c < a[i]:                            # si ya son todos de 1, no se puede cortar más
        c += 1
    heappush(pq, (-((a[i] + c - 1) // c), i, c))
    corto = min(corto, a[i] // c)

trozos = [(-v, i, 1) for i, v in enumerate(a)]
heapify(trozos)
for _ in range(n):
    siguiente()
ventana = deque()                           # los j en los que manda P, de menor a mayor X - P
libre = 0                                   # el último j en el que manda T
for k in range(1, m + 1):
    T = siguiente()
    while ventana and X[ventana[-1]] - P[ventana[-1]] >= X[k] - P[k]:
        ventana.pop()
    ventana.append(k)
    while libre + 1 <= k and P[libre + 1] >= T:
        libre += 1
    while ventana and ventana[0] <= libre:
        ventana.popleft()
    mejor = X[libre] - min(P[libre], T)
    if ventana:
        mejor = min(mejor, X[ventana[0]] - P[ventana[0]])
    print(mejor, end=" ")
print()
