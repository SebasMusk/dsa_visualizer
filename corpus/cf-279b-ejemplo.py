"""---
titulo: Cuántos libros seguidos da tiempo a leer
problema: https://codeforces.com/problemset/problem/279/B
original: Books
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
entrada: |
  7 10
  3 4 6 2 1 5 3
salida: |
  3
---"""
# Una ventana que no pasa de t minutos: entra el libro de la derecha y, si se pasa, se sueltan los de la
# izquierda.
n, t = map(int, input().split())
a = list(map(int, input().split()))
mejor = suma = izq = 0
for der in range(n):
    suma += a[der]
    while suma > t:
        suma -= a[izq]
        izq += 1
    mejor = max(mejor, der - izq + 1)
print(mejor)
