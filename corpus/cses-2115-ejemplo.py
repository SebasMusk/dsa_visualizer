"""---
titulo: Cuántos trozos tienen k unos, para todos los k
problema: https://cses.fi/problemset/task/2115
original: Bit Substrings
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  sitios: lista  # 1d cuenta list
  a: lista  # list textos
  b: lista  # list textos
  par: lista  # list textos
  impar: lista  # list textos
  res: lista  # list textos
entrada: |
  10110
salida: |
  2 6 5 2 0 0
---"""
# Se cuenta en cuántos sitios se llevan i unos vistos. Los trozos con k unos van de un sitio con i a otro
# con i + k: son una multiplicación de polinomios, uno de ellos del revés, y se hace con la transformada
# rápida de Fourier. Con k = 0 cada pareja sale dos veces, y además sobra cada sitio consigo mismo.
from math import cos, pi, sin


def fft(a, signo):
    n = len(a)
    if n == 1:
        return a
    par, impar = fft(a[::2], signo), fft(a[1::2], signo)
    res = [0] * n
    for i in range(n // 2):
        t = 2 * pi * i / n
        giro = complex(cos(t), signo * sin(t)) * impar[i]
        res[i] = par[i] + giro
        res[i + n // 2] = par[i] - giro
    return res


s = input()
n = len(s)
sitios = [1] + [0] * n                      # con cuántos unos vistos se está en cada sitio
unos = 0
for c in s:
    unos += c == "1"
    sitios[unos] += 1
tam = 1
while tam < 2 * unos + 2:
    tam *= 2
a, b = [0] * tam, [0] * tam
for i in range(unos + 1):
    a[i] = sitios[i]
    b[unos - i] = sitios[i]
a, b = fft(a, 1), fft(b, 1)
a = fft([a[i] * b[i] for i in range(tam)], -1)
res = [round(a[unos + k].real / tam) if k <= unos else 0 for k in range(n + 1)]
res[0] = (res[0] - n - 1) // 2
print(*res)
