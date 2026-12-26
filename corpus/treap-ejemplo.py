"""---
titulo: Treap
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  6
  5 40
  2 70
  8 90
  1 20
  6 30
  9 10
salida: |
  6 8
---"""
# Un árbol de búsqueda que se mantiene bajo gracias al azar: por val es de búsqueda, y por pri, un
# montículo. Con dos operaciones se hace todo: split parte el árbol en los menores que k y los demás, y
# merge los vuelve a pegar.
class Node:
    def __init__(self, val, pri):
        self.val = val
        self.pri = pri
        self.cnt = 1
        self.l = None
        self.r = None


def cnt(t):
    return t.cnt if t else 0


def pull(t):
    t.cnt = cnt(t.l) + cnt(t.r) + 1


def split(t, k):
    if t is None:
        return None, None
    if t.val < k:
        t.r, b = split(t.r, k)
        pull(t)
        return t, b
    a, t.l = split(t.l, k)
    pull(t)
    return a, t


def merge(a, b):
    if a is None or b is None:
        return a or b
    if a.pri > b.pri:
        a.r = merge(a.r, b)
        pull(a)
        return a
    b.l = merge(a, b.l)
    pull(b)
    return b


n = int(input())
root = None
for _ in range(n):
    x, p = map(int, input().split())
    a, b = split(root, x)
    root = merge(merge(a, Node(x, p)), b)
print(cnt(root), root.val)
