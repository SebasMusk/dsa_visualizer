"""---
titulo: KMP
problema: https://cses.fi/problemset/task/1753
original: String Matching
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  pi: lista  # 1d list
entrada: |
  abacabadabacaba
  aba
salida: |
  4
---"""
# pi[i]: cuántas letras del principio coinciden con las que acaban en i. Al fallar una no se empieza de
# cero: se prueba con el siguiente trozo más corto que también es principio. Pegando patrón, # y texto, el
# patrón está donde pi vale su largo.
t, p = input(), input()
s = p + "#" + t
pi = [0] * len(s)
veces = 0
for i in range(1, len(s)):
    j = pi[i - 1]
    while j > 0 and s[i] != s[j]:
        j = pi[j - 1]
    if s[i] == s[j]:
        j += 1
    pi[i] = j
    if j == len(p):
        veces += 1
print(veces)
