"""---
titulo: Patinar entre montones de nieve
problema: https://codeforces.com/problemset/problem/217/A
original: Ice Skating
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  p: lista  # 2d dos_indices fija parejas tuple_list
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta
entrada: |
  5
  2 1
  5 3
  2 4
  5 6
  1 3
salida: |
  1
---"""
# Se puede ir de un montón a otro si están en la misma fila o en la misma columna. Con un DSU se juntan
# los que se alcanzan: para unir los grupos que queden hace falta uno menos que grupos hay.
def raiz(u):
    if padre[u] != u:
        padre[u] = raiz(padre[u])
    return padre[u]


n = int(input())
p = [tuple(map(int, input().split())) for _ in range(n)]
padre = list(range(n))
grupos = n
for i in range(n):
    for j in range(i):
        if p[i][0] != p[j][0] and p[i][1] != p[j][1]:
            continue
        a, b = raiz(i), raiz(j)
        if a != b:
            padre[a] = b
            grupos -= 1
print(grupos - 1)
