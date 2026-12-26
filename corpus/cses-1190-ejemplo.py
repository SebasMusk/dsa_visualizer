"""---
titulo: El mejor tramo, con cambios
problema: https://cses.fi/problemset/task/1190
original: Subarray Sum Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # 2d dos_indices hijos1 tuple_list
entrada: |
  5 3
  1 2 -3 5 -1
  2 6
  3 1
  2 -2
salida: |
  9
  13
  6
---"""
# Cada nodo sabe su suma, su mejor principio, su mejor final y su mejor tramo: con eso basta para juntar
# dos.
def hoja(x):
    mas = max(x, 0)
    return x, mas, mas, mas


def junta(a, b):
    suma_a, pre_a, suf_a, mejor_a = a
    suma_b, pre_b, suf_b, mejor_b = b
    return suma_a + suma_b, max(pre_a, suma_a + pre_b), max(suf_b, suma_b + suf_a), max(mejor_a, mejor_b, suf_a + pre_b)


n, m = map(int, input().split())
hojas = 1
while hojas < n:
    hojas *= 2
t = [(0, 0, 0, 0)] * (2 * hojas)            # (suma, mejor principio, mejor final, mejor tramo)
for i, x in enumerate(map(int, input().split())):
    t[hojas + i] = hoja(x)
for v in range(hojas - 1, 0, -1):
    t[v] = junta(t[2 * v], t[2 * v + 1])
for _ in range(m):
    k, x = map(int, input().split())
    v = hojas + k - 1
    t[v] = hoja(x)
    v //= 2
    while v >= 1:
        t[v] = junta(t[2 * v], t[2 * v + 1])
        v //= 2
    print(t[1][3])
