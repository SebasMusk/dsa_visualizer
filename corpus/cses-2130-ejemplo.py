"""---
titulo: k rutas sin repetir portal, y lo más cortas posible
problema: https://cses.fi/problemset/task/2130
original: Distinct Routes II
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list no_nodos recorre_fila vecinos
  aristas: lista  # 2d crece cuenta de_un_grafo dos_indices list
  dist: lista  # 1d list
  por: lista  # 1d list
  dentro: lista  # 1d list no_enteros
  q: cola  # 1d crece deque mengua
  camino: lista  # 1d crece list
entrada: |
  5 7 2
  1 2
  2 5
  1 3
  3 2
  3 4
  4 5
  2 4
salida: |
  5
  3
  1 2 5
  4
  1 3 4 5
---"""
# Flujo de coste mínimo. Cada arista deja pasar uno y cuesta 1, y su inversa deshace lo hecho y lo
# devuelve. Se buscan k caminos, cada vez el más barato con lo que queda; como hay costes negativos, con
# Bellman-Ford. Al final, las aristas usadas forman las rutas.
from collections import deque


def barato():                               # a qué distancia queda cada uno, y por qué arista se llega
    dist, por = [INF] * (n + 1), [-1] * (n + 1)
    dentro = [False] * (n + 1)
    dist[1] = 0
    q = deque([1])
    while q:
        u = q.popleft()
        dentro[u] = False
        for i in ady[u]:
            v, cabe, coste = aristas[i]
            if cabe == 0 or dist[u] + coste >= dist[v]:
                continue
            dist[v] = dist[u] + coste
            por[v] = i
            if not dentro[v]:
                q.append(v)
                dentro[v] = True
    return dist[n], por


def empuja():                               # k rutas a la vez; lo que miden entre todas, o None si no caben
    total = 0
    for _ in range(k):
        largo, por = barato()
        if largo == INF:
            return None
        total += largo
        v = n
        while v != 1:
            aristas[por[v]][1] -= 1
            aristas[por[v] ^ 1][1] += 1
            v = aristas[por[v] ^ 1][0]
    return total


INF = 10**9
n, m, k = map(int, input().split())
aristas = []                                # [a dónde va, cuántos caben, coste]
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(len(aristas))
    aristas.append([b, 1, 1])
    ady[b].append(len(aristas))
    aristas.append([a, 0, -1])
total = empuja()
if total is None:
    print(-1)
else:
    print(total)
    for _ in range(k):
        camino = [1]
        while camino[-1] != n:
            for i in ady[camino[-1]]:
                if i % 2 == 0 and aristas[i][1] == 0:       # una de las usadas: se gasta
                    aristas[i][1] = 1
                    camino.append(aristas[i][0])
                    break
        print(len(camino))
        print(*camino)
