"""---
titulo: Elegir programadores y artistas
problema: https://cses.fi/problemset/task/2426
original: Programmers and Artists
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  p: lista  # 2d ordena parejas tuple_list
  programan: lista  # 1d fija list
  pintan: lista  # 1d fija list
  res: lista  # 1d list
  pq: monticulo  # 1d heapq list
  delante: lista  # 1d fija list raiz_negativa
  detras: lista  # 1d fija list
entrada: |
  2 1 5
  7 3
  4 8
  6 5
  9 9
  2 6
salida: |
  24
---"""
# Se ordenan por cuánto mejor programan que pintan. Entre los elegidos, los programadores van delante: si
# no, cambiando a dos de papel se gana. Se prueba cada corte, con los a mejores de delante y los b mejores
# de detrás, que se llevan con una cola de prioridad.
from heapq import heappush, heappop


def mejores(v, k):                          # res[i]: lo que suman los k mayores de los i primeros; -1 si no hay bastantes
    res = [-1] * (len(v) + 1)
    if k == 0:
        res[0] = 0
    pq = []
    suma = 0
    for i, x in enumerate(v):
        heappush(pq, x)
        suma += x
        if len(pq) > k:                     # sobra el más pequeño
            suma -= heappop(pq)
        if len(pq) == k:
            res[i + 1] = suma
    return res


a, b, n = map(int, input().split())
p = [tuple(map(int, input().split())) for _ in range(n)]
p.sort(key=lambda t: t[1] - t[0])
programan = [x for x, y in p]
pintan = [y for x, y in reversed(p)]
delante, detras = mejores(programan, a), mejores(pintan, b)
mejor = 0
for i in range(n + 1):
    if delante[i] >= 0 and detras[n - i] >= 0:
        mejor = max(mejor, delante[i] + detras[n - i])
print(mejor)
