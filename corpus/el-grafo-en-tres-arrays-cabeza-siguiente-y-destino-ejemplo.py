"""---
titulo: El grafo en tres arrays: cabeza, siguiente y destino
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  dist: lista  # 1d list
  cola: cola  # 1d crece deque mengua
entrada: |
  6 6
  1 2
  1 3
  2 4
  3 4
  4 5
  5 6
salida: |
  0 1 1 2 3 4
---"""
# Las aristas de cada vértice forman una lista enlazada: cabeza[u] es la primera, siguiente[i] la que va
# detrás de la i y destino[i], a dónde lleva. Son tres arrays de tamaño fijo: es la manera más rápida de
# guardar un grafo.
from collections import deque


def une(u, v):
    destino.append(v)
    siguiente.append(cabeza[u])
    cabeza[u] = len(destino) - 1


n, m = map(int, input().split())
cabeza = [0] * (n + 1)
siguiente, destino = [0], [0]               # la arista 0 no existe: es «no hay más»
for _ in range(m):
    a, b = map(int, input().split())
    une(a, b)
    une(b, a)
dist = [-1] * (n + 1)
dist[1] = 0
cola = deque([1])
while cola:
    u = cola.popleft()
    i = cabeza[u]
    while i != 0:
        v = destino[i]
        if dist[v] == -1:
            dist[v] = dist[u] + 1
            cola.append(v)
        i = siguiente[i]
print(*dist[1:])
