"""---
titulo: Los vuelos que faltan para poder ir a cualquier sitio
problema: https://cses.fi/problemset/task/1685
original: New Flight Routes
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  bajo: lista  # 1d list
  grupo: lista  # 1d list raiz_negativa
  pila: pila  # 1d crece list mengua solo_el_final
  alguna: lista  # 1d crece list
  sig: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  visto: lista  # 1d list no_enteros
  llega: lista  # 1d list no_enteros
  usado: lista  # 1d list no_enteros
  origen: lista  # 1d crece list
  meta: lista  # 1d crece list
  vuelos: aristas  # 2d aristas crece parejas tuple_list
entrada: |
  6 5
  1 2
  2 3
  3 2
  4 3
  4 5
salida: |
  3
  2 4
  5 6
  6 1
---"""
# Se juntan las ciudades que ya se alcanzan entre sí. En lo que queda, a los orígenes no llega nadie y de
# los finales no sale nadie: hacen falta tantos vuelos como el mayor de los dos números. Se empareja cada
# origen con un final al que llegue, se encadenan esas parejas en un círculo, y el resto se cuelga de él.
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
    alguna.append(u)
    grupos += 1


def busca(g):                               # un final sin usar al que se llegue desde g
    visto[g] = True
    if not sig[g]:
        return g
    for h in sig[g]:
        if not visto[h]:
            x = busca(h)
            if x >= 0:
                return x
    return -1


n, m = map(int, input().split())
ady = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    ady[a].append(b)
num, bajo, grupo = [0] * (n + 1), [0] * (n + 1), [-1] * (n + 1)
pila, alguna = [], []                       # alguna[g]: una ciudad del grupo g
reloj = grupos = 0
for u in range(1, n + 1):
    if num[u] == 0:
        dfs(u)
sig = [[] for _ in range(grupos)]
visto, llega, usado = [False] * grupos, [False] * grupos, [False] * grupos
for u in range(1, n + 1):
    for v in ady[u]:
        if grupo[u] != grupo[v]:
            sig[grupo[u]].append(grupo[v])
            llega[grupo[v]] = True
origen, meta, sobran = [], [], []           # origen[i] llega a meta[i]
for g in range(grupos):
    if llega[g]:
        continue
    x = busca(g)
    if x < 0:
        sobran.append(g)
    else:
        origen.append(g)
        meta.append(x)
        usado[x] = True
vuelos = []
k = len(origen)
if grupos > 1:
    for i in range(k):
        vuelos.append((meta[i], origen[(i + 1) % k]))
    for g in range(grupos):                 # los finales sin pareja: con un origen sin pareja o, si no quedan, al círculo
        if not sig[g] and not usado[g]:
            vuelos.append((g, sobran.pop() if sobran else origen[0]))
    for g in sobran:
        vuelos.append((meta[0], g))
print(len(vuelos))
for g, h in vuelos:
    print(alguna[g], alguna[h])
