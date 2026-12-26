"""---
titulo: La mochila con varias copias de cada cosa
problema: https://cses.fi/problemset/task/1159
original: Book Shop II
tema: dp
nivel: 2
autor: ejemplo
vistas:
  precio: lista  # 1d fija list
  paginas: lista  # 1d fija list
  copias: lista  # 1d list
  dp: lista  # 1d list
entrada: |
  4 9
  3 2 5 4
  5 3 8 7
  1 5 1 2
salida: |
  15
---"""
# Comprar hasta k copias de un libro es elegir entre paquetes de 1, 2, 4… copias y uno con las que sobren:
# con ellos sale cualquier cantidad. Y con los paquetes es la mochila de siempre.
n, x = map(int, input().split())
precio = list(map(int, input().split()))
paginas = list(map(int, input().split()))
copias = list(map(int, input().split()))
dp = [0] * (x + 1)
for i in range(n):
    p = 1
    while copias[i] > 0:
        k = min(p, copias[i])               # un paquete de k copias
        copias[i] -= k
        p *= 2
        cuesta, gana = k * precio[i], k * paginas[i]
        for c in range(x, cuesta - 1, -1):
            dp[c] = max(dp[c], dp[c - cuesta] + gana)
print(dp[x])
