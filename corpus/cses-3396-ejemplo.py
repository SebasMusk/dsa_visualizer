"""---
titulo: El siguiente primo
problema: https://cses.fi/problemset/task/3396
original: Next Prime
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  3
  1
  24
  113
salida: |
  2
  29
  127
---"""
# Entre un primo y el siguiente nunca hay mucho hueco: con números de doce cifras, unos cientos. Se
# prueban uno a uno, y para saber si es primo basta con dividir hasta su raíz.
def primo(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


for _ in range(int(input())):
    n = int(input()) + 1
    while not primo(n):
        n += 1
    print(n)
