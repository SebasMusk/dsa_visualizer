"""---
titulo: Hacer k parejas que se parezcan lo más posible, para cada k
problema: https://cses.fi/problemset/task/3402
original: Minimum Cost Pairs
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  d: lista  # 1d list no_enteros
  izq: lista  # 1d list
  der: lista  # 1d list
  quitada: lista  # 1d list no_enteros
  pq: monticulo  # 2d dos_indices heapq tuple_list
entrada: |
  8
  4 1 9 6 12 5 14 9
salida: |
  0 1 3 6
---"""
# Ordenados, cada pareja son dos vecinos: hay que elegir k distancias que no estén pegadas. Se coge
# siempre la menor; pero en su lugar se deja «las dos de al lado menos ella», que es lo que costaría
# arrepentirse. Un montículo da la menor, y una lista enlazada dice quién hay al lado.
from heapq import heapify, heappop, heappush

n = int(input())
x = sorted(map(int, input().split()))
NUNCA = 10**15
d = [NUNCA] * (n + 1)                       # d[i]: del i-ésimo al siguiente, contando desde 1
for i in range(1, n):
    d[i] = x[i] - x[i - 1]
izq = [i - 1 for i in range(n + 1)]
der = [i + 1 for i in range(n + 1)]
quitada = [False] * (n + 1)
pq = [(d[i], i) for i in range(1, n)]
heapify(pq)
total = 0
for k in range(n // 2):
    while quitada[pq[0][1]] or pq[0][0] != d[pq[0][1]]:
        heappop(pq)
    coste, i = heappop(pq)
    a, b = izq[i], der[i]
    total += coste
    print(total, end=" ")
    d[i] = min(NUNCA, d[a] + d[b] - d[i])
    if a > 0:
        quitada[a] = True
        izq[i] = izq[a]
        der[izq[a]] = i
    if b < n:
        quitada[b] = True
        der[i] = der[b]
        izq[der[b]] = i
    heappush(pq, (d[i], i))
print()
