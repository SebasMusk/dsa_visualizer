"""---
titulo: Muchos viajes sin repetir ningún puente
problema: https://cses.fi/problemset/task/1711
original: Distinct Routes
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list no_nodos recorre_fila vecinos
  aristas: lista  # 2d crece cuenta de_un_grafo dos_indices list parejas
  visto: lista  # 1d list no_enteros
  camino: lista  # 1d crece list
entrada: |
  6 7
  1 2
  1 3
  2 6
  3 4
  3 5
  4 6
  5 6
salida: |
  2
  3
  1 2 6
  4
  1 3 4 6
---"""
# Cada arista se usa una vez: cuántos caminos caben a la vez es un flujo con capacidad 1. Después se sigue
# el flujo desde el 1, gastando cada arista por la que pasa, y van saliendo los caminos.
import sys

sys.setrecursionlimit(10000)


def empuja(u):
    if u == n:
        return True
    visto[u] = True
    for i in ady[u]:
        v, queda = aristas[i]
        if queda and not visto[v] and empuja(v):
            aristas[i][1] -= 1
            aristas[i ^ 1][1] += 1
            return True
    return False


n, m = map(int, input().split())
aristas = []                                # [a dónde va, cuántas veces queda]
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(len(aristas))
    aristas.append([b, 1])
    ady[b].append(len(aristas))
    aristas.append([a, 0])
caminos = 0
visto = [False] * (n + 1)
while empuja(1):
    caminos += 1
    visto = [False] * (n + 1)
print(caminos)
for _ in range(caminos):
    camino = [1]
    while camino[-1] != n:
        for i in ady[camino[-1]]:
            if i % 2 == 0 and aristas[i][1] == 0:           # por aquí pasa flujo, y aún no se ha contado
                aristas[i][1] = 1
                camino.append(aristas[i][0])
                break
    print(len(camino))
    print(*camino)
