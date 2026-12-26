"""---
titulo: Caminos en un tablero enorme con pocas trampas
problema: https://cses.fi/problemset/task/1078
original: Grid Paths II
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  fact: lista  # 1d list
  inv: lista  # 1d list
  trampas: lista  # 2d crece parejas tuple_list
  libres: lista  # 1d crece list
entrada: |
  4 2
  2 3
  3 2
salida: |
  2
---"""
# Sin trampas, los caminos son un número combinatorio. libres[i]: los que llegan a la trampa i sin pisar
# otra. Son todos los que llegan, menos los que pisan antes alguna: se reparten según cuál es la primera.
# La meta es una trampa más.
MOD = 10**9 + 7


def caminos(a, b):
    baja, der = b[0] - a[0], b[1] - a[1]
    if baja < 0 or der < 0:
        return 0
    return fact[baja + der] * inv[baja] % MOD * inv[der] % MOD


n, m = map(int, input().split())
fact, inv = [1] * (2 * n), [1] * (2 * n)        # los factoriales y sus inversos
for i in range(1, 2 * n):
    fact[i] = fact[i - 1] * i % MOD
inv[-1] = pow(fact[-1], MOD - 2, MOD)
for i in range(2 * n - 1, 0, -1):
    inv[i - 1] = inv[i] * i % MOD
trampas = sorted(tuple(map(int, input().split())) for _ in range(m))
trampas.append((n, n))
libres = []
for i in range(m + 1):
    llegan = caminos((1, 1), trampas[i])
    for j in range(i):
        llegan -= libres[j] * caminos(trampas[j], trampas[i])
    libres.append(llegan % MOD)
print(libres[m])
