"""---
titulo: Kruskal
problema: https://cses.fi/problemset/task/1675
original: Road Reparation
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas crece ordena tuple_list
  padre: bosque  # 1d busca_raiz list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
entrada: |
  6 8
  1 2 4
  1 3 3
  2 3 1
  2 4 7
  3 4 6
  4 5 2
  5 6 5
  4 6 8
salida: |
  17
---"""
# Las carreteras, de la más barata a la más cara. Cada una se arregla solo si une dos grupos que aún
# estaban separados; si no, cerraría un ciclo y sobra. Un DSU dice en qué grupo está cada ciudad.
def busca(x):
    while x != padre[x]:
        x = padre[x]
    return x


n, m = map(int, input().split())
aristas = []
for _ in range(m):
    u, v, w = map(int, input().split())
    aristas.append((w, u, v))
aristas.sort()
padre, tam = list(range(n + 1)), [1] * (n + 1)
total, grupos = 0, n
for w, u, v in aristas:
    a, b = busca(u), busca(v)
    if a == b:
        continue
    if tam[a] < tam[b]:
        a, b = b, a
    padre[b] = a
    tam[a] += tam[b]
    total += w
    grupos -= 1
print("IMPOSSIBLE" if grupos > 1 else total)
