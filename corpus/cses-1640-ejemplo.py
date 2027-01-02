"""---
titulo: Dos punteros: pareja que suma x
problema: https://cses.fi/problemset/task/1640
original: Sum of Two Values
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 2d dos_indices ordena parejas tuple_list
entrada: |
  6 11
  2 7 5 1 9 4
salida: |
  1 5
---"""
# Con los números en orden, un puntero en el menor y otro en el mayor. Si la suma se queda corta, el menor
# no sirve con ninguno; si se pasa, el que no sirve es el mayor. En cada paso se descarta uno.
def pareja():
    l, r = 0, n - 1
    while l < r:
        s = a[l][0] + a[r][0]
        if s == x:
            return a[l][1], a[r][1]
        if s < x:
            l += 1
        else:
            r -= 1
    return ["IMPOSSIBLE"]


n, x = map(int, input().split())
a = [(v, i + 1) for i, v in enumerate(map(int, input().split()))]
a.sort()
print(*pareja())
