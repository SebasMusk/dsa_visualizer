"""---
titulo: Dos equipos: colorear un grafo
problema: https://cses.fi/problemset/task/1668
original: Building Teams
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  color: lista  # 1d list
entrada: |
  6 6
  1 2
  1 3
  2 4
  3 4
  4 5
  5 6
salida: |
  1 2 2 1 2 1
---"""
# Al primero se le pone un equipo; a sus amigos, el otro; a los de estos, otra vez el primero… Si dos
# amigos acaban en el mismo equipo, no se puede. Y hay que empezar de nuevo en cada grupo suelto.
import sys

sys.setrecursionlimit(300000)


def dfs(u, c):                              # False si dos amigos acaban juntos
    color[u] = c
    for v in ady[u]:
        if color[v] == c:
            return False
        if color[v] == 0 and not dfs(v, 3 - c):
            return False
    return True


n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
color = [0] * (n + 1)
ok = True
for i in range(1, n + 1):
    if color[i] == 0 and not dfs(i, 1):
        ok = False
if ok:
    print(*color[1:])
else:
    print("IMPOSSIBLE")
