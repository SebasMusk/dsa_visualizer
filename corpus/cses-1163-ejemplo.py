"""---
titulo: Semáforos en una calle
problema: https://cses.fi/problemset/task/1163
original: Traffic Lights
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  p: lista  # 1d fija list
  orden: lista  # 1d fija list
  antes: mapa  # map mapa
  despues: mapa  # map mapa
  res: lista  # 1d crece list
entrada: |
  12 4
  5 9 2 7
salida: |
  7 5 4 3
---"""
# Al revés es más fácil: con todos los semáforos puestos, quitar uno junta los dos tramos que tiene a los lados, y el más largo solo puede crecer. Para saber quién tiene al lado
# cada uno, una lista doblemente enlazada.
x, n = map(int, input().split())
p = list(map(int, input().split()))
orden = [0, *sorted(p), x]
antes, despues = {}, {}
mayor = 0
for i in range(1, n + 2):
    a, b = orden[i - 1], orden[i]
    despues[a] = b
    antes[b] = a
    mayor = max(mayor, b - a)
res = []
for semaforo in reversed(p):
    res.append(mayor)
    a, b = antes[semaforo], despues[semaforo]
    despues[a] = b
    antes[b] = a
    mayor = max(mayor, b - a)
print(*reversed(res))
