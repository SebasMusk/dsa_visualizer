"""---
titulo: Bordes de una cadena
problema: https://cses.fi/problemset/task/1732
original: Finding Borders
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  pi: lista  # 1d list
  bordes: lista  # 1d crece list
entrada: |
  abcababcab
salida: |
  2 5
---"""
# pi[i]: el borde más largo de s[0..i], o sea, el principio que también es final. Los demás bordes son bordes de ese.
s = input()
n = len(s)
pi = [0] * n
for i in range(1, n):
    k = pi[i - 1]
    while k > 0 and s[i] != s[k]:
        k = pi[k - 1]
    if s[i] == s[k]:
        k += 1
    pi[i] = k
bordes = []
k = pi[n - 1]
while k > 0:
    bordes.append(k)
    k = pi[k - 1]
print(*reversed(bordes))
