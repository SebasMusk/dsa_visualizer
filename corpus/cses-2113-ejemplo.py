"""---
titulo: Pasar una máscara por una señal: la FFT
problema: https://cses.fi/problemset/task/2113
original: Signal Processing
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a: lista  # list textos
  b: lista  # list textos
  par: lista  # list textos
  impar: lista  # list textos
  res: lista  # list textos
  c: lista  # fija list textos
entrada: |
  3 2
  2 4 1
  3 5
salida: |
  10 26 17 3
---"""
# Con la máscara dada la vuelta es multiplicar dos polinomios. La FFT los evalúa en las raíces de la
# unidad: los coeficientes pares por un lado y los impares por otro, y con esas dos mitades salen todos
# los valores. Se multiplican uno a uno, y se vuelve.
from math import cos, pi, sin


def fft(a, signo):
    n = len(a)
    if n == 1:
        return a
    par, impar = fft(a[::2], signo), fft(a[1::2], signo)
    res = [0] * n
    for k in range(n // 2):
        t = 2 * pi * k / n
        w = complex(cos(t), signo * sin(t)) * impar[k]
        res[k] = par[k] + w
        res[k + n // 2] = par[k] - w
    return res


n, m = map(int, input().split())
a = list(map(int, input().split()))
b = list(map(int, input().split()))[::-1]
tam = 1
while tam < n + m - 1:
    tam *= 2
a = fft(a + [0] * (tam - n), 1)
b = fft(b + [0] * (tam - m), 1)
c = fft([a[i] * b[i] for i in range(tam)], -1)
print(*[round(c[i].real / tam) for i in range(n + m - 1)])
