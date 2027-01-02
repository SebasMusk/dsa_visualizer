"""---
titulo: El camino más largo: diámetro con dos BFS
problema: https://cses.fi/problemset/task/1131
original: Tree Diameter
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dist: lista  # 1d list
  cola: cola  # 1d crece deque mengua
entrada: |
  7
  1 2
  1 3
  3 4
  3 5
  5 6
  6 7
salida: |
  5
---"""
# El nodo más lejano a cualquiera es un extremo del camino más largo; el más lejano a él, el otro.
from collections import deque
n = int(input())
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)

def mas_lejano(s):
    dist = [-1] * (n + 1)
    dist[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                cola.append(v)
    return u, dist[u]                   # el último en salir de la cola es el más lejano

extremo, _ = mas_lejano(1)
otro, largo = mas_lejano(extremo)
print(largo)
