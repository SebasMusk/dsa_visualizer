"""---
titulo: Distancias entre unos: multiplicar polinomios con una NTT
problema: https://cses.fi/problemset/task/2112
original: One Bit Positions
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  a: lista  # 1d entre_si intercambia list
  b: lista  # 1d entre_si intercambia list
entrada: |
  1101
salida: |
  1 1 1
---"""
# Si se multiplica el polinomio de los unos por el mismo dado la vuelta, en el grado n - 1 + k se juntan
# las parejas que están a distancia k. La NTT es una FFT con enteros módulo un primo: evalúa los dos en
# las raíces de la unidad, se multiplica punto a punto y se deshace.
MOD, G = 998244353, 3


def ntt(a, alreves):
    n = len(a)
    j = 0
    for i in range(1, n):                   # cada uno, al sitio que tienen sus bits dados la vuelta
        bit = n // 2
        while j & bit:
            j -= bit
            bit //= 2
        j += bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    largo = 2
    while largo <= n:
        raiz = pow(G, (MOD - 1) // largo, MOD)
        if alreves:
            raiz = pow(raiz, MOD - 2, MOD)
        for i in range(0, n, largo):
            w = 1
            for k in range(i, i + largo // 2):
                x, y = a[k], a[k + largo // 2] * w % MOD
                a[k] = (x + y) % MOD
                a[k + largo // 2] = (x - y) % MOD
                w = w * raiz % MOD
        largo *= 2
    if alreves:
        inverso = pow(n, MOD - 2, MOD)
        for i in range(n):
            a[i] = a[i] * inverso % MOD


s = input()
n = len(s)
tam = 1
while tam < 2 * n:
    tam *= 2
a, b = [0] * tam, [0] * tam
for i in range(n):
    a[i] = int(s[i])
    b[n - 1 - i] = int(s[i])
ntt(a, False)
ntt(b, False)
for i in range(tam):
    a[i] = a[i] * b[i] % MOD
ntt(a, True)
print(*a[n:2 * n - 1])
