"""---
titulo: Las menos conexiones para que nada se corte
problema: https://cses.fi/problemset/task/1704
original: Network Renovation
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hojas: lista  # 1d crece list
entrada: |
  7
  1 2
  1 3
  2 4
  2 5
  3 6
  3 7
salida: |
  2
  4 6
  5 7
---"""
# Cada hoja necesita una conexión más, así que hacen falta al menos la mitad de las hojas. Basta unir, en
# el orden en que se recorren, cada una con la que está media vuelta más allá: así, por debajo de
# cualquier arista siempre sale alguna hacia fuera.
import sys

sys.setrecursionlimit(300000)


def dfs(u, padre):
    if len(ady[u]) == 1:
        hojas.append(u)
    for v in ady[u]:
        if v != padre:
            dfs(v, u)


n = int(input())
ady = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
raiz = 1
while len(ady[raiz]) == 1:                  # que no sea una hoja
    raiz += 1
hojas = []
dfs(raiz, 0)
k = len(hojas)
mitad = k // 2
print((k + 1) // 2)
for i in range(mitad):
    print(hojas[i], hojas[i + mitad])
if k % 2 == 1:
    print(hojas[-1], hojas[0])
