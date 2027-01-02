"""---
titulo: La envolvente convexa
problema: https://cses.fi/problemset/task/2195
original: Convex Hull
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  p: puntos  # 2d geometria parejas tuple_list
  casco: puntos  # 2d crece geometria mengua parejas tuple_list
  vertices: puntos  # 2d fija geometria parejas tuple_list
entrada: |
  8
  2 1
  2 5
  3 3
  4 3
  4 4
  6 3
  7 6
  8 1
salida: |
  4
  2 1
  2 5
  7 6
  8 1
---"""
# Con los puntos ordenados, se tiende la goma por abajo y luego por arriba: el último sobra mientras
# obligue a girar a la derecha.
def cruz(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


n = int(input())
p = sorted(tuple(map(int, input().split())) for _ in range(n))
casco = []
for vuelta in range(2):
    base = len(casco)
    for q in p:
        while len(casco) >= base + 2 and cruz(casco[-2], casco[-1], q) < 0:
            casco.pop()
        casco.append(q)
    casco.pop()                             # el último es el primero de la otra mitad
    p.reverse()
vertices = sorted(set(casco))               # con todos en línea saldrían repetidos
print(len(vertices))
for x, y in vertices:
    print(x, y)
