"""---
titulo: De a a b, recogiendo todas las monedas
problema: https://cses.fi/problemset/task/3149
original: Tree Coin Collecting II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  moneda: lista  # 1d list
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hondo: lista  # 1d list
  entrada: lista  # 1d list
  sube: rejilla  # 2d dos_indices list
entrada: |
  6 3
  0 1 0 1 0 0
  1 2
  1 3
  3 4
  2 5
  5 6
  5 6
  6 3
  4 2
salida: |
  9
  6
  3
---"""
# Para recoger todas hay que pisar el trozo de árbol que las une, y cada arista suya se anda dos veces,
# menos las que van de por donde se entra a por donde se sale. Enraizando en una moneda, a ese trozo
# pertenecen los que tienen alguna debajo. Lo que hay de un nodo a otro lo dice su antepasado común, con
# saltos de potencias de dos.
import sys

sys.setrecursionlimit(300000)


def dfs(u):
    for v in ady[u]:
        if v != sube[0][u]:
            sube[0][v] = u
            hondo[v] = hondo[u] + 1
            dfs(v)
            moneda[u] |= moneda[v]


def baja(u):
    global aristas
    entrada[u] = u if moneda[u] else entrada[sube[0][u]]
    if moneda[u] and sube[0][u]:
        aristas += 1
    for v in ady[u]:
        if v != sube[0][u]:
            baja(v)


def comun(a, b):
    if hondo[a] < hondo[b]:
        a, b = b, a
    for k in range(LOG - 1, -1, -1):
        if hondo[a] - (1 << k) >= hondo[b]:
            a = sube[k][a]
    for k in range(LOG - 1, -1, -1):
        if sube[k][a] != sube[k][b]:
            a, b = sube[k][a], sube[k][b]
    return a if a == b else sube[0][a]


n, q = map(int, input().split())
LOG = n.bit_length()
moneda = [0] + list(map(int, input().split()))
ady = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
raiz = moneda.index(1)
hondo = [0] * (n + 1)
entrada = [0] * (n + 1)                     # entrada[u]: el primero del trozo que se encuentra subiendo desde u
sube = [[0] * (n + 1) for _ in range(LOG)]  # sube[k][u]: su antepasado 2^k
aristas = 0
dfs(raiz)
baja(raiz)
for k in range(1, LOG):
    for u in range(1, n + 1):
        sube[k][u] = sube[k - 1][sube[k - 1][u]]
for _ in range(q):
    a, b = map(int, input().split())
    x, y = entrada[a], entrada[b]
    fuera = hondo[a] - hondo[x] + hondo[b] - hondo[y]
    entre = hondo[x] + hondo[y] - 2 * hondo[comun(x, y)]
    print(fuera + 2 * aristas - entre)
