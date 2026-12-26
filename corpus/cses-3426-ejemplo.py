"""---
titulo: Ventana que se desliza: el xor
problema: https://cses.fi/problemset/task/3426
original: Sliding Window Xor
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  v: lista  # 1d crece list
entrada: |
  8 3
  5 3 4 17
salida: |
  28
---"""
# El xor se deshace con el mismo número: hacerlo dos veces es como no hacerlo. Así que entra uno y sale
# otro con la misma operación.
n, k = map(int, input().split())
x, a, b, c = map(int, input().split())
v = []
ventana = res = 0
for i in range(n):
    v.append(x)
    ventana ^= v[i]
    if i >= k:
        ventana ^= v[i - k]
    if i >= k - 1:
        res ^= ventana
    x = (a * x + b) % c
print(res)
