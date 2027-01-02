"""---
titulo: Tramos que suman tanto como miden
problema: https://codeforces.com/problemset/problem/1398/C
original: Good Subarrays
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  cifras: texto  # str texto
  veces: mapa  # map mapa
entrada: |
  2
  6
  120201
  5
  10111
salida: |
  11
  7
---"""
# Si a cada cifra se le resta 1, esos tramos pasan a sumar 0: empiezan y acaban con la misma suma acumulada.
# Basta con contar cuántas veces ha salido ya cada suma.
for _ in range(int(input())):
    n = int(input())
    cifras = input()
    veces = {0: 1}
    acumulada = tramos = 0
    for c in cifras:
        acumulada += int(c) - 1
        tramos += veces.get(acumulada, 0)
        veces[acumulada] = veces.get(acumulada, 0) + 1
    print(tramos)
