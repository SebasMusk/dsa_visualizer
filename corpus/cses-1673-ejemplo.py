"""---
titulo: La mayor puntuación: ciclos que suman sin fin
problema: https://cses.fi/problemset/task/1673
original: High Score
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas fija tuple_list
  llega: lista  # 1d list no_enteros
  d: lista  # 1d list no_enteros
entrada: |
  4 5
  1 2 3
  2 4 -1
  1 3 -2
  3 4 7
  1 4 4
salida: |
  5
---"""
# Bellman-Ford buscando el máximo. Si en la vuelta n algo mejora todavía, hay un ciclo que suma: solo
# importa si se llega a él desde 1 y desde él se llega a n.
def mejor():
    d = [-INF] * (n + 1)
    d[1] = 0
    for vuelta in range(1, n + 1):
        for a, b, w in aristas:
            if d[a] == -INF or not llega[b] or d[a] + w <= d[b]:
                continue
            d[b] = d[a] + w
            if vuelta == n:
                return -1
    return d[n]


INF = float("inf")
n, m = map(int, input().split())
aristas = [tuple(map(int, input().split())) for _ in range(m)]
llega = [False] * (n + 1)                   # desde qué nodos se llega a n
llega[n] = True
for i in range(n):
    for a, b, w in aristas:
        if llega[b]:
            llega[a] = True
print(mejor())
