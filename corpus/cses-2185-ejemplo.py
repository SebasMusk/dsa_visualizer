"""---
titulo: Múltiplos de algún primo: inclusión-exclusión
problema: https://cses.fi/problemset/task/2185
original: Prime Multiples
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  primo: lista  # 1d fija list
entrada: |
  20 3
  2 5 3
salida: |
  14
---"""
# Se suman los múltiplos de cada primo, se restan los de cada pareja (contados dos veces), se suman los de
# cada trío…
n, k = map(int, input().split())
primo = list(map(int, input().split()))
total = 0
for grupo in range(1, 1 << k):
    quedan, cuantos = n, 0                  # quedan: n / (el producto de los del grupo)
    for i in range(k):
        if grupo >> i & 1:
            quedan //= primo[i]
            cuantos += 1
    if cuantos % 2 == 1:
        total += quedan
    else:
        total -= quedan
print(total)
