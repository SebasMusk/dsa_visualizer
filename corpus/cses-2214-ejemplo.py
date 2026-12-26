"""---
titulo: Una permutación con justo k inversiones
problema: https://cses.fi/problemset/task/2214
original: Inverse Inversions
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  res: lista  # 1d crece list
entrada: |
  6 8
salida: |
  6 1 5 2 3 4
---"""
# Se escribe de izquierda a derecha. Poner el mayor de los que quedan crea una inversión con cada uno de
# los demás: si caben, se pone. Si no, se pone el menor, que no crea ninguna, y con uno menos ya cabrán.
n, k = map(int, input().split())
menor, mayor = 1, n                         # los que quedan van de uno a otro
res = []
while menor <= mayor:
    if k >= mayor - menor:
        k -= mayor - menor
        res.append(mayor)
        mayor -= 1
    else:
        res.append(menor)
        menor += 1
print(*res)
