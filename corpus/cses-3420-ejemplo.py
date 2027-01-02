"""---
titulo: Trozos sin nada repetido
problema: https://cses.fi/problemset/task/3420
original: Distinct Values Subarrays
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  ultima: mapa  # map mapa
entrada: |
  6
  1 2 1 3 2 2
salida: |
  12
---"""
# Para cada final, el trozo válido más largo empieza justo detrás de la última vez que salió algo de lo que hay dentro.
# Todos los que acaban ahí y empiezan más tarde también valen: se suman de golpe.
n = int(input())
a = list(map(int, input().split()))
ultima = {}
empieza = total = 0
for i, x in enumerate(a):
    if x in ultima:
        empieza = max(empieza, ultima[x] + 1)
    ultima[x] = i
    total += i - empieza + 1
print(total)
