"""---
titulo: Inserción
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d list ordena_a_mano
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
---"""
# Como al colocar cartas: cada una se desliza a la izquierda hasta su sitio.
n = int(input())
a = list(map(int, input().split()))
for i in range(1, n):
    carta, j = a[i], i
    while j > 0 and a[j - 1] > carta:
        a[j] = a[j - 1]
        j -= 1
    a[j] = carta
print(*a)
