"""---
titulo: ¿Es primo? Miller-Rabin
tema: numeros
nivel: 3
autor: ejemplo
vistas:
entrada: |
  3
  561
  97
  1000003
salida: |
  561 NO
  97 YES
  1000003 YES
---"""
# Si n es primo, a^(n-1) = 1, y antes de llegar a 1 al hacer cuadrados solo se puede pasar por -1.
# Con estas bases no falla ningún número de menos de 3·10^9.
def es_primo(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:                   # n - 1 = d · 2^s
        d //= 2
        s += 1
    for a in (2, 3, 5, 7):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

for _ in range(int(input())):
    n = int(input())
    print(n, "YES" if es_primo(n) else "NO")
