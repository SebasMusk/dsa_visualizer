"""---
titulo: Restaurantes sin demasiados gatos en el camino
problema: https://codeforces.com/problemset/problem/580/C
original: Kefa and Park
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  gato: lista  # 1d fija list
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
entrada: |
  8 1
  1 0 1 1 0 1 0 1
  1 2
  1 3
  2 4
  2 5
  3 6
  5 7
  5 8
salida: |
  3
---"""
# Al bajar por el árbol se cuentan los gatos seguidos: si pasan de m, por ahí no se sigue. Suma cada hoja
# a la que se llega.
import sys

sys.setrecursionlimit(300000)


def baja(u, padre, seguidos):
    global llega
    seguidos = seguidos + 1 if gato[u] else 0
    if seguidos > m:
        return
    hoja = True
    for v in adj[u]:
        if v != padre:
            hoja = False
            baja(v, u, seguidos)
    if hoja:
        llega += 1


n, m = map(int, input().split())
gato = [0] + list(map(int, input().split()))
adj = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    adj[a].append(b)
    adj[b].append(a)
llega = 0
baja(1, 0, 0)
print(llega)
