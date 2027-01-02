"""---
titulo: El trozo que más suma dentro de un tramo
problema: https://cses.fi/problemset/task/3226
original: Subarray Sum Queries II
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  st: segmentos  # 2d hijos1 tuple_list
entrada: |
  7 3
  2 -3 4 -1 3 -6 5
  1 7
  2 5
  1 2
salida: |
  6
  6
  2
---"""
# De cada tramo se guardan cuatro cosas: lo que suma, su mejor comienzo, su mejor final y su mejor trozo.
# Al juntar dos, el mejor trozo está en uno, está en el otro, o es el final de uno pegado al comienzo del
# otro.
def junta(a, b):
    suma_a, ini_a, fin_a, mejor_a = a
    suma_b, ini_b, fin_b, mejor_b = b
    return suma_a + suma_b, max(ini_a, suma_a + ini_b), max(fin_b, suma_b + fin_a), max(mejor_a, mejor_b, fin_a + ini_b)


n, q = map(int, input().split())
N = 1
while N < n:
    N *= 2
NADA = (0, 0, 0, 0)                         # (suma, mejor comienzo, mejor final, mejor trozo)
st = [NADA] * (2 * N)
for i, x in enumerate(map(int, input().split())):
    mas = max(0, x)
    st[N + i] = (x, mas, mas, mas)
for p in range(N - 1, 0, -1):
    st[p] = junta(st[2 * p], st[2 * p + 1])
for _ in range(q):
    a, b = map(int, input().split())
    izq = der = NADA                        # el orden importa: lo de la derecha se va poniendo delante
    l, r = a - 1 + N, b + N
    while l < r:
        if l % 2 == 1:
            izq = junta(izq, st[l])
            l += 1
        if r % 2 == 1:
            r -= 1
            der = junta(st[r], der)
        l //= 2
        r //= 2
    print(junta(izq, der)[3])
