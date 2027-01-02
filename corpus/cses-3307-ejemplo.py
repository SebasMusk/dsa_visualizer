"""---
titulo: A cuánto queda la plaza ocupada más cercana
problema: https://cses.fi/problemset/task/3307
original: Nearest Campsites II
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  p: lista  # 2d crece ordena tuple_list
  res: lista  # 1d list no_enteros
  mayor: fenwick  # 1d list lowbit1 no_enteros
entrada: |
  3 3
  2 3
  5 4
  9 6
  7 2
  6 6
  1 1
salida: |
  4
  3
  3
---"""
# De las que quedan a la izquierda y por debajo, la más cercana es la que tiene mayor x + y: se recorren
# por x, y un Fenwick guarda ese máximo según la y. Para las otras tres esquinas se hace lo mismo con el
# plano dado la vuelta.
INF = float("inf")
n, m = map(int, input().split())
p = []                                      # x, y, y qué número tiene
for i in range(n + m):
    x, y = map(int, input().split())
    p.append((x, y, i))
lado = max(max(x, y) for x, y, i in p)
res = [INF] * (n + m)
for vuelta in range(4):
    mayor = [-INF] * (lado + 1)
    p.sort()
    for x, y, i in p:
        if i < n:
            j = y
            while j <= lado:
                mayor[j] = max(mayor[j], x + y)
                j += j & -j
        else:
            j = y
            while j > 0:
                res[i] = min(res[i], x + y - mayor[j])
                j -= j & -j
    p = [(y, lado + 1 - x, i) for x, y, i in p]         # un cuarto de vuelta
for i in range(n, n + m):
    print(res[i])
