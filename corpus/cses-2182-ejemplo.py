"""---
titulo: Cuántos divisores, cuánto suman y cuánto dan multiplicados
problema: https://cses.fi/problemset/task/2182
original: Divisor Analysis
tema: numeros
nivel: 3
autor: ejemplo
vistas:
entrada: |
  2
  2 2
  3 1
salida: |
  6 28 1728
---"""
# Se va añadiendo un primo cada vez. Si había c divisores que multiplicados dan q, con p^k cada uno sale k
# + 1 veces, y p aparece 1 + 2 + … + k veces por cada uno de los c. En los exponentes se trabaja módulo
# MOD - 1 (Fermat).
MOD = 10**9 + 7
n = int(input())
cuantos = suma = producto = 1
exponente = 1                               # cuántos, pero módulo MOD - 1
for _ in range(n):
    p, k = map(int, input().split())
    cuantos = cuantos * (k + 1) % MOD
    suma = suma * (pow(p, k + 1, MOD) - 1) * pow(p - 1, MOD - 2, MOD) % MOD
    producto = pow(producto, k + 1, MOD) * pow(pow(p, k * (k + 1) // 2, MOD), exponente, MOD) % MOD
    exponente = exponente * (k + 1) % (MOD - 1)
print(cuantos, suma, producto)
