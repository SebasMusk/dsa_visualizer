"""---
titulo: Repartir la comida alrededor de la mesa
problema: https://cses.fi/problemset/task/1189
original: Food Division
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  b: lista  # 1d fija list
  pasa: lista  # 1d crece list ordena
entrada: |
  5
  4 0 1 5 2
  2 3 3 1 3
salida: |
  7
---"""
# Entre cada dos vecinos pasa una cantidad. Decidida una, las demás salen solas: son lo que sobra acumulado, menos lo mismo para todas. Con la mediana es con lo que menos se mueve.
n = int(input())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
pasa = []
sobra = 0
for i in range(n):
    sobra += a[i] - b[i]
    pasa.append(sobra)
pasa.sort()
mediana = pasa[n // 2]
total = 0
for x in pasa:
    total += abs(x - mediana)
print(total)
