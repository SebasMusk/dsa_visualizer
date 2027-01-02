"""---
titulo: Volver a pintar una rejilla con tres colores: 2-SAT
problema: https://cses.fi/problemset/task/3312
original: Grid Coloring II
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  mapa: texto  # fija str texto
  letra: rejilla  # dos_indices fija list textos
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vecinas: lista  # 1d crece list
  num: lista  # 1d list
  bajo: lista  # 1d list
  grupo: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  nuevo: texto  # fija str texto
entrada: |
  2 3
  ABA
  BBC
salida: |
  BAB
  ACA
---"""
# A cada casilla le quedan dos colores: es una variable que vale sí o no. Que dos vecinas no lleven el
# mismo son implicaciones, «si esta es A, esa tiene que ser la otra», y se resuelven con las componentes
# fuertes: si las dos opciones de una casilla están en la misma, no se puede.
import sys

sys.setrecursionlimit(600000)


def tarjan(u):
    global cuenta, grupos
    cuenta += 1
    num[u] = bajo[u] = cuenta
    pila.append(u)
    for v in g[u]:
        if num[v] == 0:
            tarjan(v)
        if grupo[v] == -1:
            bajo[u] = min(bajo[u], bajo[v])
    if bajo[u] < num[u]:
        return
    while grupo[u] == -1:
        grupo[pila.pop()] = grupos
    grupos += 1


n, m = map(int, input().split())
mapa = "".join(input() for _ in range(n))
letra = ["ABC".replace(c, "") for c in mapa]                # las dos que le quedan a cada casilla
g = [[] for _ in range(2 * n * m)]
for x in range(n * m):
    vecinas = []
    if (x + 1) % m != 0:
        vecinas.append(x + 1)
    if x + m < n * m:
        vecinas.append(x + m)
    for y in vecinas:
        for i in range(2):
            for j in range(2):
                if letra[x][i] == letra[y][j]:
                    g[2 * x + i].append(2 * y + 1 - j)
                    g[2 * y + j].append(2 * x + 1 - i)
num, bajo, grupo = [0] * (2 * n * m), [0] * (2 * n * m), [-1] * (2 * n * m)
pila = []
cuenta = grupos = 0
for u in range(2 * n * m):
    if num[u] == 0:
        tarjan(u)
if any(grupo[2 * x] == grupo[2 * x + 1] for x in range(n * m)):
    print("IMPOSSIBLE")
else:                                       # la que se cierra antes no obliga a lo contrario
    nuevo = "".join(letra[x][grupo[2 * x + 1] < grupo[2 * x]] for x in range(n * m))
    for f in range(n):
        print(nuevo[f * m:f * m + m])
