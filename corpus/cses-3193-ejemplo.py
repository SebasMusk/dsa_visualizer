"""---
titulo: Subconjuntos cuyo producto es un cuadrado
problema: https://cses.fi/problemset/task/3193
original: Square Subsets
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  base: mapa  # grupos map mapa_listas
  s: lista  # 1d set
entrada: |
  6
  6 10 15 4 14 21
salida: |
  8
---"""
# Un cuadrado tiene todos los exponentes pares: de cada número importan los primos que lleva un número
# impar de veces, y al multiplicar se hace el XOR de esos conjuntos. Con eliminación de Gauss se quedan
# los que hacen falta, y cada uno de los demás dobla las maneras.
def impares(x):                             # los primos que lleva un número impar de veces
    s = set()
    p = 2
    while p * p <= x:
        while x % p == 0:
            s ^= {p}
            x //= p
        p += 1
    if x > 1:
        s ^= {x}
    return s


n = int(input())
base = {}                                   # cada uno, por su primo más grande
maneras = 1
for x in map(int, input().split()):
    s = impares(x)
    while s and max(s) in base:
        s ^= base[max(s)]
    if s:
        base[max(s)] = s
    else:
        maneras = maneras * 2 % (10**9 + 7)
print(maneras)
