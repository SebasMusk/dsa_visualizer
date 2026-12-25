"""---
titulo: Bloques de raíz de n
problema: https://cses.fi/problemset/task/1648
original: Dynamic Range Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  bloque: lista  # 1d cuenta list
entrada: |
  9 3
  3 2 4 5 1 1 5 3 7
  2 2 8
  1 5 6
  2 2 8
salida: |
  21
  26
---"""
# La lista se parte en bloques de unos √n. Una consulta suma bloques enteros y, en los bordes, casilla a casilla.
n, q = map(int, input().split())
a = list(map(int, input().split()))
B = max(1, int(n ** 0.5))
bloque = [0] * (n // B + 1)
for i in range(n):
    bloque[i // B] += a[i]
for _ in range(q):
    orden, x, y = map(int, input().split())
    if orden == 1:                      # la posición x pasa a valer y
        bloque[(x - 1) // B] += y - a[x - 1]
        a[x - 1] = y
    else:                               # suma de x a y
        i, total = x - 1, 0
        while i < y:
            if i % B == 0 and i + B <= y:
                total += bloque[i // B]
                i += B
            else:
                total += a[i]
                i += 1
        print(total)
