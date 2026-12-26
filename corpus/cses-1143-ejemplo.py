"""---
titulo: El primer hotel donde caben
problema: https://cses.fi/problemset/task/1143
original: Hotel Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # 1d hijos1 list
entrada: |
  8 5
  3 2 4 1 5 5 2 6
  4 4 7 1 1
salida: |
  3 5 0 1 1
---"""
# Árbol de máximos: se baja a la izquierda siempre que ahí haya algún hotel con sitio.
n, m = map(int, input().split())
hojas = 1
while hojas < n:
    hojas *= 2
t = [0] * (2 * hojas)
for i, x in enumerate(map(int, input().split())):
    t[hojas + i] = x
for v in range(hojas - 1, 0, -1):
    t[v] = max(t[2 * v], t[2 * v + 1])
for grupo in map(int, input().split()):
    if t[1] < grupo:
        print(0, end=" ")
        continue
    v = 1
    while v < hojas:
        v = 2 * v if t[2 * v] >= grupo else 2 * v + 1
    print(v - hojas + 1, end=" ")
    t[v] -= grupo
    v //= 2
    while v >= 1:
        t[v] = max(t[2 * v], t[2 * v + 1])
        v //= 2
print()
