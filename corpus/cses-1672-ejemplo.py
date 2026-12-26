"""---
titulo: Floyd-Warshall
problema: https://cses.fi/problemset/task/1672
original: Shortest Routes II
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  d: rejilla  # 2d dos_indices list
entrada: |
  4 5 3
  1 2 5
  1 3 9
  2 3 3
  3 4 2
  1 4 12
  1 3
  1 4
  2 4
salida: |
  8
  10
  5
---"""
# La distancia entre todas las parejas a la vez. Tras la vuelta k, d[i][j] es lo que se tarda pasando solo
# por ciudades de la 1 a la k: o no se pasa por k, o se va hasta ella y de ella al final. El bucle de k
# tiene que ir fuera.
n, m, q = map(int, input().split())
INF = float("inf")
d = [[INF] * (n + 1) for _ in range(n + 1)]
for i in range(1, n + 1):
    d[i][i] = 0
for _ in range(m):
    a, b, c = map(int, input().split())
    d[a][b] = d[b][a] = min(d[a][b], c)
for k in range(1, n + 1):
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            d[i][j] = min(d[i][j], d[i][k] + d[k][j])
for _ in range(q):
    a, b = map(int, input().split())
    print(d[a][b] if d[a][b] < INF else -1)
