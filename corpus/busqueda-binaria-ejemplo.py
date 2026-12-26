"""---
titulo: Búsqueda binaria
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  10 21
  1 3 4 8 10 13 17 21 21 30
salida: |
  Está en la posición 7
---"""
# La primera posición con a[i] >= x. En cada paso se descarta la mitad de lo que queda.
n, x = map(int, input().split())
a = list(map(int, input().split()))
l, r = 0, n                                 # la respuesta está en [l, r]
while l < r:
    m = (l + r) // 2
    if a[m] >= x:
        r = m
    else:
        l = m + 1
if l < n and a[l] == x:
    print("Está en la posición", l)
else:
    print("No está")
