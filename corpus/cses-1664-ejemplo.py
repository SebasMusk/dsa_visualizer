"""---
titulo: Películas que caben en un rato
problema: https://cses.fi/problemset/task/1664
original: Movie Festival Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  pelis: lista  # 2d fija parejas tuple_list
  ratos: lista  # 2d fija parejas tuple_list
  salto: rejilla  # 2d dos_indices list
entrada: |
  5 3
  2 5
  6 10
  4 7
  9 10
  7 9
  5 9
  2 10
  7 10
salida: |
  1
  3
  2
---"""
# Estando libre en t, lo mejor es la película que antes acaba de las que empiezan desde t. Eso lleva a
# otro momento, y de ahí a otro: con saltos de 1, 2, 4, 8… películas, cada consulta son unos pocos saltos.
n, q = map(int, input().split())
pelis = [tuple(map(int, input().split())) for _ in range(n)]
ratos = [tuple(map(int, input().split())) for _ in range(q)]
fin = max(b for a, b in pelis + ratos)
LOG = n.bit_length()
salto = [[fin + 1] * (fin + 2) for _ in range(LOG)]            # fin + 1: ya no hay más
for a, b in pelis:
    salto[0][a] = min(salto[0][a], b)
for t in range(fin, -1, -1):
    salto[0][t] = min(salto[0][t], salto[0][t + 1])
for k in range(1, LOG):
    for t in range(fin + 2):
        salto[k][t] = salto[k - 1][salto[k - 1][t]]
for a, b in ratos:
    vistas = 0
    for k in range(LOG - 1, -1, -1):
        if salto[k][a] <= b:
            a = salto[k][a]
            vistas += 1 << k
    print(vistas)
