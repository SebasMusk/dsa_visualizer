"""---
titulo: Bellman-Ford
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas fija tuple_list
  dist: lista  # 1d list recorre_fila
entrada: |
  5 7
  1 2 6
  1 3 7
  2 4 5
  3 4 -3
  2 5 -4
  4 2 -2
  3 5 9
salida: |
  0 2 7 4 -2
---"""
# Con aristas negativas no vale Dijkstra. Se repasan todas las aristas n - 1 veces: un camino mínimo no tiene más.
n, m = map(int, input().split())
aristas = [tuple(map(int, input().split())) for _ in range(m)]
INF = 10 ** 9
dist = [INF] * (n + 1)
dist[1] = 0
for vuelta in range(n - 1):
    cambia = False
    for a, b, w in aristas:
        if dist[a] < INF and dist[a] + w < dist[b]:
            dist[b] = dist[a] + w
            cambia = True
    if not cambia:                      # ya no mejora nada: se puede parar antes
        break
print(*["-" if d == INF else d for d in dist[1:]])
