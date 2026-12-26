"""---
titulo: Por qué ciudades hay que pasar siempre
problema: https://cses.fi/problemset/task/1703
original: Critical Cities
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: lista  # 1d list salta
  q: cola  # 1d crece deque mengua
  camino: lista  # 1d crece list
  sitio: lista  # 1d list raiz_negativa
  visto: lista  # 1d list no_enteros
  res: lista  # 1d crece list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  6 7
  1 3
  3 2
  3 4
  2 5
  4 5
  5 6
  4 2
salida: |
  4
  1 3 5 6
---"""
# Se coge un camino cualquiera de 1 a n; las obligatorias están en él. Se avanza explorando los rodeos:
# hasta dónde del camino se puede llegar saltándose un trozo. Si al llegar a una ciudad nadie ha pasado de
# ella, es obligatoria.
from collections import deque


def rodea(u):                               # hasta dónde del camino se llega desde u sin pisarlo antes
    lejos = 0
    pila = [u]
    while pila:
        u = pila.pop()
        for v in ady[u]:
            if sitio[v] >= 0:
                lejos = max(lejos, sitio[v])
            elif not visto[v]:
                visto[v] = True
                pila.append(v)
    return lejos


n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
padre = [0] * (n + 1)
padre[1] = -1
q = deque([1])
while q:
    u = q.popleft()
    for v in ady[u]:
        if padre[v] == 0:
            padre[v] = u
            q.append(v)
camino = []
u = n
while u != -1:
    camino.append(u)
    u = padre[u]
camino.reverse()
sitio = [-1] * (n + 1)                      # en qué puesto del camino está cada una, o -1
for i, u in enumerate(camino):
    sitio[u] = i
visto = [False] * (n + 1)
lejos = 0
res = []
for i, u in enumerate(camino):
    if lejos <= i:
        res.append(u)
    lejos = max(lejos, rodea(u))
print(len(res))
print(*sorted(res))
