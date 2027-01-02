"""---
titulo: Ventana que se desliza: cuántos distintos
problema: https://cses.fi/problemset/task/3222
original: Sliding Window Distinct Values
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  v: lista  # 1d fija list
  veces: mapa  # map mapa
  res: lista  # 1d crece list
entrada: |
  8 3
  1 2 3 2 5 2 4 4
salida: |
  3 2 3 2 3 2
---"""
# Se apunta cuántas veces está cada número en la ventana. Solo cambia la cuenta cuando uno llega a 1 o vuelve a 0.
n, k = map(int, input().split())
v = list(map(int, input().split()))
veces = {}
distintos = 0
res = []
for i in range(n):
    veces[v[i]] = veces.get(v[i], 0) + 1
    if veces[v[i]] == 1:
        distintos += 1
    if i >= k:
        sale = v[i - k]
        veces[sale] -= 1
        if veces[sale] == 0:
            distintos -= 1
    if i >= k - 1:
        res.append(distintos)
print(*res)
