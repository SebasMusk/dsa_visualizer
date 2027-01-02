"""---
titulo: Qué pila pesa más, si solo se sabe el orden
problema: https://cses.fi/problemset/task/2425
original: Stack Weights
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # 2d hijos1 tuple_list
entrada: |
  5
  3 1
  4 2
  5 1
  1 2
  2 2
salida: |
  >
  <
  >
  >
  ?
---"""
# Una pila pesa más seguro si a cada moneda de la otra se le puede poner enfrente una más pesada: contando
# desde la más pesada, nunca va por detrás. Con un 1 en las de la izquierda y un -1 en las de la derecha,
# un árbol de segmentos guarda lo más bajo y lo más alto que llegan las sumas desde el final.
def junta(a, b):
    suma_a, menor_a, mayor_a = a
    suma_b, menor_b, mayor_b = b
    return suma_a + suma_b, min(menor_b, suma_b + menor_a), max(mayor_b, suma_b + mayor_a)


n = int(input())
tam = 1
while tam < n:
    tam *= 2
t = [(0, 0, 0)] * (2 * tam)                 # (suma, menor, mayor), de las sumas que empiezan en el final de su tramo
for _ in range(n):
    c, pila = map(int, input().split())
    p = tam + c - 1
    v = 1 if pila == 1 else -1
    t[p] = (v, min(v, 0), max(v, 0))
    p //= 2
    while p >= 1:
        t[p] = junta(t[2 * p], t[2 * p + 1])
        p //= 2
    suma, menor, mayor = t[1]
    print(">" if menor >= 0 else "<" if mayor <= 0 else "?")
