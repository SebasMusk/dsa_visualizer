"""---
titulo: La red que se va rompiendo
problema: https://cses.fi/problemset/task/1677
original: Network Breakdown
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  conexiones: lista  # 2d fija parejas set
  rotas: aristas  # 2d aristas fija parejas tuple_list
  padre: bosque  # 1d al_padre busca_raiz comprime identidad list raiz_igual salta todos_saltan
  res: lista  # 1d crece list
entrada: |
  5 5 3
  1 2
  2 3
  1 3
  3 4
  4 5
  2 3
  4 5
  1 3
salida: |
  1 2 3
---"""
# Un DSU sabe juntar, pero no separar. Así que se mira la película al revés: se empieza sin las que se rompen, y se van arreglando desde la última.
n, m, k = map(int, input().split())
conexiones = {tuple(sorted(map(int, input().split()))) for _ in range(m)}
rotas = [tuple(sorted(map(int, input().split()))) for _ in range(k)]
padre = list(range(n + 1))
grupos = n


def raiz(u):
    while padre[u] != u:
        padre[u] = padre[padre[u]]
        u = padre[u]
    return u


def une(a, b):
    global grupos
    a, b = raiz(a), raiz(b)
    if a != b:
        padre[a] = b
        grupos -= 1


for a, b in conexiones - set(rotas):
    une(a, b)
res = []
for a, b in reversed(rotas):
    res.append(grupos)
    une(a, b)
print(*reversed(res))
