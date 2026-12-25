"""---
titulo: Reordenar letras sin dos iguales seguidas
problema: https://cses.fi/problemset/task/2421
original: Counting Reorders
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  dp: lista  # 1d list
  nuevo: lista  # 1d cuenta list
entrada: |
  aabbc
salida: |
  12
---"""
# Las c copias de una letra se pegan en j bloques: hay C(c-1, j-1) maneras de cortarlas. Se mezclan los bloques de todas las letras. Donde dos bloques de la misma letra quedan juntos
# se ha contado de más: sumando y restando según los pegados que haya, solo quedan las buenas.
from math import comb

MOD = 10**9 + 7
s = input()
dp = [1]                                # dp[b]: con b bloques ya mezclados
for letra in sorted(set(s)):
    c = s.count(letra)
    nuevo = [0] * (len(dp) + c)
    for b in range(len(dp)):
        for j in range(1, c + 1):
            nuevo[b + j] += dp[b] * comb(c - 1, j - 1) * comb(b + j, j)
    dp = [x % MOD for x in nuevo]
total = 0
for b in range(len(dp)):
    total += (-1) ** (len(s) - b) * dp[b]
print(total % MOD)
