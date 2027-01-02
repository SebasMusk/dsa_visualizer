"""---
titulo: Qué cantidades se pueden pagar
problema: https://cses.fi/problemset/task/1745
original: Money Sums
tema: dp
nivel: 2
autor: ejemplo
vistas:
  monedas: lista  # 1d fija list
  llega: lista  # 1d list no_enteros
  sumas: lista  # 1d fija identidad list
entrada: |
  4
  4 2 5 2
salida: |
  9
  2 4 5 6 7 8 9 11 13
---"""
# Con cada moneda se puede llegar a todo lo de antes, y a todo lo de antes más ella.
n = int(input())
monedas = list(map(int, input().split()))
total = sum(monedas)
llega = [False] * (total + 1)
llega[0] = True
for x in monedas:
    for s in range(total, x - 1, -1):       # hacia atrás, para no usar la misma moneda dos veces
        if llega[s - x]:
            llega[s] = True
sumas = [s for s in range(1, total + 1) if llega[s]]
print(len(sumas))
print(*sumas)
