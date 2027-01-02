"""---
titulo: El tramo con la media más alta que acaba en cada sitio
problema: https://cses.fi/problemset/task/3301
original: Maximum Average Subarrays
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  pila: pila  # 2d crece dos_indices mengua parejas solo_el_final tuple_list
  res: lista  # 1d crece list
entrada: |
  7
  2 5 3 6 1 4 8
salida: |
  1 1 2 1 4 1 1
---"""
# Con las sumas acumuladas, la media de un tramo es la pendiente entre dos puntos (posición, suma). El mejor sitio para empezar es el de la tangente a la envolvente de abajo: la pila de
# siempre, que quita los puntos que quedan por encima.
n = int(input())
x = list(map(int, input().split()))
pila = [(0, 0)]
suma = 0
res = []
for i in range(1, n + 1):
    suma += x[i - 1]
    while len(pila) > 1:
        (x1, y1), (x2, y2) = pila[-2], pila[-1]
        if (y2 - y1) * (i - x2) < (suma - y2) * (x2 - x1):
            break
        pila.pop()
    res.append(i - pila[-1][0])
    pila.append((i, suma))
print(*res)
