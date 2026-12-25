"""---
titulo: El giro más pequeño de una cadena
problema: https://cses.fi/problemset/task/1110
original: Minimal Rotation
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
entrada: |
  acab
salida: |
  abac
---"""
# Dos candidatos, i y j, que se comparan letra a letra. El que pierde en la letra k salta k + 1:
# ninguno de los que deja atrás puede ganar.
s = input()
n = len(s)
i, j, k = 0, 1, 0
while i < n and j < n and k < n:
    a, b = s[(i + k) % n], s[(j + k) % n]
    if a == b:
        k += 1
        continue
    if a > b:
        i += k + 1
    else:
        j += k + 1
    if i == j:
        j += 1
    k = 0
ini = min(i, j)
print(s[ini:] + s[:ini])
