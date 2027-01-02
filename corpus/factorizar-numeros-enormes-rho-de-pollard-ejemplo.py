"""---
titulo: Factorizar números enormes: rho de Pollard
tema: numeros
nivel: 3
autor: ejemplo
vistas:
entrada: |
  8051
salida: |
  83 97
---"""
# En la sucesión x → x² + c los restos módulo un factor de n empiezan a repetirse enseguida. La liebre y la tortuga dan con dos que coinciden, y el mcd de su diferencia con n saca el
# factor. Para saber cuándo parar, Miller-Rabin.
from math import gcd

def es_primo(n):
    if n < 4:
        return n > 1
    s, d = 0, n - 1
    while d % 2 == 0:
        s, d = s + 1, d // 2
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if a % n == 0 or x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def un_factor(n):
    if n % 2 == 0:
        return 2
    c = 0
    while True:
        c += 1                                  # si con uno no sale, con el siguiente
        tortuga = liebre = 2
        d = 1
        while d == 1:
            tortuga = (tortuga * tortuga + c) % n
            liebre = (liebre * liebre + c) % n
            liebre = (liebre * liebre + c) % n
            d = gcd(tortuga - liebre, n)
        if d < n:
            return d

def factores(n):
    if n == 1:
        return []
    if es_primo(n):
        return [n]
    d = un_factor(n)
    return factores(d) + factores(n // d)

n = int(input())
print(*sorted(factores(n)))
