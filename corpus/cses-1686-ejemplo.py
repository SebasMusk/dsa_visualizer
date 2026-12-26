"""---
titulo: Recoger monedas: DP sobre las componentes
problema: https://cses.fi/problemset/task/1686
original: Coin Collector
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  moneda: lista  # 1d fija list
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  low: lista  # 1d list
  mejor: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  suyos: lista  # 1d crece list
entrada: |
  5 5
  4 5 2 7 3
  1 2
  2 1
  1 3
  2 4
  5 4
salida: |
  16
---"""
# Dentro de una componente fuerte se cogen todas las monedas. Lo que queda no tiene ciclos, y Tarjan
# cierra las componentes al revés del orden topológico: al cerrar una, las de después ya están hechas.
import sys

sys.setrecursionlimit(300000)


def dfs(u):
    global reloj
    reloj += 1
    num[u] = low[u] = reloj
    pila.append(u)
    for v in adj[u]:
        if num[v] == 0:
            dfs(v)
        if mejor[v] == 0:
            low[u] = min(low[u], low[v])
    if low[u] != num[u]:
        return
    suyos = []
    while not suyos or suyos[-1] != u:
        suyos.append(pila.pop())
    suma = luego = 0
    for x in suyos:
        suma += moneda[x]
        for v in adj[x]:
            luego = max(luego, mejor[v])
    for x in suyos:
        mejor[x] = suma + luego


n, m = map(int, input().split())
moneda = [0] + list(map(int, input().split()))
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    a, b = map(int, input().split())
    adj[a].append(b)
num, low = [0] * (n + 1), [0] * (n + 1)
mejor = [0] * (n + 1)                       # lo máximo empezando en la componente de u; 0 si aún no se ha cerrado
pila = []
reloj = 0
for u in range(1, n + 1):
    if num[u] == 0:
        dfs(u)
print(max(mejor))
