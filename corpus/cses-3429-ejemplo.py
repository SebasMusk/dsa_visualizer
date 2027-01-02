"""---
titulo: Rectas que van llegando, y cuál gana en x
problema: https://cses.fi/problemset/task/3429
original: Lines and Queries I
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  pide: cubetas  # 2d_desigual fija list no_nodos
  p[]: lista  # 1d list rectas
  t: segmentos  # 2d hijos1 intercambia rectas tuple_list
entrada: |
  6
  1 1 0
  1 -1 9
  2 2
  1 0 6
  2 4
  2 10
salida: |
  7
  6
  10
---"""
# Árbol de Li Chao: cada tramo guarda la recta que gana en su punto medio. La que pierde solo puede ganar
# a un lado, y baja a esa mitad. Para preguntar por x basta mirar las rectas que hay de la raíz a su hoja.
def en(r, x):                               # una recta es (a, b): y = a · x + b
    return r[0] * x + r[1]


def pon(r, p, izq, der):
    medio = (izq + der) // 2
    if en(r, medio) > en(t[p], medio):
        r, t[p] = t[p], r
    if izq == der:
        return
    if en(r, izq) > en(t[p], izq):
        pon(r, 2 * p, izq, medio)
    if en(r, der) > en(t[p], der):
        pon(r, 2 * p + 1, medio + 1, der)


def mayor(x, p, izq, der):
    if izq == der:
        return en(t[p], x)
    medio = (izq + der) // 2
    if x <= medio:
        abajo = mayor(x, 2 * p, izq, medio)
    else:
        abajo = mayor(x, 2 * p + 1, medio + 1, der)
    return max(en(t[p], x), abajo)


pide = [list(map(int, input().split())) for _ in range(int(input()))]
fin = max([p[1] for p in pide if p[0] == 2], default=0)         # la x más grande por la que se pregunta
t = [(0, -4 * 10**18)] * (4 * (fin + 1))
for que, *p in pide:
    if que == 1:
        pon((p[0], p[1]), 1, 0, fin)
    else:
        print(mayor(p[0], 1, 0, fin))
