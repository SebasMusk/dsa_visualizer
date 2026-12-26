"""---
titulo: La más alta de muchas rectas, en cada x
problema: https://cses.fi/problemset/task/3427
original: Line Segments Trace I
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  v: rectas  # 2d crece ordena parejas rectas tuple_list
  pila: rectas  # 2d crece dos_indices mengua parejas rectas seguidos tuple_list
  res: lista  # 1d crece list
entrada: |
  4 5
  8 3
  1 6
  5 5
  0 10
salida: |
  8 7 6 6 8 10
---"""
# Vistas desde arriba, las rectas que asoman forman una curva: de izquierda a derecha, cada vez con más
# pendiente. Se añaden por pendiente, quitando de la pila las que la nueva deja tapadas, y luego se
# recorre la curva una sola vez.
def en(r, x):                               # una recta es (k, b): y = k · x + b
    return r[0] * x + r[1]


def sobra(p, q, r):                         # ¿r alcanza a p antes que q?
    return (p[1] - r[1]) * (q[0] - p[0]) <= (p[1] - q[1]) * (r[0] - p[0])


n, m = map(int, input().split())
v = []
for _ in range(n):
    b, y = map(int, input().split())
    v.append(((y - b) // m, b))
v.sort()
pila = []
for r in v:
    if pila and pila[-1][0] == r[0]:
        pila.pop()
    while len(pila) > 1 and sobra(pila[-2], pila[-1], r):
        pila.pop()
    pila.append(r)
res = []
i = 0
for x in range(m + 1):
    while i + 1 < len(pila) and en(pila[i + 1], x) >= en(pila[i], x):
        i += 1
    res.append(en(pila[i], x))
print(*res)
