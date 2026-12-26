"""---
titulo: Temperaturas que gustan a bastantes: diferencias
problema: https://codeforces.com/problemset/problem/816/B
original: Karen and Coffee
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  recetas: lista  # 2d fija parejas tuple_list
  preguntas: lista  # 2d fija parejas tuple_list
  admiten: lista  # 1d cuenta list
  buenas: lista  # 1d list
entrada: |
  3 2 3
  2 6
  4 9
  7 8
  1 5
  4 8
  9 10
salida: |
  2
  5
  0
---"""
# Cada receta suma 1 donde empieza su rango y resta 1 donde acaba. Al acumular sale cuántas admiten cada
# temperatura, y con otra suma acumulada, cuántas temperaturas buenas hay en cualquier tramo.
n, k, q = map(int, input().split())
recetas = [tuple(map(int, input().split())) for _ in range(n)]
preguntas = [tuple(map(int, input().split())) for _ in range(q)]
tope = max(b for a, b in recetas + preguntas)
admiten, buenas = [0] * (tope + 2), [0] * (tope + 1)
for a, b in recetas:
    admiten[a] += 1
    admiten[b + 1] -= 1
for t in range(1, tope + 1):
    admiten[t] += admiten[t - 1]
    buenas[t] = buenas[t - 1] + (admiten[t] >= k)
for a, b in preguntas:
    print(buenas[b] - buenas[a - 1])
