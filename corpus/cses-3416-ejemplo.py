"""---
titulo: Rectángulos con todas las letras
problema: https://cses.fi/problemset/task/3416
original: All Letter Subgrid Count II
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  letras: lista  # 1d list
  atras: lista  # 1d list seguidos
entrada: |
  3 2
  AAB
  ABA
  AAA
salida: |
  19
---"""
# Con las filas de arriba y de abajo fijas, cada columna es un conjunto de letras: una máscara. Cuántos
# trozos de columnas las tienen todas se cuenta con dos punteros. Un or no se puede deshacer, así que se
# guarda en dos mitades: lo que hay de cada posición a la mitad, y lo que se ha añadido después.
n, k = map(int, input().split())
g = [input() for _ in range(n)]
todas = (1 << k) - 1
total = 0
for arriba in range(n):
    letras = [0] * n
    for abajo in range(arriba, n):
        for j in range(n):
            letras[j] |= 1 << ord(g[abajo][j]) - ord("A")
        atras = [0] * (n + 1)               # atras[l]: lo que hay de l a la mitad
        delante, mitad, l = 0, -1, 0
        for r in range(n):
            delante |= letras[r]
            while l <= r and (atras[l] if l <= mitad else 0) | delante == todas:
                if l > mitad:               # se acabó la primera mitad: todo lo de delante pasa a ella
                    atras[r] = letras[r]
                    for j in range(r - 1, l - 1, -1):
                        atras[j] = atras[j + 1] | letras[j]
                    mitad, delante = r, 0
                    if atras[l] != todas:
                        break
                l += 1
            total += l                      # empezando en cualquiera de antes de l, están todas
print(total)
