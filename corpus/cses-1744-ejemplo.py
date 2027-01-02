"""---
titulo: Cortar un rectángulo en cuadrados
problema: https://cses.fi/problemset/task/1744
original: Rectangle Cutting
tema: dp
nivel: 2
autor: ejemplo
vistas:
  cortes: rejilla  # 2d dos_indices list
entrada: |
  3 5
salida: |
  3
---"""
# Un rectángulo a × b que no es cuadrado se corta en dos por algún sitio: se prueban todos los cortes.
a, b = map(int, input().split())
cortes = [[10**9] * (b + 1) for _ in range(a + 1)]
for i in range(1, a + 1):
    for j in range(1, b + 1):
        if i == j:
            cortes[i][j] = 0
        for k in range(1, i):
            cortes[i][j] = min(cortes[i][j], cortes[k][j] + cortes[i - k][j] + 1)
        for k in range(1, j):
            cortes[i][j] = min(cortes[i][j], cortes[i][k] + cortes[i][j - k] + 1)
print(cortes[a][b])
