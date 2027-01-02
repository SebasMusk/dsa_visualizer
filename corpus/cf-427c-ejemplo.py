"""---
titulo: Comisarías que vigilen toda la ciudad
problema: https://codeforces.com/problemset/problem/427/C
original: Checkposts
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  coste: lista  # 1d fija list
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  entra: lista  # 1d list
  bajo: lista  # 1d list
  dentro: lista  # 1d list no_enteros
  pila: pila  # 1d crece list mengua solo_el_final
  suyos: lista  # 1d crece list
entrada: |
  6
  3 1 1 5 2 2
  7
  1 2
  2 3
  3 1
  3 4
  4 5
  5 6
  6 5
salida: |
  8 4
---"""
# Desde un cruce se vigilan los que se alcanzan y pueden volver: su componente fuerte. En cada una basta
# con el cruce más barato, y las maneras son tantas como cruces valgan eso, multiplicadas. Las
# componentes, con Tarjan.
import sys

sys.setrecursionlimit(300000)
MOD = 10**9 + 7


def dfs(u):
    global reloj, total, maneras
    reloj += 1
    entra[u] = bajo[u] = reloj
    pila.append(u)
    dentro[u] = True
    for v in ady[u]:
        if entra[v] == 0:
            dfs(v)
            bajo[u] = min(bajo[u], bajo[v])
        elif dentro[v]:
            bajo[u] = min(bajo[u], entra[v])
    if bajo[u] < entra[u]:
        return
    suyos = []                              # u es el primero de su componente: se saca entera
    while dentro[u]:
        v = pila.pop()
        dentro[v] = False
        suyos.append(coste[v])
    barato = min(suyos)
    total += barato
    maneras = maneras * suyos.count(barato) % MOD


n = int(input())
coste = [0] + list(map(int, input().split()))
ady = [[] for _ in range(n + 1)]
for _ in range(int(input())):
    a, b = map(int, input().split())
    ady[a].append(b)
entra, bajo = [0] * (n + 1), [0] * (n + 1)
dentro = [False] * (n + 1)
pila = []
reloj, total, maneras = 0, 0, 1
for u in range(1, n + 1):
    if entra[u] == 0:
        dfs(u)
print(total, maneras)
