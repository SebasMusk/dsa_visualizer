"""---
titulo: El árbol mínimo si esta arista tiene que estar
problema: https://cses.fi/problemset/task/3409
original: MST Edge Cost
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas crece tuple_list
  padre: bosque  # 1d busca_raiz list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  con: lista  # 1d list
entrada: |
  4 5
  1 2 1
  2 3 2
  1 3 4
  3 4 3
  1 4 6
salida: |
  6
  6
  8
  6
  9
---"""
# Al meter una arista en el árbol mínimo se cierra un ciclo, y se quita la más cara de él: la del camino
# entre a y b. Sin acortar caminos, el DSU guarda con qué peso se colgó cada uno; subiendo por él aparece
# esa arista.
n, m = map(int, input().split())
aristas = []
for _ in range(m):
    a, b, w = map(int, input().split())
    aristas.append((w, a, b))
padre, tam = list(range(n + 1)), [1] * (n + 1)
con = [10**10] * (n + 1)                    # con[u]: peso con el que u se colgó de su padre
total = 0
for w, a, b in sorted(aristas):
    while padre[a] != a:
        a = padre[a]
    while padre[b] != b:
        b = padre[b]
    if a == b:
        continue
    if tam[a] > tam[b]:
        a, b = b, a
    padre[a] = b
    tam[b] += tam[a]
    con[a] = w
    total += w
for w, a, b in aristas:
    cara = 0
    while a != b:                           # se sube por el que se colgó antes
        if con[a] > con[b]:
            a, b = b, a
        cara = con[a]
        a = padre[a]
    print(total - cara + w)
