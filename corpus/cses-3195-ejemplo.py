"""---
titulo: Una fila cualquiera de una pirámide de xor
problema: https://cses.fi/problemset/task/3195
original: Xor Pyramid Row
tema: bits
nivel: 2
autor: ejemplo
vistas:
  v: lista  # 1d list
entrada: |
  6 3
  3 7 1 4 9 2
salida: |
  1 11 14
---"""
# Subir una fila es v[i] ^ v[i+1]. Subir dos es v[i] ^ v[i+2], porque el de en medio sale dos veces;
# cuatro, v[i] ^ v[i+4]. Así que cualquier altura se sube en saltos de potencias de dos.
n, k = map(int, input().split())
v = list(map(int, input().split()))
faltan = n - k
salto = 1
while salto <= faltan:
    if faltan & salto:
        v = [v[i] ^ v[i + salto] for i in range(len(v) - salto)]
    salto *= 2
print(*v)
