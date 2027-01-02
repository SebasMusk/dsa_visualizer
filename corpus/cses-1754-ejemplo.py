"""---
titulo: Vaciar dos montones de monedas
problema: https://cses.fi/problemset/task/1754
original: Coin Piles
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  4 5
  3 3
  2 7
  6 2
salida: |
  YES
  YES
  NO
  NO
---"""
# Cada jugada quita 3 entre los dos, así que el total tiene que ser múltiplo de 3. Y si uno tiene más del
# doble que el otro, ni quitándole siempre 2 se acaba con él.
for _ in range(int(input())):
    a, b = map(int, input().split())
    se_puede = (a + b) % 3 == 0 and a <= 2 * b and b <= 2 * a
    print("YES" if se_puede else "NO")
