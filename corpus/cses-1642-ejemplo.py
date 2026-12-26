"""---
titulo: Cuatro que suman x
problema: https://cses.fi/problemset/task/1642
original: Sum of Four Values
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  pareja: mapa  # grupos map mapa_listas
entrada: |
  8 15
  3 2 5 8 1 3 2 3
salida: |
  1 2 4 7
---"""
# Se apuntan las sumas de las parejas que quedan a la izquierda. Al llegar a una pareja (i, j), si la suma
# que le falta está apuntada, ya hay cuatro; y como solo hay parejas de antes de i, no se repite ninguno.
def cuatro():
    pareja = {}
    for i in range(n):
        for j in range(i + 1, n):
            falta = x - a[i] - a[j]
            if falta in pareja:
                p, q = pareja[falta]
                return p + 1, q + 1, i + 1, j + 1
        for j in range(i):
            pareja[a[i] + a[j]] = (j, i)
    return ["IMPOSSIBLE"]


n, x = map(int, input().split())
a = list(map(int, input().split()))
print(*cuatro())
