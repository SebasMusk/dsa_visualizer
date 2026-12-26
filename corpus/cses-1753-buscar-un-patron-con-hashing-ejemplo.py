"""---
titulo: Buscar un patrón con hashing
problema: https://cses.fi/problemset/task/1753
original: String Matching
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # fija str texto
  patron: texto  # fija str texto
  h: lista  # 1d crece list
  pot: lista  # 1d crece list
entrada: |
  saippuakauppias
  pp
salida: |
  2
---"""
# Un hash polinómico: h[i] resume las i primeras letras. El de cualquier trozo sale con una resta, así que
# comparar dos trozos cuesta lo mismo que comparar dos números.
MOD, B = 10**9 + 7, 131                     # en un concurso, una base al azar
s, patron = input(), input()
n, m = len(s), len(patron)
h, pot = [0], [1]
for c in s:
    h.append((h[-1] * B + ord(c)) % MOD)
    pot.append(pot[-1] * B % MOD)
busco = 0
for c in patron:
    busco = (busco * B + ord(c)) % MOD
veces = 0
for i in range(n - m + 1):
    trozo = (h[i + m] - h[i] * pot[m]) % MOD
    if trozo == busco:
        veces += 1
print(veces)
