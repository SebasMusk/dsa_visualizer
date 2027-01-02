"""---
titulo: Parejas sin divisores comunes
problema: https://cses.fi/problemset/task/2417
original: Counting Coprime Pairs
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  veces: lista  # 1d cuenta list
  mu: lista  # 1d list
entrada: |
  6
  4 6 15 7 20 9
salida: |
  8
---"""
# Se cuentan todas las parejas de múltiplos de 1, se quitan las de múltiplos de 2, de 3, de 5… y las de 6
# se han quitado dos veces: se devuelven. Ese signo, o el 0 si un primo se repite, es la función de
# Möbius.
n = int(input())
a = list(map(int, input().split()))
mayor = max(a)
veces, mu = [0] * (mayor + 1), [0] * (mayor + 1)
for x in a:
    veces[x] += 1
mu[1] = 1
for i in range(1, mayor + 1):
    if mu[i] != 0:
        for j in range(2 * i, mayor + 1, i):
            mu[j] -= mu[i]
total = 0
for d in range(1, mayor + 1):
    if mu[d] == 0:
        continue
    c = sum(veces[d::d])                    # cuántos son múltiplos de d
    total += mu[d] * c * (c - 1) // 2
print(total)
