"""---
titulo: La función Z
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  z: lista  # 1d cuenta list
entrada: |
  aabxaabaab
salida: |
  0 1 0 0 3 1 0 3 1 0
---"""
# z[i]: cuántas letras seguidas desde i coinciden con el principio. [l, r) es el trozo ya comparado que
# llega más lejos: lo que cae dentro se copia de su espejo en el principio.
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
print(*z)
