"""---
titulo: Mínimo de un tramo con un árbol de segmentos
problema: https://cses.fi/problemset/task/1647
original: Static Range Minimum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  tree: segmentos  # 1d hijos1 list
entrada: |
  5 2
  4 8 3 6 1
  1 3
  2 5
salida: |
  3
  1
---"""
# Cada nodo guarda el mínimo de un tramo, y sus hijos, el de cada mitad. Una consulta baja solo por los nodos que se cortan con ella: el que cae entero dentro responde sin
# bajar más.
def build(v, l, r):
    if l == r:
        tree[v] = a[l]
        return
    mid = (l + r) // 2
    build(2 * v, l, mid)
    build(2 * v + 1, mid + 1, r)
    tree[v] = min(tree[2 * v], tree[2 * v + 1])


def query(v, l, r, x, y):
    if y < l or r < x:
        return 10**9
    if x <= l and r <= y:
        return tree[v]
    mid = (l + r) // 2
    return min(query(2 * v, l, mid, x, y), query(2 * v + 1, mid + 1, r, x, y))


n, q = map(int, input().split())
a = [0] + list(map(int, input().split()))
tree = [0] * (4 * n)
build(1, 1, n)
for _ in range(q):
    x, y = map(int, input().split())
    print(query(1, 1, n, x, y))
