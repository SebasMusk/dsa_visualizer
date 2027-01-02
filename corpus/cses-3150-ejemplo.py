"""---
titulo: Cuántos distintos hay, sumando todos los tramos
problema: https://cses.fi/problemset/task/3150
original: Distinct Values Sum
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  ultimo: mapa  # map mapa
entrada: |
  6
  4 2 4 4 7 2
salida: |
  41
---"""
# Cada número se cuenta en los tramos en los que es el primero de su valor: empiezan después de la vez anterior que salió, y acaban en él o más allá.
n = int(input())
x = list(map(int, input().split()))
ultimo = {}
total = 0
for i in range(n):
    empiezan = i - ultimo.get(x[i], -1)
    acaban = n - i
    total += empiezan * acaban
    ultimo[x[i]] = i
print(total)
