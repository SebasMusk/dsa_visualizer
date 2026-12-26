"""---
titulo: Cuántos distintos
problema: https://cses.fi/problemset/task/1621
original: Distinct Numbers
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  vistos: lista  # 1d crece set
entrada: |
  8
  3 1 4 1 5 9 3 1
salida: |
  5
---"""
# Un set no guarda repetidos: basta con meterlos todos y ver cuántos hay.
n = int(input())
vistos = set()
for x in map(int, input().split()):
    vistos.add(x)
print(len(vistos))
