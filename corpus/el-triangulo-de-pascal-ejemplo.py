"""---
titulo: El triángulo de Pascal
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
entrada: |
  6
salida: |
  1 6 15 20 15 6 1
---"""
# C(n, k) = C(n-1, k-1) + C(n-1, k): o se coge el último o no.
n = int(input())
c = [[0] * (n + 1) for _ in range(n + 1)]
for i in range(n + 1):
    c[i][0] = 1
    for j in range(1, i + 1):
        c[i][j] = c[i - 1][j - 1] + c[i - 1][j]
print(*c[n])
