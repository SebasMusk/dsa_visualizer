"""---
titulo: Quitar el k-ésimo
problema: https://cses.fi/problemset/task/1749
original: List Removals
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: fenwick  # 1d fija list lowbit1
  bit: fenwick  # 1d list lowbit1
entrada: |
  6
  2 6 1 4 2 9
  3 1 3 1 1 1
salida: |
  1 2 2 6 4 9
---"""
# Un Fenwick cuenta cuántos quedan. Bajando por potencias de 2 se encuentra el k-ésimo sin búsqueda
# binaria.
n = int(input())
a = [0] + list(map(int, input().split()))
bit = [i & -i for i in range(n + 1)]        # al principio están todos
for k in map(int, input().split()):
    pos = 0
    salto = 1 << n.bit_length() - 1
    while salto > 0:
        if pos + salto <= n and bit[pos + salto] < k:
            pos += salto
            k -= bit[pos]
        salto //= 2
    pos += 1
    print(a[pos], end=" ")
    while pos <= n:
        bit[pos] -= 1
        pos += pos & -pos
print()
