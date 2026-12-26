"""---
titulo: Ventana que se desliza: la suma
problema: https://cses.fi/problemset/task/3220
original: Sliding Window Sum
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  v: lista  # 1d crece list
entrada: |
  8 3
  5 3 4 17
salida: |
  10
---"""
# Al pasar de una ventana a la siguiente entra un número por la derecha y sale otro por la izquierda: se
# suma uno y se resta el otro, sin volver a mirar los de en medio.
n, k = map(int, input().split())
x, a, b, c = map(int, input().split())
v = [x]
for i in range(1, n):
    v.append((a * v[-1] + b) % c)
suma = res = 0
for i in range(n):
    suma += v[i]
    if i >= k:
        suma -= v[i - k]
    if i >= k - 1:                          # piden el xor de todas las sumas, para no escribir millones
        res ^= suma
print(res)
