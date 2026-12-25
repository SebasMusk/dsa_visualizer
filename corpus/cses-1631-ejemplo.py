"""---
titulo: Dos amigos y una sola copia de cada libro
problema: https://cses.fi/problemset/task/1631
original: Reading Books
tema: voraces
nivel: 1
autor: ejemplo
vistas:
  libros: lista  # 1d fija list
entrada: |
  4
  3 9 2 1
salida: |
  18
---"""
# Tardan al menos lo que suman todos los libros, y también dos veces el más largo: mientras uno lo lee, el otro espera.
# Y con uno de esos dos tiempos siempre se puede.
n = int(input())
libros = list(map(int, input().split()))
total = largo = 0
for t in libros:
    total += t
    largo = max(largo, t)
print(max(total, 2 * largo))
