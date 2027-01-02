"""---
titulo: Tres que sumen x
problema: https://cses.fi/problemset/task/1641
original: Sum of Three Values
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 2d dos_indices ordena parejas tuple_list
entrada: |
  6 15
  2 7 5 1 8 4
salida: |
  1 3 5
---"""
# Se fija el primero, y los otros dos se buscan con dos punteros en la lista ordenada.
def tres():
    for i in range(n):
        l, r = i + 1, n - 1
        while l < r:
            suma = a[i][0] + a[l][0] + a[r][0]
            if suma == x:
                return a[i][1], a[l][1], a[r][1]
            if suma < x:
                l += 1
            else:
                r -= 1
    return ["IMPOSSIBLE"]


n, x = map(int, input().split())
a = [(v, i + 1) for i, v in enumerate(map(int, input().split()))]      # valor y posición original
a.sort()
print(*tres())
