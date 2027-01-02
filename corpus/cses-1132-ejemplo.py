"""---
titulo: Lo más lejos que se llega desde cada nodo
problema: https://cses.fi/problemset/task/1132
original: Tree Distances I
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  uno: lista  # 1d list
  dos: lista  # 1d list
  sube: lista  # 1d list
entrada: |
  6
  1 2
  1 3
  3 4
  3 5
  5 6
salida: |
  3 4 2 3 3 4
---"""
# Dos recorridos: hacia arriba, lo más hondo que baja cada nodo por sus hijos (y lo segundo, por otro
# hijo); hacia abajo, lo que puede subir por su padre. Es la técnica de cambiar de raíz.
import sys

sys.setrecursionlimit(300000)


def abajo(u, p):
    for v in adj[u]:
        if v == p:
            continue
        abajo(v, u)
        d = uno[v] + 1
        if d > uno[u]:
            dos[u] = uno[u]
            uno[u] = d
        else:
            dos[u] = max(dos[u], d)


def arriba(u, p):
    for v in adj[u]:
        if v == p:
            continue
        otro = dos[u] if uno[v] + 1 == uno[u] else uno[u]  # lo mejor de u sin pasar por v
        sube[v] = 1 + max(sube[u], otro)
        arriba(v, u)


n = int(input())
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
uno, dos, sube = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
abajo(1, 0)
arriba(1, 0)
for u in range(1, n + 1):
    print(max(uno[u], sube[u]), end=" ")
print()
