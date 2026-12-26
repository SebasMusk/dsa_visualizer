"""---
titulo: Repartir en equipos sin demasiada diferencia
problema: https://cses.fi/problemset/task/1665
original: Coding Company
tema: dp
nivel: 3
autor: ejemplo
vistas:
  t: lista  # 1d fija list
  dp: rejilla  # 2d dos_indices list
  sig: rejilla  # 2d dos_indices list seguidos
entrada: |
  4 3
  5 2 4 3
salida: |
  13
---"""
# Ordenados, un equipo se abre con el más flojo y se cierra con el más fuerte. Se cuenta por cuántos
# equipos hay abiertos y cuánta diferencia llevan: al pasar de uno al siguiente, cada equipo abierto suma
# lo que se llevan los dos.
MOD = 10**9 + 7
n, x = map(int, input().split())
t = sorted(map(int, input().split()))
dp = [[0] * (x + 1) for _ in range(n + 2)]  # dp[abiertos][diferencia]
dp[0][0] = 1
for i in range(n):
    d = t[i] - t[i - 1] if i > 0 else 0
    sig = [[0] * (x + 1) for _ in range(n + 2)]
    for k in range(i + 1):
        for s in range(x - k * d + 1):
            f = dp[k][s]
            if f == 0:
                continue
            suma = s + k * d
            sig[k][suma] = (sig[k][suma] + f * (k + 1)) % MOD       # solo, o a uno que ya está abierto
            sig[k + 1][suma] = (sig[k + 1][suma] + f) % MOD         # abre uno
            if k > 0:
                sig[k - 1][suma] = (sig[k - 1][suma] + f * k) % MOD     # cierra uno
    dp = sig
print(sum(dp[0]) % MOD)
