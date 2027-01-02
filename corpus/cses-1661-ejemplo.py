"""---
titulo: Tramos que suman x
problema: https://cses.fi/problemset/task/1661
original: Subarray Sums II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  veces: mapa  # map mapa
entrada: |
  6 7
  2 -1 3 5 -2 4
salida: |
  3
---"""
# El tramo (i, j] suma x si pre[j] - x == pre[i]: se cuentan las sumas ya vistas en un diccionario.
n, x = map(int, input().split())
a = list(map(int, input().split()))
veces = {0: 1}                              # el tramo que empieza en el primero
suma = total = 0
for v in a:
    suma += v
    total += veces.get(suma - x, 0)
    veces[suma] = veces.get(suma, 0) + 1
print(total)
