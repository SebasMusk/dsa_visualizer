"""---
titulo: Un ciclo negativo
problema: https://cses.fi/problemset/task/1197
original: Cycle Finding
tema: caminos
nivel: 3
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas fija tuple_list
  dist: lista  # 1d list
  padre: funcional  # 1d list salta todos_saltan
  ciclo: lista  # 1d crece list
entrada: |
  4 5
  1 2 1
  2 4 1
  3 1 1
  4 1 -3
  4 3 -2
salida: |
  YES
  4 1 2 4
---"""
# Bellman-Ford empezando con todo a 0. Si la vuelta n mejora algo, subiendo n veces por los padres se cae
# en el ciclo.
n, m = map(int, input().split())
aristas = [tuple(map(int, input().split())) for _ in range(m)]
dist = [0] * (n + 1)
padre = [0] * (n + 1)
for vuelta in range(n):
    x = 0
    for a, b, w in aristas:
        if dist[a] + w < dist[b]:
            dist[b] = dist[a] + w
            padre[b] = a
            x = b
if x == 0:
    print("NO")
else:
    for _ in range(n):
        x = padre[x]
    ciclo = [x]
    v = padre[x]
    while v != x:
        ciclo.append(v)
        v = padre[v]
    ciclo.append(x)
    ciclo.reverse()
    print("YES")
    print(*ciclo)
