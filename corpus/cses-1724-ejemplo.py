"""---
titulo: El camino más corto de exactamente k pasos
problema: https://cses.fi/problemset/task/1724
original: Graph Paths II
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # 2d dos_indices list
  res: rejilla  # 2d dos_indices list
  c[]: rejilla  # 2d dos_indices list
entrada: |
  3 4 4
  1 2 4
  2 3 1
  3 1 2
  3 2 3
salida: |
  9
---"""
# Como contar caminos con potencias de matrices, pero cambiando la suma por el mínimo y el producto por la
# suma: de todos los sitios donde se puede parar a mitad, el que menos cueste.
INF = float("inf")


def por(a, b):
    c = [[INF] * n for _ in range(n)]
    for i in range(n):
        for h in range(n):
            if a[i][h] == INF:
                continue
            for j in range(n):
                c[i][j] = min(c[i][j], a[i][h] + b[h][j])
    return c


n, m, k = map(int, input().split())
g = [[INF] * n for _ in range(n)]
for _ in range(m):
    a, b, c = map(int, input().split())
    g[a - 1][b - 1] = min(g[a - 1][b - 1], c)
res = [[INF] * n for _ in range(n)]
for i in range(n):
    res[i][i] = 0
while k > 0:
    if k % 2 == 1:
        res = por(res, g)
    g = por(g, g)
    k //= 2
print(res[0][n - 1] if res[0][n - 1] < INF else -1)
