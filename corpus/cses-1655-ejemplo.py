"""---
titulo: El XOR más grande de un tramo
problema: https://cses.fi/problemset/task/1655
original: Maximum Xor Subarray
tema: bits
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  hijo: trie  # 2d crea_nodo crece dos_indices list parejas salta2
entrada: |
  4
  5 1 9 26
salida: |
  26
---"""
# Un trie con los bits de las sumas XOR anteriores: para la de ahora se busca, bit a bit, la más distinta.
def mete(x):
    u = 0
    for b in range(bits - 1, -1, -1):
        k = x >> b & 1
        if hijo[u][k] == 0:
            hijo[u][k] = len(hijo)
            hijo.append([0, 0])
        u = hijo[u][k]


def mejor(x):
    u = r = 0
    for b in range(bits - 1, -1, -1):
        k = x >> b & 1
        if hijo[u][1 - k]:                  # por el bit contrario, si se puede
            r |= 1 << b
            u = hijo[u][1 - k]
        else:
            u = hijo[u][k]
    return r


n = int(input())
a = list(map(int, input().split()))
bits = max(a).bit_length()
hijo = [[0, 0]]
mete(0)
pre = total = 0
for x in a:
    pre ^= x
    total = max(total, mejor(pre))
    mete(pre)
print(total)
