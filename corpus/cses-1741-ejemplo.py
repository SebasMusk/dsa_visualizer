"""---
titulo: Lo que tapan varios rectángulos
problema: https://cses.fi/problemset/task/1741
original: Area of Rectangles
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  bordes: aristas  # 2d aristas crece dos_indices ordena tuple_list
  ys: lista  # 1d fija list
  sitio: mapa  # fija map mapa
  veces: segmentos  # 1d cuenta hijos1 list
  cubre: segmentos  # 1d hijos1 list
entrada: |
  3
  1 1 4 4
  3 2 7 5
  5 0 6 3
salida: |
  21
---"""
# Una línea vertical barre el plano, y en cada momento hace falta cuánto mide lo que cubren los
# rectángulos abiertos. Lo lleva un árbol de segmentos sobre las alturas: en cada tramo, cuántos lo cubren
# entero y cuánto hay cubierto.
def suma(p, l, r, a, b, x):                 # el nodo p va de ys[l] a ys[r]
    if b <= l or r <= a:
        return
    if a <= l and r <= b:
        veces[p] += x
    else:
        m = (l + r) // 2
        suma(2 * p, l, m, a, b, x)
        suma(2 * p + 1, m, r, a, b, x)
    if veces[p] > 0:
        cubre[p] = ys[r] - ys[l]
    elif r - l > 1:
        cubre[p] = cubre[2 * p] + cubre[2 * p + 1]
    else:
        cubre[p] = 0


bordes = []                                 # x, +1 si abre o -1 si cierra, y de abajo, y de arriba
for _ in range(int(input())):
    x1, y1, x2, y2 = map(int, input().split())
    bordes.append((x1, 1, y1, y2))
    bordes.append((x2, -1, y1, y2))
bordes.sort()
ys = sorted({y for x, que, abajo, arriba in bordes for y in (abajo, arriba)})
sitio = {y: i for i, y in enumerate(ys)}
k = len(ys) - 1
veces, cubre = [0] * (4 * k), [0] * (4 * k)
area = 0
antes = bordes[0][0]
for x, que, abajo, arriba in bordes:
    area += (x - antes) * cubre[1]
    antes = x
    suma(1, 0, k, sitio[abajo], sitio[arriba], que)
print(area)
