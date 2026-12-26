"""---
titulo: Las dos funciones de una cadena: Z y π
problema: https://cses.fi/problemset/task/2107
original: String Functions
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  z: lista  # 1d cuenta list
  p: lista  # 1d list
entrada: |
  aabaaab
salida: |
  0 1 0 2 3 1 0
  0 1 0 1 2 2 3
---"""
# z[i] es cuánto se parece al principio lo que empieza en i. p[i], cuánto de lo que acaba en i es también
# un principio. Las dos salen de una pasada, aprovechando lo que ya se sabe de las anteriores.
s = input()
n = len(s)
z, p = [0] * n, [0] * n
l = r = 0
for i in range(1, n):
    if i < r:
        z[i] = min(r - i, z[i - l])
    while i + z[i] < n and s[z[i]] == s[i + z[i]]:
        z[i] += 1
    if i + z[i] > r:
        l, r = i, i + z[i]
for i in range(1, n):
    k = p[i - 1]
    while k > 0 and s[i] != s[k]:
        k = p[k - 1]
    if s[i] == s[k]:
        k += 1
    p[i] = k
print(*z)
print(*p)
