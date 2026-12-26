"""---
titulo: Viajes en ascensor
problema: https://cses.fi/problemset/task/1653
original: Elevator Rides
tema: dp
nivel: 3
autor: ejemplo
vistas:
  peso: lista  # 1d fija list
  dp: lista  # 2d dos_indices parejas tuple_list
entrada: |
  4 10
  4 8 6 1
salida: |
  2
---"""
# dp[mask]: con la gente de mask ya arriba, menos viajes y, a igualdad, menos peso en el último.
n, x = map(int, input().split())
peso = list(map(int, input().split()))
dp = [(n + 1, 0)] * (1 << n)                # (viajes, lo que lleva el último)
dp[0] = (1, 0)
for mask in range(1, 1 << n):
    for i in range(n):
        if not mask >> i & 1:
            continue
        viajes, lleva = dp[mask ^ 1 << i]   # el último en subir es i
        if lleva + peso[i] <= x:
            lleva += peso[i]
        else:
            viajes += 1
            lleva = peso[i]
        dp[mask] = min(dp[mask], (viajes, lleva))
print(dp[-1][0])
