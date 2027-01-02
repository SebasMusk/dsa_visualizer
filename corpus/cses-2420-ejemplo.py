"""---
titulo: ¿Sigue siendo un palíndromo?
problema: https://cses.fi/problemset/task/2420
original: Palindrome Queries
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s[]: lista  # 1d list no_enteros
  pot: lista  # 1d list
  ida: fenwick  # 1d list lowbit1
  vuelta: fenwick  # 1d list lowbit1
entrada: |
  7 5
  abcbaca
  2 1 5
  1 7 b
  2 5 7
  2 3 7
  2 6 6
salida: |
  YES
  NO
  NO
  YES
---"""
# Un trozo es palíndromo si su hash leído hacia delante y hacia atrás es el mismo. Al cambiar una letra
# solo cambia un sumando de cada hash, así que se guardan en dos Fenwick.
MOD, BASE = 10**9 + 7, 911


def suma(t, i, x):
    i += 1
    while i < len(t):
        t[i] = (t[i] + x) % MOD
        i += i & -i


def hasta(t, i):
    s = 0
    while i > 0:
        s += t[i]
        i -= i & -i
    return s


def pon(i, cuanto):
    suma(ida, i, cuanto * pot[i])
    suma(vuelta, i, cuanto * pot[n - 1 - i])


n, m = map(int, input().split())
s = list(input())
pot = [1] * (n + 1)
for i in range(1, n + 1):
    pot[i] = pot[i - 1] * BASE % MOD
ida, vuelta = [0] * (n + 1), [0] * (n + 1)
for i in range(n):
    pon(i, ord(s[i]))
for _ in range(m):
    que, a, b = input().split()
    a = int(a) - 1
    if que == "1":
        pon(a, ord(b) - ord(s[a]))
        s[a] = b
    else:
        b = int(b)
        x = (hasta(ida, b) - hasta(ida, a)) * pot[n - b] % MOD
        y = (hasta(vuelta, b) - hasta(vuelta, a)) * pot[a] % MOD
        print("YES" if x == y else "NO")
