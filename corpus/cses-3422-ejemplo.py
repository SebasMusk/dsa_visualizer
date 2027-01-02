"""---
titulo: Una tercera permutación, distinta de las otras dos en todo
problema: https://cses.fi/problemset/task/3422
original: Third Permutation
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  b: lista  # 1d fija list
  c: lista  # 1d entre_si identidad intercambia list
  mal: lista  # 1d crece identidad list mengua
entrada: |
  5
  2 4 1 5 3
  1 3 5 2 4
salida: |
  5 2 3 4 1
---"""
# Se empieza por una cualquiera. Mientras una posición esté mal, se le cambia el número con otra al azar,
# si el nuevo le vale. Hay n - 2 números que le valen, así que casi siempre se arregla a la primera.
import random


def tercera():
    if n == 2:
        return ["IMPOSSIBLE"]
    c = list(range(1, n + 1))
    mal = list(range(n))                    # las que hay que revisar
    while mal:
        i = mal[-1]
        if c[i] != a[i] and c[i] != b[i]:
            mal.pop()
            continue
        j = random.randrange(n)
        if c[j] != a[i] and c[j] != b[i]:
            c[i], c[j] = c[j], c[i]
            mal.append(j)
    return c


random.seed(5)
n = int(input())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
print(*tercera())
