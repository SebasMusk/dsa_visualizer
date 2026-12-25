"""---
titulo: La menor suma que no se puede pagar
problema: https://cses.fi/problemset/task/2183
original: Missing Coin Sum
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  monedas: lista  # 1d fija list
entrada: |
  6
  2 9 1 2 7 30
salida: |
  6
---"""
# Si se puede pagar todo hasta `hasta`, una moneda de hasta + 1 o menos lo amplía. Una mayor deja un hueco.
n = int(input())
monedas = sorted(map(int, input().split()))
hasta = 0
for x in monedas:
    if x > hasta + 1:
        break
    hasta += x
print(hasta + 1)
