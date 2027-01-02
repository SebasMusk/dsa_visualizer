"""---
titulo: Encontrarse a mitad de camino
problema: https://cses.fi/problemset/task/1628
original: Meet in the Middle
tema: completa
nivel: 3
autor: ejemplo
vistas:
  t[]: lista  # 1d fija list
  a: lista  # 1d list
  s: lista  # 1d list
  b: lista  # 1d fija list
  veces: mapa  # map mapa
entrada: |
  6 8
  1 2 3 2 5 4
salida: |
  6
---"""
# 2^40 subconjuntos son demasiados, pero 2^20 de cada mitad no: para cada suma s de una, se cuentan las x - s de la otra.
def sumas(a):
    s = [0]
    for v in a:
        s += [t + v for t in s]
    return s


n, x = map(int, input().split())
t = list(map(int, input().split()))
a, b = sumas(t[:n // 2]), sumas(t[n // 2:])
veces = {}
for s in b:
    veces[s] = veces.get(s, 0) + 1
total = 0
for s in a:
    total += veces.get(x - s, 0)
print(total)
