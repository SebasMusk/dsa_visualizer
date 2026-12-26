"""---
titulo: Repartir un grafo sin ciclos en dos caminos
problema: https://cses.fi/problemset/task/3358
original: Split into Two Paths
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  llegan: lista  # 1d cuenta list
  orden: lista  # 1d crece list
  puesto: lista  # 1d list
  q: cola  # 1d crece deque mengua
  desde: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  seguido: lista  # 1d identidad list
  dp: lista  # 1d list raiz_negativa
  camino: cubetas  # 2d_desigual fila_crece list no_nodos parejas
entrada: |
  5 5
  1 3
  3 4
  2 5
  1 4
  5 4
salida: |
  YES
  3 1 3 4
  2 2 5
---"""
# En orden topológico, los dos caminos avanzan. dp[v]: los de antes se pueden repartir de forma que un
# camino acabe en v y el otro en el justo anterior. Para llegar a v desde un u de más atrás, los de en
# medio tienen que ir todos seguidos por el otro.
from collections import deque

n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
llegan = [0] * (n + 1)
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    llegan[b] += 1
orden, puesto = [0], [0] * (n + 1)
q = deque(u for u in range(1, n + 1) if llegan[u] == 0)
while q:
    u = q.popleft()
    puesto[u] = len(orden)
    orden.append(u)
    for v in ady[u]:
        llegan[v] -= 1
        if llegan[v] == 0:
            q.append(v)
desde = [[0] for _ in range(n + 1)]         # desde[v]: los puestos con arista a v; el 0 (camino vacío) la tiene a todos
for u in range(1, n + 1):
    for v in ady[orden[u]]:
        desde[puesto[v]].append(u)
seguido = list(range(n + 1))                # desde dónde se puede ir a v sin saltarse ninguno
for v in range(2, n + 1):
    if v - 1 in desde[v]:
        seguido[v] = seguido[v - 1]
dp = [-1] * (n + 1)                         # de qué puesto venía el camino que acaba en v
dp[1] = 0
for v in range(2, n + 1):
    for u in desde[v]:
        if u < v - 1 and dp[u + 1] >= 0 and seguido[v - 1] <= u + 1:
            dp[v] = u
ultimo = 0
for v in range(1, n + 1):
    if dp[v] >= 0 and seguido[n] <= v:
        ultimo = v
if ultimo == 0:
    print("NO")
else:
    camino = [[], []]
    cual, hasta, v = 0, n, ultimo           # de atrás adelante: de `ultimo` a `hasta` van seguidos por uno
    while v > 0:
        for i in range(hasta, v - 1, -1):
            camino[cual].append(orden[i])
        hasta = v - 1
        v = 0 if v == 1 else dp[v] + 1
        cual = 1 - cual
    print("YES")
    for c in camino:
        print(len(c), *reversed(c))
