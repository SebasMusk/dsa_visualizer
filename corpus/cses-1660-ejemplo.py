"""---
titulo: Trozos que suman x: dos punteros
problema: https://cses.fi/problemset/task/1660
original: Subarray Sums I
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  7 7
  2 4 1 2 7 3 4
salida: |
  4
---"""
# Son todos positivos: si el trozo se pasa, hay que quitar por la izquierda; si no llega, añadir por la derecha. Ningún
# puntero vuelve atrás.
n, x = map(int, input().split())
a = list(map(int, input().split()))
i = suma = cuantos = 0
for j in range(n):
    suma += a[j]
    while suma > x:
        suma -= a[i]
        i += 1
    if suma == x:
        cuantos += 1
print(cuantos)
