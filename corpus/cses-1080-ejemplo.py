"""---
titulo: De cuántas maneras se borra todo, de dos en dos
problema: https://cses.fi/problemset/task/1080
original: Empty String
tema: dp
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  c: rejilla  # 2d_desigual dos_indices list no_nodos
  dp: rejilla  # 2d cuenta dos_indices list seguidos
entrada: |
  abbaaa
salida: |
  5
---"""
# dp[l][r]: maneras de borrar ese trozo. La primera letra se va con alguna igual, la de m: antes hay que
# borrar lo de en medio, y lo de detrás va aparte. Las dos partes se pueden mezclar en cualquier orden: un
# número combinatorio.
MOD = 10**9 + 7
s = input()
n = len(s)
c = [[1] * (i + 1) for i in range(n + 1)]
for i in range(2, n + 1):
    for j in range(1, i):
        c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD
dp = [[0] * (n + 1) for _ in range(n + 2)]
for i in range(n + 1):                      # dp[l][r]: de l a r - 1. Vacío, una manera: no hacer nada
    dp[i][i] = 1
for largo in range(2, n + 1, 2):
    for l in range(n - largo + 1):
        r = l + largo
        for m in range(l + 1, r, 2):
            if s[l] == s[m]:
                juntas = dp[l + 1][m] * dp[m + 1][r]
                dp[l][r] += juntas * c[largo // 2][(m - l + 1) // 2]
        dp[l][r] %= MOD
print(dp[0][n])
