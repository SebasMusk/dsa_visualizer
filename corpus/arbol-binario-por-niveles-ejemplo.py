"""---
titulo: Árbol binario por niveles
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  valores: monticulo  # 1d fija hijos0 list no_enteros por_niveles
  tree: arbol  # map mapa_hijos recorre_fila vecinos
  hijos: lista  # 1d crece list no_enteros
  q: cola  # 2d crece deque mengua
  niveles: rejilla  # 2d_desigual crece fila_crece list no_nodos
entrada: |
  7
  3 9 20 - 4 15 7
salida: |
  3
  9 20
  4 15 7
---"""
# El árbol viene en una lista: los hijos de i están en 2i + 1 y 2i + 2, y un - es que no hay nadie. Para recorrerlo por niveles, una cola: se saca un nodo y se meten sus
# hijos detrás de los que ya esperaban.
from collections import deque

n = int(input())
valores = input().split()
tree = {}
for i in range(n):
    if valores[i] != "-":
        hijos = []
        for j in (2 * i + 1, 2 * i + 2):
            hijos.append(valores[j] if j < n and valores[j] != "-" else None)
        tree[valores[i]] = hijos

q = deque([(valores[0], 0)])
niveles = []
while q:
    x, d = q.popleft()
    if d == len(niveles):
        niveles.append([])
    niveles[d].append(x)
    for h in tree[x]:
        if h is not None:
            q.append((h, d + 1))
for fila in niveles:
    print(*fila)
