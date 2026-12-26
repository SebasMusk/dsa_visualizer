"""---
titulo: Todos los xor de un tramo: la transformada de Walsh-Hadamard
problema: https://cses.fi/problemset/task/3233
original: All Subarray Xors
tema: bits
nivel: 3
autor: ejemplo
vistas:
  v: lista  # 1d fija list
  hay: lista  # 1d cuenta list
  res: lista  # 1d crece list
entrada: |
  4
  3 6 3 1
salida: |
  7
  1 2 3 4 5 6 7
---"""
# El xor de un tramo es el de dos prefijos. Para saber qué valores salen de juntar dos prefijos se
# multiplica la lista de los que hay por sí misma, pero con xor en vez de suma: eso lo hace la
# transformada de Walsh, que cambia cada pareja (x, y) por (x + y, x - y).
def walsh(a):
    p = 1
    while p < len(a):
        for i in range(len(a)):
            if i & p:
                continue
            x, y = a[i], a[i + p]
            a[i], a[i + p] = x + y, x - y
        p *= 2


n = int(input())
v = list(map(int, input().split()))
tam = 1 << max(1, max(v).bit_length())      # la primera potencia de dos que pasa de todos
hay = [0] * tam
hay[0] = 1
prefijo = 0
for x in v:
    prefijo ^= x
    hay[prefijo] += 1
walsh(hay)
for i in range(tam):
    hay[i] *= hay[i]
walsh(hay)
res = []
for i in range(tam):
    parejas = hay[i] // tam - (n + 1 if i == 0 else 0)      # con i = 0 no vale cada prefijo consigo mismo
    if parejas:
        res.append(i)
print(len(res))
print(*res)
