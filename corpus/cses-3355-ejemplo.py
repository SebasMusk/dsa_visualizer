"""---
titulo: Todo número es suma de cuatro cuadrados
problema: https://cses.fi/problemset/task/3355
original: Sum of Four Squares
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  dos: mapa  # geometria grupos map mapa_listas
entrada: |
  3
  30
  7
  16
salida: |
  1 2 0 5
  1 2 1 1
  0 4 0 0
---"""
# Lagrange asegura que siempre se puede. Se guardan las sumas de dos cuadrados, y se busca una que con
# otra dé n: es lo mismo que encontrar dos que suman x. Si n es múltiplo de 4 apenas hay maneras, pero
# vale la de n / 4 con todo el doble.
def cuatro(n):
    dos = {}
    a = 0
    while a * a <= n:
        b = a
        while a * a + b * b <= n:
            s = a * a + b * b
            dos[s] = (a, b)
            if n - s in dos:
                c, d = dos[n - s]
                return a, b, c, d
            b += 1
        a += 1


for _ in range(int(input())):
    n = int(input())
    por = 1
    while n > 0 and n % 4 == 0:
        n //= 4
        por *= 2
    print(*[x * por for x in cuatro(n)])
