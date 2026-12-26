"""---
titulo: La pizza gigante: 2-SAT
problema: https://cses.fi/problemset/task/1684
original: Giant Pizza
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  comp: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  gusto: lista  # 1d crece list no_enteros
entrada: |
  4 3
  + 1 + 2
  - 1 + 3
  - 2 - 3
  + 1 - 3
salida: |
  + - +
---"""
# «a o b» son dos flechas: si no a, entonces b; si no b, entonces a. No hay solución si x y no x acaban en
# la misma componente fuerte. Si no, gana la que Tarjan cierra antes.
import sys

sys.setrecursionlimit(500000)


def dfs(u):
    global reloj, comps
    reloj += 1
    num[u] = low[u] = reloj
    pila.append(u)
    for v in adj[u]:
        if num[v] == 0:
            dfs(v)
        if comp[v] == 0:
            low[u] = min(low[u], low[v])
    if low[u] != num[u]:
        return
    comps += 1
    while comp[u] == 0:
        comp[pila.pop()] = comps


m, n = map(int, input().split())
adj = [[] for _ in range(2 * n)]            # 2·i: el ingrediente i sí;  2·i + 1: no
for _ in range(m):
    s1, x, s2, y = input().split()
    a = 2 * (int(x) - 1) + (s1 == "-")
    b = 2 * (int(y) - 1) + (s2 == "-")
    adj[a ^ 1].append(b)
    adj[b ^ 1].append(a)
num, low, comp = [0] * (2 * n), [0] * (2 * n), [0] * (2 * n)
pila = []
reloj = comps = 0
for u in range(2 * n):
    if num[u] == 0:
        dfs(u)
gusto = []
for i in range(n):
    if comp[2 * i] == comp[2 * i + 1]:
        print("IMPOSSIBLE")
        break
    gusto.append("+" if comp[2 * i] < comp[2 * i + 1] else "-")
else:
    print(*gusto)
