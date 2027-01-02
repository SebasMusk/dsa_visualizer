"""---
titulo: ¿Se puede llegar de a a b?
problema: https://cses.fi/problemset/task/2143
original: Reachability Queries
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  bajo: lista  # 1d list
  grupo: lista  # 1d list raiz_negativa
  pila: pila  # 1d crece list mengua solo_el_final
  son: cubetas  # 2d_desigual fila_crece filas_ajenas list no_nodos recorre_fila
  llega: lista  # 1d list
entrada: |
  6 6 4
  1 2
  2 3
  3 1
  3 4
  5 4
  4 6
  2 6
  6 2
  1 3
  5 1
salida: |
  YES
  NO
  YES
  NO
---"""
# Los que se alcanzan unos a otros llegan a los mismos sitios: se juntan en uno (Tarjan). Lo que queda no tiene ciclos, y Tarjan numera cada grupo después de los que alcanza. Así, a
# donde llega uno es la unión de a donde llegan sus vecinos: con los bits de un entero enorme, un solo |.
import sys

sys.setrecursionlimit(300000)


def dfs(u):
    global reloj, grupos
    reloj += 1
    num[u] = bajo[u] = reloj
    pila.append(u)
    for v in ady[u]:
        if num[v] == 0:
            dfs(v)
        if grupo[v] < 0:
            bajo[u] = min(bajo[u], bajo[v])
    if bajo[u] < num[u]:
        return
    while grupo[u] < 0:
        grupo[pila.pop()] = grupos
    grupos += 1


n, m, q = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
num, bajo, grupo = [0] * (n + 1), [0] * (n + 1), [-1] * (n + 1)
pila = []
reloj = grupos = 0
for u in range(1, n + 1):
    if num[u] == 0:
        dfs(u)
son = [[] for _ in range(grupos)]
for u in range(1, n + 1):
    son[grupo[u]].append(u)
llega = [1 << g for g in range(grupos)]
for g in range(grupos):
    for u in son[g]:
        for v in ady[u]:
            llega[g] |= llega[grupo[v]]
for _ in range(q):
    a, b = map(int, input().split())
    print("YES" if llega[grupo[a]] >> grupo[b] & 1 else "NO")
