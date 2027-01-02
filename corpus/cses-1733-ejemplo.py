"""---
titulo: Periodos de una cadena
problema: https://cses.fi/problemset/task/1733
original: Finding Periods
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  z: lista  # 1d cuenta list
entrada: |
  abcabca
salida: |
  3 6 7
---"""
# Con la función Z: p es un periodo si lo que hay desde p coincide con el principio hasta el final.
s = input()
n = len(s)
z = [0] * n
l = r = 0
for i in range(1, n):
    if i < r:
        z[i] = min(r - i, z[i - l])
    while i + z[i] < n and s[z[i]] == s[i + z[i]]:
        z[i] += 1
    if i + z[i] > r:
        l, r = i, i + z[i]
print(*[p for p in range(1, n + 1) if p == n or p + z[p] == n])
