"""---
titulo: Multiplicar polinomios: NTT
problema: https://cses.fi/problemset/task/2111
original: Apples and Bananas
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d cuenta entre_si intercambia list
  b: lista  # 1d cuenta entre_si intercambia list
entrada: |
  3 4 3
  3 1 2 1
  2 3 3
salida: |
  0 2 5 3 2
---"""
# Se evalúan los dos polinomios en las raíces de 1, se multiplican valor a valor y se vuelve atrás. Es la
# FFT con enteros: módulo 998244353, donde 3 tiene potencias que hacen de raíces de 1.
MOD = 998244353


def ntt(a, atras):
    n = len(a)
    j = 0
    for i in range(1, n):                   # cada uno, a la posición de sus bits al revés
        bit = n // 2
        while j & bit:
            j ^= bit
            bit //= 2
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    largo = 2
    while largo <= n:
        w = pow(3, (MOD - 1) // largo, MOD)
        if atras:
            w = pow(w, MOD - 2, MOD)
        for i in range(0, n, largo):
            p = 1
            for k in range(i, i + largo // 2):
                u, v = a[k], a[k + largo // 2] * p % MOD
                a[k] = (u + v) % MOD
                a[k + largo // 2] = (u - v) % MOD
                p = p * w % MOD
        largo *= 2
    if atras:
        inv = pow(n, MOD - 2, MOD)
        for i in range(n):
            a[i] = a[i] * inv % MOD


k, n, m = map(int, input().split())
tam = 1
while tam <= 2 * k:
    tam *= 2
a, b = [0] * tam, [0] * tam                 # a[w]: cuántas manzanas pesan w
for x in map(int, input().split()):
    a[x] += 1
for x in map(int, input().split()):
    b[x] += 1
ntt(a, False)
ntt(b, False)
for i in range(tam):
    a[i] = a[i] * b[i] % MOD
ntt(a, True)
print(*a[2:2 * k + 1])
