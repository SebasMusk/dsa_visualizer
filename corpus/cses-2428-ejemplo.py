"""---
titulo: Trozos con como mucho k valores distintos
problema: https://cses.fi/problemset/task/2428
original: Distinct Values Subarrays II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  dentro: mapa  # map mapa
entrada: |
  7 2
  1 2 1 3 3 1 2
salida: |
  17
---"""
# Al alargar el trozo por la derecha puede sobrar algún valor: se acorta por la izquierda hasta que vuelva
# a haber k. Todos los que empiezan entre i y j, acabando en j, valen.
n, k = map(int, input().split())
a = list(map(int, input().split()))
dentro = {}                                 # cuántos hay de cada uno en el trozo
total = i = 0
for j in range(n):
    dentro[a[j]] = dentro.get(a[j], 0) + 1
    while len(dentro) > k:
        dentro[a[i]] -= 1
        if dentro[a[i]] == 0:
            del dentro[a[i]]
        i += 1
    total += j - i + 1
print(total)
