"""---
titulo: Escribir 1, 2, 3… hasta gastar las teclas
problema: https://cses.fi/problemset/task/1086
original: Writing Numbers
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  7
salida: |
  14
---"""
# La tecla que antes se gasta es la del 1. Cuántos unos hay del 1 al x se cuenta por columnas, y el último x al que se llega se busca partiendo por la mitad.
def unos(x):
    total, col = 0, 1
    while col <= x:
        antes, cifra, detras = x // (col * 10), x // col % 10, x % col
        total += antes * col                    # las vueltas enteras de esa columna
        if cifra > 1:
            total += col
        elif cifra == 1:
            total += detras + 1
        col *= 10
    return total

n = int(input())
hi = 1
while unos(hi) <= n:
    hi *= 2
lo = hi // 2                                    # aquí sí se llega, y a hi no
while hi - lo > 1:
    x = (lo + hi) // 2
    if unos(x) <= n:
        lo = x
    else:
        hi = x
print(lo)
