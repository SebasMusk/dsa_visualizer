"""---
titulo: Caminos de exactamente k pasos
problema: https://cses.fi/problemset/task/1723
original: Graph Paths I
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # 2d cuenta dos_indices list
  res: rejilla  # 2d dos_indices list
  c: rejilla  # 2d dos_indices list
entrada: |
  3 4 5
  1 2
  2 3
  3 1
  3 2
salida: |
  1
---"""
# En la matriz del grafo, cuántas aristas hay de a a b. Su cuadrado dice cuántos caminos de 2 pasos,
# porque suma por todos los sitios donde se puede parar; y su potencia k, los de k.
MOD = 10**9 + 7


def por(a, b):
    c = [[0] * n for _ in range(n)]
    for i in range(n):
        for h in range(n):
            for j in range(n):
                c[i][j] = (c[i][j] + a[i][h] * b[h][j]) % MOD
    return c


n, m, k = map(int, input().split())
g = [[0] * n for _ in range(n)]
for _ in range(m):
    a, b = map(int, input().split())
    g[a - 1][b - 1] += 1
res = [[0] * n for _ in range(n)]
for i in range(n):
    res[i][i] = 1
while k > 0:
    if k & 1:
        res = por(res, g)
    g = por(g, g)
    k >>= 1
print(res[0][n - 1])
