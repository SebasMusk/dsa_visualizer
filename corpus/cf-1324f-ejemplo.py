"""---
titulo: El mejor trozo de árbol para cada nodo
problema: https://codeforces.com/problemset/problem/1324/F
original: Maximum White Subtree
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  vale: lista  # 1d fija list
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  abajo: lista  # 1d cuenta list
  mejor: lista  # 1d list
entrada: |
  7
  0 1 1 0 0 1 1
  1 2
  1 3
  2 4
  2 5
  3 6
  3 7
salida: |
  3 3 3 2 2 3 3
---"""
# abajo[u]: lo mejor que se saca con u y lo que cuelga de él, cogiendo solo los hijos que suman. Al bajar
# a un hijo, lo que queda del padre sin contarlo a él también le puede sumar: con dos recorridos salen
# todos.
import sys

sys.setrecursionlimit(300000)


def baja(u, padre):
    abajo[u] = vale[u]
    for v in ady[u]:
        if v != padre:
            baja(v, u)
            abajo[u] += max(0, abajo[v])


def cambia(u, padre):
    for v in ady[u]:
        if v != padre:
            resto = mejor[u] - max(0, abajo[v])            # lo de u sin lo de v
            mejor[v] = abajo[v] + max(0, resto)
            cambia(v, u)


n = int(input())
vale = [0] + [1 if x == "1" else -1 for x in input().split()]      # 1 si es blanco, -1 si es negro
ady = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
abajo, mejor = [0] * (n + 1), [0] * (n + 1)
baja(1, 0)
mejor[1] = abajo[1]
cambia(1, 0)
print(*mejor[1:])
