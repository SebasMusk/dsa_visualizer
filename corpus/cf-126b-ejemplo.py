"""---
titulo: Lo que está al principio, en medio y al final
problema: https://codeforces.com/problemset/problem/126/B
original: Password
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  pi: lista  # 1d list
entrada: |
  abaxabayaba
salida: |
  aba
---"""
# La función prefijo dice, para cada sitio, el comienzo más largo que acaba ahí. El del último es el mejor
# candidato: vale si en algún sitio de antes se llega a tanto, y si no, el siguiente que también es
# principio y final.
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
k = pi[-1]
if k > 0 and k > max(pi[:-1]):              # ningún sitio de en medio llega a tanto
    k = pi[k - 1]
print(s[:k] if k > 0 else "Just a legend")
