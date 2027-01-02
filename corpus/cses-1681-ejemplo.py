"""---
titulo: De cuántas maneras se llega al final
problema: https://cses.fi/problemset/task/1681
original: Game Routes
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  memo: mapa  # map mapa
entrada: |
  5 6
  1 2
  1 3
  2 4
  3 4
  4 5
  3 5
salida: |
  3
---"""
# formas(u): caminos desde u hasta n. Guardando cada respuesta, cada nodo se calcula una sola vez.
import sys

sys.setrecursionlimit(10**6)
input = sys.stdin.readline
MOD = 10**9 + 7
n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
memo = {n: 1}


def formas(u):
    if u in memo:
        return memo[u]
    total = 0
    for v in adj[u]:
        total += formas(v)
    memo[u] = total % MOD
    return memo[u]


print(formas(1))
