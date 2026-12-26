"""---
titulo: Cuatro maneras de ordenar, y cuánto cuesta cada una
problema: https://cses.fi/problemset/task/1162
original: Sorting Methods
tema: ordenar
nivel: 3
autor: ejemplo
vistas:
  p: funcional  # 1d fija leida list salta todos_saltan
  bit: fenwick  # 1d cuenta list lowbit1
  visto: lista  # 1d list no_enteros
  fin: lista  # 1d crece list
entrada: |
  6
  3 5 1 6 2 4
salida: |
  7 3 3 4
---"""
# Cambiando vecinos, hay que deshacer cada inversión. Cambiando dos cualesquiera, n menos los ciclos.
# Moviendo uno a donde sea, se quedan quietos los de la subsecuencia creciente más larga. Y mandándolos al
# principio, los últimos que ya estén en orden: n, n-1, n-2…
from bisect import bisect_left

n = int(input())
p = [0, *map(int, input().split())]

inversiones = 0
bit = [0] * (n + 1)
for i in range(1, n + 1):
    menores = 0                             # de los que tiene delante
    k = p[i]
    while k > 0:
        menores += bit[k]
        k -= k & -k
    k = p[i]
    while k <= n:
        bit[k] += 1
        k += k & -k
    inversiones += i - 1 - menores

ciclos = 0
visto = [False] * (n + 1)
for i in range(1, n + 1):
    if visto[i]:
        continue
    ciclos += 1
    j = i
    while not visto[j]:
        visto[j] = True
        j = p[j]

fin = []                                    # fin[k]: en qué acaba la mejor de k + 1
for i in range(1, n + 1):
    k = bisect_left(fin, p[i])
    if k == len(fin):
        fin.append(p[i])
    else:
        fin[k] = p[i]

quietos = 0
for i in range(n, 0, -1):
    if p[i] == n - quietos:
        quietos += 1
print(inversiones, n - ciclos, n - len(fin), n - quietos)
