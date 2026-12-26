"""---
titulo: Grupos de amigos con DSU
problema: https://codeforces.com/problemset/problem/1167/C
original: News Distribution
tema: conexion
nivel: 1
autor: ejemplo
vistas:
  e: bosque  # 1d busca_raiz comprime cuenta list raiz_negativa salta
  g: lista  # 1d list
entrada: |
  9 4
  4 2 5 7 1
  2 3 6
  3 6 8 9
  2 1 4
salida: |
  5 5 4 5 5 4 5 4 4
---"""
# Un grupo de amigos se pasa la noticia: todos acaban en el mismo conjunto. Basta unir a cada uno con el primero de su grupo; al final, cada persona se entera de lo mismo que todo su
# conjunto, así que se responde con su tamaño. En e, un número negativo es una raíz, y sin el signo, el tamaño de su conjunto.
def find(x):
    if e[x] < 0:
        return x
    e[x] = find(e[x])
    return e[x]


def join(a, b):
    a, b = find(a), find(b)
    if a == b:
        return
    if e[a] > e[b]:
        a, b = b, a
    e[a] += e[b]
    e[b] = a


n, m = map(int, input().split())
e = [-1] * n
for _ in range(m):
    k, *g = map(int, input().split())
    for x in g[1:]:
        join(g[0] - 1, x - 1)
for i in range(n):
    print(-e[find(i)], end=" ")
print()
