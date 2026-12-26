"""---
titulo: Números sin cifras iguales seguidas
problema: https://cses.fi/problemset/task/2220
original: Counting Numbers
tema: dp
nivel: 3
autor: ejemplo
vistas:
  memo: mapa  # map mapa
  n: texto  # str texto
entrada: |
  1 23
salida: |
  21
---"""
# Cifra a cifra. `justo` dice si lo escrito es igual que el principio de n: solo entonces hay un tope.
def cuenta(i, anterior, justo, empezado):
    if i == len(n):
        return 1
    if not justo and empezado and (i, anterior) in memo:
        return memo[i, anterior]
    total = 0
    tope = int(n[i]) if justo else 9
    for c in range(tope + 1):
        if empezado and c == anterior:
            continue
        total += cuenta(i + 1, c, justo and c == tope, empezado or c > 0)
    if not justo and empezado:
        memo[i, anterior] = total
    return total


def hasta(x):                               # de 0 a x
    global n, memo
    if x < 0:
        return 0
    n, memo = str(x), {}
    return cuenta(0, 10, True, False)


a, b = map(int, input().split())
print(hasta(b) - hasta(a - 1))
