"""---
titulo: DFS en una matriz de adyacencia
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  g: matriz  # 2d dos_indices fija list matriz
  grupo: lista  # 1d list
entrada: |
  6
  0 1 0 0 0 1
  1 0 0 0 0 0
  0 0 0 1 1 0
  0 0 1 0 1 0
  0 0 1 1 0 0
  1 0 0 0 0 0
salida: |
  2
  1 1 2 2 2 1
---"""
# g[u][v] vale 1 si hay arista. Para ver los vecinos de u se recorre su fila entera.
def dfs(u, k):
    grupo[u] = k
    for v in range(n):
        if g[u][v] and not grupo[v]:
            dfs(v, k)


n = int(input())
g = [list(map(int, input().split())) for _ in range(n)]
grupo = [0] * n
k = 0
for u in range(n):
    if not grupo[u]:
        k += 1
        dfs(u, k)
print(k)
print(*grupo)
