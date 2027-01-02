"""---
titulo: Repartir tareas con el menor coste: el algoritmo húngaro
problema: https://cses.fi/problemset/task/2129
original: Task Assignment
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices fija list
  fila: lista  # 1d cuenta list
  col: lista  # 1d list
  de: lista  # 1d list
  falta: lista  # 1d list no_enteros
  antes: lista  # 1d al_padre fija list salta
  hecha: lista  # 1d list no_enteros
entrada: |
  3
  4 2 8
  4 3 7
  3 1 6
salida: |
  12
  2 1
  1 2
  3 3
---"""
# Entran los empleados de uno en uno. Cada fila y cada columna tienen un precio, y solo se usan casillas
# que cuestan justo la suma de los dos. Si el nuevo no encuentra hueco, se busca como en Dijkstra a quién
# mover, cambiando los precios lo mínimo.
INF = float("inf")
n = int(input())
c = [[0] * (n + 1)] + [[0] + list(map(int, input().split())) for _ in range(n)]
fila, col = [0] * (n + 1), [0] * (n + 1)    # los precios
de = [0] * (n + 1)                          # de quién es la tarea j; la 0 es la del que acaba de llegar
for i in range(1, n + 1):
    falta, antes = [INF] * (n + 1), [0] * (n + 1)          # cuánto falta para poder usar j, y desde qué tarea se llega
    hecha = [False] * (n + 1)
    j = 0
    de[0] = i
    while de[j] != 0:                       # hasta dar con una tarea libre
        hecha[j] = True
        sig, menos = 0, INF
        for k in range(1, n + 1):
            if hecha[k]:
                continue
            x = c[de[j]][k] - fila[de[j]] - col[k]
            if x < falta[k]:
                falta[k] = x
                antes[k] = j
            if falta[k] < menos:
                menos = falta[k]
                sig = k
        for k in range(n + 1):
            if hecha[k]:
                fila[de[k]] += menos
                col[k] -= menos
            else:
                falta[k] -= menos
        j = sig
    while j != 0:                           # cada uno pasa a la tarea a la que se llegó desde la suya
        de[j] = de[antes[j]]
        j = antes[j]
print(sum(c[de[j]][j] for j in range(1, n + 1)))
for j in range(1, n + 1):
    print(de[j], j)
