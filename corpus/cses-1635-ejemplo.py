"""---
titulo: De cuántas maneras se paga x, si importa el orden
problema: https://cses.fi/problemset/task/1635
original: Coin Combinations I
tema: dp
nivel: 1
autor: ejemplo
vistas:
  monedas: lista  # 1d fija list
  maneras: lista  # 1d list
entrada: |
  3 9
  2 3 5
salida: |
  8
---"""
# La última moneda puede ser cualquiera: maneras[x] = suma de maneras[x - c]. El bucle de fuera va por la
# cantidad y el de dentro por las monedas; al revés se contaría cada grupo de monedas una sola vez, sin
# mirar el orden.
MOD = 10**9 + 7
n, x = map(int, input().split())
monedas = list(map(int, input().split()))
maneras = [0] * (x + 1)
maneras[0] = 1
for s in range(1, x + 1):
    for c in monedas:
        if c <= s:
            maneras[s] = (maneras[s] + maneras[s - c]) % MOD
print(maneras[x])
