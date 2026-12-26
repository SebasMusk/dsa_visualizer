"""---
titulo: Repartir manzanas en dos montones
problema: https://cses.fi/problemset/task/1623
original: Apple Division
tema: completa
nivel: 1
autor: ejemplo
vistas:
  p: lista  # 1d fija list
  sumas: lista  # 1d list
entrada: |
  4
  3 2 7 5
salida: |
  1
---"""
# Con 20 manzanas hay un millón de repartos: se hacen todos. Cada manzana dobla la lista de lo que puede pesar el primer montón: los repartos de antes sin ella, y los mismos con ella.
n = int(input())
p = list(map(int, input().split()))
sumas = [0]
for x in p:
    sumas += [s + x for s in sumas]
total = sum(p)
mejor = total
for uno in sumas:
    mejor = min(mejor, abs(total - 2 * uno))
print(mejor)
