"""---
titulo: Los vuelos justos para cumplir todas las peticiones
problema: https://cses.fi/problemset/task/1699
original: Flight Route Requests
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
  llegan: lista  # 1d cuenta list
  q: cola  # 1d crece deque mengua
  puesta: lista  # 1d list no_enteros
  vuelta: lista  # 1d list no_enteros
entrada: |
  6 5
  1 2
  2 3
  3 1
  4 5
  4 6
salida: |
  5
---"""
# Las ciudades que aparecen juntas en alguna petición forman grupos. En un grupo de k, si las peticiones
# no dan vueltas basta ponerlas en fila: k - 1 vuelos. Si dan alguna vuelta, en círculo: k.
from collections import deque


def raiz(u):
    while padre[u] != u:
        padre[u] = padre[padre[u]]
        u = padre[u]
    return u


n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
padre = list(range(n + 1))
llegan = [0] * (n + 1)
for _ in range(m):
    a, b = map(int, input().split())
    if a == b:
        continue
    ady[a].append(b)
    llegan[b] += 1
    padre[raiz(a)] = raiz(b)
q = deque(u for u in range(1, n + 1) if llegan[u] == 0)
puesta = [False] * (n + 1)
while q:                                    # en orden, mientras se pueda; las que se quedan sin poner están en una vuelta
    u = q.popleft()
    puesta[u] = True
    for v in ady[u]:
        llegan[v] -= 1
        if llegan[v] == 0:
            q.append(v)
vuelta = [False] * (n + 1)
for u in range(1, n + 1):
    if not puesta[u]:
        vuelta[raiz(u)] = True
vuelos = n
for u in range(1, n + 1):
    if raiz(u) == u and not vuelta[u]:
        vuelos -= 1
print(vuelos)
