"""---
titulo: Lo que cuesta que un tramo no baje
problema: https://cses.fi/problemset/task/2416
original: Increasing Array Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  pre: lista  # 1d list
  coste: lista  # 1d list
  desde: cubetas  # 2d_desigual fila_crece filas_ajenas recorre_fila weighted_adj
  res: lista  # 1d list
  pila: pila  # 1d crece list mengua
entrada: |
  6 3
  2 1 5 3 4 6
  1 6
  2 4
  4 5
salida: |
  4
  2
  0
---"""
# En [a, b] cada elemento sube hasta el mayor de los que lleva delante. Mirando los principios de derecha
# a izquierda, el elemento a manda hasta el siguiente mayor que él, y desde ahí todo es como si se
# empezara en ese: se suma por saltos.
from bisect import bisect_left

n, q = map(int, input().split())
x = [0] + list(map(int, input().split())) + [0]
pre, coste = [0] * (n + 2), [0] * (n + 2)
for i in range(1, n + 1):
    pre[i] = pre[i - 1] + x[i]
desde = [[] for _ in range(n + 1)]
for k in range(q):
    a, b = map(int, input().split())
    desde[a].append((b, k))
res = [0] * q
pila = [-(n + 1)]                           # el siguiente mayor, el siguiente mayor que ese… En negativo, para poder buscar
for i in range(n, 0, -1):
    while len(pila) > 1 and x[-pila[-1]] <= x[i]:
        pila.pop()
    j = -pila[-1]
    coste[i] = coste[j] + x[i] * (j - i) - (pre[j - 1] - pre[i - 1])        # lo que cuesta desde i hasta el final
    pila.append(-i)
    for b, k in desde[i]:
        m = -pila[bisect_left(pila, -b)]    # el último que manda antes de b
        res[k] = coste[i] - coste[m] + x[m] * (b - m + 1) - (pre[b] - pre[m - 1])
print(*res, sep="\n")
