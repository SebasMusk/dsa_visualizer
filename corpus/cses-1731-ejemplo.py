"""---
titulo: Trie en una matriz
problema: https://cses.fi/problemset/task/1731
original: Word Combinations
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  sig: trie  # 2d crea_nodo crece dos_indices list salta2
  fin: lista  # 1d crece list no_enteros
  dp: lista  # 1d list
entrada: |
  ababc
  4
  ab
  abab
  c
  cb
salida: |
  2
---"""
# dp[i]: de cuántas maneras se forma lo que va de i al final. Desde cada i se baja por el trie leyendo el
# texto: cada vez que ahí acaba una palabra, se suma lo que se puede hacer con lo que queda. sig[u][c] es
# a qué nodo se va desde u con la letra c.
MOD = 10**9 + 7
s = input()
sig, fin = [[0] * 26], [False]
for _ in range(int(input())):
    u = 0
    for letra in input():
        c = ord(letra) - ord("a")
        if sig[u][c] == 0:
            sig[u][c] = len(sig)
            sig.append([0] * 26)
            fin.append(False)
        u = sig[u][c]
    fin[u] = True
n = len(s)
dp = [0] * n + [1]
for i in range(n - 1, -1, -1):
    u = 0
    for j in range(i, n):
        u = sig[u][ord(s[j]) - ord("a")]
        if u == 0:
            break
        if fin[u]:
            dp[i] = (dp[i] + dp[j + 1]) % MOD
print(dp[0])
