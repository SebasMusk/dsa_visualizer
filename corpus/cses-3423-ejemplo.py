"""---
titulo: Dos permutaciones que suman primos
problema: https://cses.fi/problemset/task/3423
original: Permutation Prime Sums
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  b: lista  # 1d list
entrada: |
  8
salida: |
  1 2 3 4 5 6 7 8
  2 1 8 7 6 5 4 3
---"""
# Entre n y 2n siempre hay un primo p (Bertrand). Los números de p - n a n se emparejan entre sí para que
# sumen p: el primero con el último, el segundo con el penúltimo… Quedan los de antes, y se repite con
# ellos.
def primo(x):
    d = 2
    while d * d <= x:
        if x % d == 0:
            return False
        d += 1
    return x > 1


n = int(input())
b = [0] * (n + 1)
hasta = n
while hasta > 0:
    p = hasta + 1
    while not primo(p):
        p += 1
    for i in range(p - hasta, hasta + 1):
        b[i] = p - i
    hasta = p - hasta - 1
print(*range(1, n + 1))
print(*b[1:])
