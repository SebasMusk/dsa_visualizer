"""---
titulo: Árbol de segmentos persistente
problema: https://cses.fi/problemset/task/1737
original: Range Queries and Copies
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  resto: lista  # 1d list
entrada: |
  4 5
  2 3 1 5
  3 1
  1 1 2 7
  2 1 1 3
  2 2 1 3
  1 2 4 0
salida: |
  10
  6
---"""
# Cambiar una hoja solo crea los nodos del camino hasta ella; el resto se comparte. Copiar una versión es apuntar a la misma raíz.
class Nodo:
    def __init__(self, suma, izq=None, der=None):
        self.suma = suma
        self.izq = izq
        self.der = der


def crea(l, r):
    if r - l == 1:
        return Nodo(a[l])
    m = (l + r) // 2
    i, d = crea(l, m), crea(m, r)
    return Nodo(i.suma + d.suma, i, d)


def pon(v, l, r, k, x):
    if r - l == 1:
        return Nodo(x)
    m = (l + r) // 2
    i, d = v.izq, v.der
    if k < m:
        i = pon(i, l, m, k, x)
    else:
        d = pon(d, m, r, k, x)
    return Nodo(i.suma + d.suma, i, d)


def suma(v, l, r, x, y):
    if y <= l or r <= x:
        return 0
    if x <= l and r <= y:
        return v.suma
    m = (l + r) // 2
    return suma(v.izq, l, m, x, y) + suma(v.der, m, r, x, y)


n, q = map(int, input().split())
a = list(map(int, input().split()))
version = [crea(0, n)]
for _ in range(q):
    tipo, k, *resto = map(int, input().split())
    k -= 1
    if tipo == 3:
        version.append(version[k])
        continue
    x, y = resto
    if tipo == 1:
        version[k] = pon(version[k], 0, n, x - 1, y)
    else:
        print(suma(version[k], 0, n, x - 1, y))
