"""---
titulo: La noria: parejas que no pasen de x
problema: https://cses.fi/problemset/task/1090
original: Ferris Wheel
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  pesos: lista  # 1d fija list
entrada: |
  6 10
  7 2 3 9 5 8
salida: |
  4
---"""
# El más pesado va con el más ligero si caben juntos; si no, va solo.
n, x = map(int, input().split())
pesos = sorted(map(int, input().split()))
i, j = 0, n - 1
cabinas = 0
while i <= j:
    if pesos[i] + pesos[j] <= x:
        i += 1
    j -= 1
    cabinas += 1
print(cabinas)
