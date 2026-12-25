"""---
titulo: Alfiles que no se amenazan
problema: https://cses.fi/problemset/task/2176
original: Counting Bishops
tema: dp
nivel: 3
autor: ejemplo
vistas:
  largos: lista  # 1d list
  dp: lista  # 1d list
  nuevo: lista  # 1d cuenta list
  blancas: lista  # 1d fija list
  negras: lista  # 1d fija list
entrada: |
  3 2
salida: |
  26
---"""
# Un alfil nunca cambia de color: los de las blancas y los de las negras van por separado. En un color, sus diagonales en un sentido se ponen de la más corta a la más larga; en la
# siguiente, cada alfil ya puesto quita justo una casilla.
MOD = 10**9 + 7


def maneras(color):                     # dp[j]: con j alfiles en las casillas de ese color
    largos = sorted(n - abs(n - 1 - s) for s in range(color, 2 * n - 1, 2))
    dp = [1]
    for largo in largos:
        nuevo = dp + [0]
        for j in range(len(dp)):
            if largo > j:
                nuevo[j + 1] += dp[j] * (largo - j)
        dp = [x % MOD for x in nuevo]
    return dp


n, k = map(int, input().split())
blancas, negras = maneras(0), maneras(1)
total = 0
for j in range(k + 1):
    if j < len(blancas) and k - j < len(negras):
        total += blancas[j] * negras[k - j]
print(total % MOD)
