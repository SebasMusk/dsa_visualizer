"""---
titulo: Los colores que más salen en cada subárbol
problema: https://codeforces.com/problemset/problem/600/E
original: Lomsat gelral
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  color: lista  # 1d fija list
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  res: lista  # 1d list
  hay: mapa  # map mapa
  suyo: mapa  # map mapa
entrada: |
  6
  2 3 3 1 2 3
  1 2
  1 3
  2 4
  2 5
  3 6
salida: |
  3 6 3 1 2 3
---"""
# Cada nodo lleva cuántas veces sale cada color en su subárbol. Al juntar lo de un hijo se vuelca siempre
# el mapa pequeño en el grande: así, cada color se mueve pocas veces.
import sys

sys.setrecursionlimit(300000)


def dfs(u, padre):                          # cuántos hay de cada color, cuánto sale el que más y lo que suman los que salen eso
    hay = {color[u]: 1}
    veces, suma = 1, color[u]
    for v in ady[u]:
        if v == padre:
            continue
        suyo, suyas, otra = dfs(v, u)
        if len(suyo) > len(hay):
            hay, suyo, veces, suma = suyo, hay, suyas, otra
        for c, k in suyo.items():
            hay[c] = hay.get(c, 0) + k
            if hay[c] > veces:
                veces, suma = hay[c], 0
            if hay[c] == veces:
                suma += c
    res[u] = suma
    return hay, veces, suma


n = int(input())
color = [0] + list(map(int, input().split()))
ady = [[] for _ in range(n + 1)]
for _ in range(n - 1):
    a, b = map(int, input().split())
    ady[a].append(b)
    ady[b].append(a)
res = [0] * (n + 1)
dfs(1, 0)
print(*res[1:])
