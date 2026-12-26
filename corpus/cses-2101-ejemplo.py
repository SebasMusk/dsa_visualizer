"""---
titulo: Desde qué día se puede ir de a a b
problema: https://cses.fi/problemset/task/2101
original: New Roads Queries
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  dia: lista  # 1d list
entrada: |
  6 5 3
  1 2
  3 4
  2 4
  1 3
  5 4
  1 4
  5 2
  6 1
salida: |
  3
  5
  -1
---"""
# En un DSU sin acortar caminos, cada nodo guarda qué día se colgó de su padre, y al subir los días van a
# más. Para a y b se sube siempre por el que se colgó antes: cuando coinciden, el último día es la
# respuesta.
INF = 10**9
n, m, q = map(int, input().split())
padre, tam = list(range(n + 1)), [1] * (n + 1)
dia = [INF] * (n + 1)
for d in range(1, m + 1):
    a, b = map(int, input().split())
    while padre[a] != a:
        a = padre[a]
    while padre[b] != b:
        b = padre[b]
    if a == b:
        continue
    if tam[a] > tam[b]:                     # el pequeño se cuelga del grande: así nadie queda muy abajo
        a, b = b, a
    padre[a] = b
    tam[b] += tam[a]
    dia[a] = d
for _ in range(q):
    a, b = map(int, input().split())
    res = 0
    while a != b:
        if dia[a] > dia[b]:
            a, b = b, a
        if dia[a] == INF:                   # las dos son raíces, y distintas
            res = -1
            break
        res = dia[a]
        a = padre[a]
    print(res)
