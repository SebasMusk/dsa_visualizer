"""---
titulo: Subsecuencias sin nada repetido
problema: https://cses.fi/problemset/task/3421
original: Distinct Values Subsequences
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  veces: mapa  # map mapa
entrada: |
  5
  1 2 1 3 1
salida: |
  15
---"""
# De cada valor se puede coger una de sus apariciones, o ninguna: se multiplican las opciones. Y se quita la vacía.
MOD = 10**9 + 7
n = int(input())
veces = {}
for x in map(int, input().split()):
    veces[x] = veces.get(x, 0) + 1
total = 1
for x in veces:
    total = total * (veces[x] + 1) % MOD
print(total - 1)
