"""---
titulo: El palíndromo más largo que acaba en cada letra
problema: https://cses.fi/problemset/task/3138
original: All Palindromes
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  t: texto  # fija str texto
  r: lista  # 1d cuenta list
  res: lista  # 1d crece list
entrada: |
  abbabaa
salida: |
  1 1 2 4 3 3 2
---"""
# Manacher dice hasta dónde llega el palíndromo de cada centro. El más largo que acaba en j es el del
# primer centro que llega hasta j, y al pasar a la letra siguiente ese centro solo puede ir hacia delante.
s = input()
t = "|" + "|".join(s) + "|"                 # así los de largo par también tienen un centro
n = len(t)
r = [0] * n
centro = 0
for i in range(n):
    fin = centro + r[centro]
    if i < fin:
        r[i] = min(fin - i, r[2 * centro - i])
    while i - r[i] > 0 and i + r[i] + 1 < n and t[i - r[i] - 1] == t[i + r[i] + 1]:
        r[i] += 1
    if i + r[i] > fin:
        centro = i
res = []
c = 0
for j in range(1, n, 2):
    while c + r[c] < j:
        c += 1
    res.append(j + 1 - c)
print(*res)
