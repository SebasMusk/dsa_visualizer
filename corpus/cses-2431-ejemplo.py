"""---
titulo: La cifra número k de 123456789101112…
problema: https://cses.fi/problemset/task/2431
original: Digit Queries
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  numero: texto  # str texto
entrada: |
  3
  7
  19
  1234
salida: |
  7
  4
  4
---"""
# Los números de 1 cifra ocupan 9 sitios; los de 2, 90 · 2; los de 3, 900 · 3… Se van quitando grupos
# hasta dar con el de k, y dentro del grupo, una división dice en qué número cae y el resto, en cuál de
# sus cifras.
for _ in range(int(input())):
    k = int(input()) - 1                        # desde 0
    primero = cifras = 1
    while k >= 9 * primero * cifras:
        k -= 9 * primero * cifras
        primero *= 10
        cifras += 1
    numero = str(primero + k // cifras)
    print(numero[k % cifras])
