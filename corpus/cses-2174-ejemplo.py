"""---
titulo: Quitar cifras, con números enormes
problema: https://cses.fi/problemset/task/2174
original: Removing Digits II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  gasta(): mapa  # grupos map mapa_listas
entrada: |
  123
salida: |
  22
---"""
# Siempre conviene quitar la cifra más grande. Con números enormes no se puede ir de una en una, pero lo que se tarda en gastar las cifras de la derecha solo depende de cuáles son y
# de la mayor que tengan delante, y eso se repite muchas veces.
from functools import lru_cache

@lru_cache(None)
def gasta(k, x, m):
    """Las k últimas cifras son x, y la mayor de delante, m. Cuántos pasos hasta tener que pedir a la de delante, y qué queda entonces."""
    if k == 1:
        if m == 0:
            return (1 if x > 0 else 0), 0
        if x < m:
            return 1, x - m + 10
        return 2, 10 - m                        # se queda en cero y al siguiente paso pide
    pasos, base = 0, 10 ** (k - 1)
    cifra, resto = x // base, x % base
    while True:
        p, resto = gasta(k - 1, resto, max(m, cifra))
        pasos += p
        if cifra == 0:
            break
        cifra -= 1
    return pasos, (9 * base + resto if m > 0 else 0)

n = int(input())
print(gasta(len(str(n)), n, 0)[0])
