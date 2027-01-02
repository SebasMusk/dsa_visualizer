"""---
titulo: Visitar todas las ciudades una vez
problema: https://cses.fi/problemset/task/1690
original: Hamiltonian Flights
tema: dp
nivel: 3
autor: ejemplo
vistas:
  entra: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dp: rejilla  # 2d cuenta dos_indices list
entrada: |
  4 6
  1 2
  1 3
  2 3
  3 2
  2 4
  3 4
salida: |
  2
---"""
# dp[mask][v]: caminos que pasan justo por las ciudades de mask y acaban en v. Se llega a v desde otra de
# mask.
MOD = 10**9 + 7
n, m = map(int, input().split())
entra = [[] for _ in range(n)]              # de dónde se llega a cada ciudad
for _ in range(m):
    a, b = map(int, input().split())
    entra[b - 1].append(a - 1)
dp = [[0] * n for _ in range(1 << n)]
dp[1][0] = 1
for mask in range(3, 1 << n, 2):            # siempre se sale de la primera
    for v in range(1, n):
        if not mask >> v & 1:
            continue
        for u in entra[v]:
            if mask >> u & 1:
                dp[mask][v] += dp[mask ^ 1 << v][u]
        dp[mask][v] %= MOD
print(dp[-1][n - 1])
