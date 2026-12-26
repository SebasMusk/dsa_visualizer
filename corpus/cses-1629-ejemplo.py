"""---
titulo: Cuántas películas enteras
problema: https://cses.fi/problemset/task/1629
original: Movie Festival
tema: voraces
nivel: 1
autor: ejemplo
vistas:
  pelis: intervalos  # 2d crece intervalos ordena parejas tuple_list
entrada: |
  7
  3 5
  4 9
  5 8
  1 4
  8 10
  6 7
  9 12
salida: |
  3
---"""
# De las que se pueden ver, la que antes acaba: es la que más sitio deja a las demás.
n = int(input())
pelis = []
for _ in range(n):
    inicio, fin = map(int, input().split())
    pelis.append((fin, inicio))
pelis.sort()                                # por hora de fin
libre = vistas = 0
for fin, inicio in pelis:
    if inicio >= libre:
        vistas += 1
        libre = fin
print(vistas)
