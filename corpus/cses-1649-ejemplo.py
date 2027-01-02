"""---
titulo: Árbol de segmentos iterativo
problema: https://cses.fi/problemset/task/1649
original: Dynamic Range Minimum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  s: segmentos  # 1d hijos1 list
entrada: |
  8 3
  5 2 7 1 9 4 6 3
  2 1 3
  1 4 8
  2 3 6
salida: |
  2
  4
---"""
# Las hojas, de n a 2n - 1, son los valores, y cada nodo guarda el mínimo de sus dos hijos. Al cambiar uno
# se sube hasta la raíz. Para preguntar, los dos extremos suben a la vez, cogiendo el nodo que se quede
# fuera al subir.
def update(pos, val):
    pos += n
    s[pos] = val
    pos //= 2
    while pos >= 1:
        s[pos] = min(s[2 * pos], s[2 * pos + 1])
        pos //= 2


def query(b, e):                            # el mínimo de [b, e)
    r = 10**9
    b += n
    e += n
    while b < e:
        if b % 2 == 1:
            r = min(r, s[b])
            b += 1
        if e % 2 == 1:
            e -= 1
            r = min(r, s[e])
        b //= 2
        e //= 2
    return r


n, q = map(int, input().split())
s = [10**9] * (2 * n)
for i, x in enumerate(map(int, input().split())):
    update(i, x)
for _ in range(q):
    op, a, b = map(int, input().split())
    if op == 1:
        update(a - 1, b)
    else:
        print(query(a - 1, b))
