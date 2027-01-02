"""---
titulo: Reordenar letras sin dos iguales seguidas
problema: https://cses.fi/problemset/task/2421
original: Counting Reorders
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  fact: lista  # 1d list
  inv: lista  # 1d fija list
  dp: lista  # 1d list
  cortes: lista  # 1d list
  nuevo: lista  # 1d list
entrada: |
  aabbc
salida: |
  12
---"""
# Las c copias de una letra se pegan en j bloques: hay C(c-1, j-1) maneras de cortarlas. Se mezclan los bloques de todas las letras. Donde dos bloques de la misma letra quedan juntos
# se ha contado de más: sumando y restando según los pegados que haya, solo quedan las buenas.
MOD = 10**9 + 7
s = input()
n = len(s)
fact = [1] * (n + 1)
for i in range(1, n + 1):
    fact[i] = fact[i - 1] * i % MOD
inv = [pow(f, MOD - 2, MOD) for f in fact]
dp = [1]                                # dp[b]: con b bloques ya mezclados, y dividido entre b!, que sale de los números combinatorios de mezclarlos
for letra in sorted(set(s)):
    c = s.count(letra)
    cortes = [0] + [fact[c - 1] * inv[j - 1] % MOD * inv[c - j] % MOD * inv[j] % MOD for j in range(1, c + 1)]
    nuevo = [0] * (len(dp) + c)
    for b in range(len(dp)):
        for j in range(1, c + 1):
            nuevo[b + j] = (nuevo[b + j] + dp[b] * cortes[j]) % MOD
    dp = nuevo
total = 0
for b in range(len(dp)):
    total += (-1) ** (n - b) * dp[b] * fact[b]
print(total % MOD)
