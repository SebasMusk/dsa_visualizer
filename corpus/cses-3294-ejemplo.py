"""---
titulo: Una lista con las sumas que piden
problema: https://cses.fi/problemset/task/3294
original: Subarray Sum Constraints
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  pre: lista  # 1d list no_enteros
  q: cola  # 1d crece deque mengua
entrada: |
  5 4
  1 3 6
  2 4 7
  4 4 2
  1 1 1
salida: |
  YES
  1 -1 6 2 -8
---"""
# Con sumas acumuladas, lo que suma el tramo de l a r es pre[r] - pre[l-1]: cada condición es una arista
# que dice cuánto se llevan esas dos. Se recorre el grafo poniendo valores, y si a una le tocan dos
# distintos, no se puede.
from collections import deque


def valores():
    pre = [None] * (n + 1)
    for i in range(n + 1):
        if pre[i] is not None:
            continue
        pre[i] = 0                          # la primera de cada grupo
        q = deque([i])
        while q:
            u = q.popleft()
            for v, d in g[u]:
                if pre[v] is None:
                    pre[v] = pre[u] + d
                    q.append(v)
                elif pre[v] != pre[u] + d:
                    return None
    return pre


n, m = map(int, input().split())
g = [[] for _ in range(n + 1)]
for _ in range(m):
    l, r, s = map(int, input().split())
    g[l - 1].append((r, s))
    g[r].append((l - 1, -s))
pre = valores()
if pre is None:
    print("NO")
else:
    print("YES")
    print(*[pre[i] - pre[i - 1] for i in range(1, n + 1)])
