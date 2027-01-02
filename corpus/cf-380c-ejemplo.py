"""---
titulo: Paréntesis que casan en cada tramo
problema: https://codeforces.com/problemset/problem/380/C
original: Sereja and Brackets
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  t: segmentos  # 2d hijos1 tuple_list
entrada: |
  ())(()()
  3
  1 8
  2 5
  4 7
salida: |
  6
  0
  2
---"""
# De cada tramo basta con tres números: cuántas parejas hay hechas, cuántos ( quedan sin cerrar y cuántos
# ) sin abrir. Al juntar dos tramos, los que se quedaron abiertos en el primero casan con los que sobran
# en el segundo.
def junta(a, b):
    casan = min(a[1], b[2])
    return a[0] + b[0] + casan, a[1] + b[1] - casan, a[2] + b[2] - casan


s = input()
n = 1
while n < len(s):
    n *= 2
NADA = (0, 0, 0)                            # (parejas, abiertos, sueltos)
t = [NADA] * (2 * n)
for i, c in enumerate(s):
    t[n + i] = (0, 1, 0) if c == "(" else (0, 0, 1)
for v in range(n - 1, 0, -1):
    t[v] = junta(t[2 * v], t[2 * v + 1])
for _ in range(int(input())):
    l, r = map(int, input().split())
    l, r = l + n - 1, r + n
    izq = der = NADA                        # el orden importa: lo de la izquierda, por la izquierda
    while l < r:
        if l % 2 == 1:
            izq = junta(izq, t[l])
            l += 1
        if r % 2 == 1:
            r -= 1
            der = junta(t[r], der)
        l //= 2
        r //= 2
    print(2 * junta(izq, der)[0])
