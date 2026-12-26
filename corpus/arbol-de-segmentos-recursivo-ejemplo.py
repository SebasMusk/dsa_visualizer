"""---
titulo: Árbol de segmentos recursivo
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  t: segmentos  # 1d hijos1 list
entrada: |
  6 3
  4 1 5 2 6 3
  2 5
  1 6
  3 3
salida: |
  14
  21
  5
---"""
# Cada nodo guarda la suma de un tramo, y sus hijos, la de cada mitad. Una consulta baja solo por los
# nodos que se cortan con ella: el que cae entero dentro responde sin bajar más. En cada nivel se miran
# cuatro como mucho.
def build(v, l, r):
    if l == r:
        t[v] = a[l]
        return
    m = (l + r) // 2
    build(2 * v, l, m)
    build(2 * v + 1, m + 1, r)
    t[v] = t[2 * v] + t[2 * v + 1]


def query(v, l, r, x, y):
    if y < l or r < x:
        return 0
    if x <= l and r <= y:
        return t[v]
    m = (l + r) // 2
    return query(2 * v, l, m, x, y) + query(2 * v + 1, m + 1, r, x, y)


n, q = map(int, input().split())
a = [0] + list(map(int, input().split()))
t = [0] * (4 * n)
build(1, 1, n)
for _ in range(q):
    x, y = map(int, input().split())
    print(query(1, 1, n, x, y))
