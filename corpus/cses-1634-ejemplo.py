"""---
titulo: Monedas: DP en una lista
problema: https://cses.fi/problemset/task/1634
original: Minimizing Coins
tema: dp
nivel: 1
autor: ejemplo
vistas:
  monedas: lista  # 1d fija list
  dp: lista  # 1d list
entrada: |
  3 11
  1 5 7
salida: |
  3
---"""
# dp[i]: con cuántas monedas, como poco, se paga i. La última es alguna de las que hay: se prueban todas,
# y para lo que falta, i - c, ya se sabe la respuesta.
INF = 10**9
n, x = map(int, input().split())
monedas = list(map(int, input().split()))
dp = [INF] * (x + 1)
dp[0] = 0
for i in range(1, x + 1):
    for c in monedas:
        if c <= i:
            dp[i] = min(dp[i], dp[i - c] + 1)
print(dp[x] if dp[x] < INF else -1)
