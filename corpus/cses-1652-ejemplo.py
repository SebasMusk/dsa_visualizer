"""---
titulo: Árboles en un rectángulo del bosque
problema: https://cses.fi/problemset/task/1652
original: Forest Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  bosque: rejilla  # dos_indices fija list textos
  pre: rejilla  # 2d dos_indices list
entrada: |
  4 3
  .*..
  *.**
  **..
  ****
  2 2 3 4
  3 1 3 1
  1 1 2 2
salida: |
  3
  1
  2
---"""
# pre[i][j]: los que hay en el rectángulo desde la esquina. Cualquier otro sale sumando y restando cuatro.
n, q = map(int, input().split())
bosque = [input() for _ in range(n)]
pre = [[0] * (n + 1) for _ in range(n + 1)]
for i in range(1, n + 1):
    for j in range(1, n + 1):
        pre[i][j] = pre[i - 1][j] + pre[i][j - 1] - pre[i - 1][j - 1] + (bosque[i - 1][j - 1] == "*")
for _ in range(q):
    y1, x1, y2, x2 = map(int, input().split())
    print(pre[y2][x2] - pre[y1 - 1][x2] - pre[y2][x1 - 1] + pre[y1 - 1][x1 - 1])
