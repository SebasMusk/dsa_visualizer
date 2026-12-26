"""---
titulo: Los menos colores posibles
problema: https://cses.fi/problemset/task/3308
original: Graph Coloring
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  vecinos: lista  # 1d list
  libre: lista  # 1d list no_enteros
  dp: lista  # 1d list
  grupo: lista  # 1d list
  color: lista  # 1d list
entrada: |
  4 4
  1 2
  2 3
  1 3
  3 4
salida: |
  3
  3 1 2 1
---"""
# dp[mask]: cuántos colores hacen falta para los nodos de mask. El último color se lo lleva un grupo sin
# aristas entre ellos, y se prueba con todos los grupos que hay dentro de mask.
n, m = map(int, input().split())
vecinos = [0] * n
for _ in range(m):
    a, b = map(int, input().split())
    vecinos[a - 1] |= 1 << b - 1
    vecinos[b - 1] |= 1 << a - 1
todos = (1 << n) - 1
libre = [True] * (1 << n)                   # ¿ninguno es vecino de otro?
for mask in range(1, 1 << n):
    u = mask.bit_length() - 1
    resto = mask ^ 1 << u
    libre[mask] = libre[resto] and vecinos[u] & resto == 0
dp, grupo = [n + 1] * (1 << n), [0] * (1 << n)
dp[0] = 0
for mask in range(1, 1 << n):
    g = mask
    while g > 0:
        if libre[g] and dp[mask ^ g] + 1 < dp[mask]:
            dp[mask] = dp[mask ^ g] + 1
            grupo[mask] = g
        g = (g - 1) & mask
color = [0] * n
k, mask = 0, todos
while mask > 0:
    k += 1
    for u in range(n):
        if grupo[mask] >> u & 1:
            color[u] = k
    mask ^= grupo[mask]
print(k)
print(*color)
