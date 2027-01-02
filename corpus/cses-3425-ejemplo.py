"""---
titulo: Dos grupos que suman lo mismo, sin mirar los 2ⁿ
problema: https://cses.fi/problemset/task/3425
original: Same Sum Subsets
tema: completa
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  s: lista  # 2d parejas tuple_list
  con: lista  # 2d parejas tuple_list
  a: lista  # 2d fija parejas tuple_list
  b: lista  # 2d dos_indices fija parejas tuple_list
  dos: lista  # 1d crece list
  suyos: lista  # 1d list
entrada: |
  5
  3 11 5 4 6
salida: |
  2
  5 4
  2
  3 6
---"""
# Hay más grupos que sumas posibles, así que dos tienen que coincidir. Y pasa lo mismo si se parte el
# intervalo de las sumas por la mitad: en una de las dos partes sobran grupos. Cuántos hay hasta una suma
# se cuenta juntando dos mitades ordenadas. Al final se quitan los que estén en los dos.
def todas(desde, hasta):                    # cada suma, con los números que lleva
    s = [(0, 0)]
    for i in range(desde, hasta):
        con = [(suma + x[i], quien | 1 << i) for suma, quien in s]
        s = sorted(s + con)
    return s


def hasta(tope):                            # grupos que no pasan de tope
    total, j = 0, len(b)
    for suma, quien in a:
        while j > 0 and suma + b[j - 1][0] > tope:
            j -= 1
        total += j
    return total


n = int(input())
x = list(map(int, input().split()))
a, b = todas(0, n // 2), todas(n // 2, n)
lo, hi = 0, sum(x)
while lo < hi:
    m = (lo + hi) // 2
    if hasta(m) - hasta(lo - 1) > m - lo + 1:
        hi = m
    else:
        lo = m + 1

dos = []
j = len(b)
for suma, quien in a:
    while j > 0 and suma + b[j - 1][0] > lo:
        j -= 1
    k = j
    while k > 0 and suma + b[k - 1][0] == lo and len(dos) < 2:
        k -= 1
        dos.append(quien | b[k][1])
comun = dos[0] & dos[1]
for grupo in dos:
    suyos = [x[i] for i in range(n) if (grupo ^ comun) >> i & 1]
    print(len(suyos))
    print(*suyos)
