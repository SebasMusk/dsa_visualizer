"""---
titulo: El XOR más grande de un grupo que cambia: trie de bits
problema: https://codeforces.com/problemset/problem/706/D
original: Vasiliy's Multiset
tema: bits
nivel: 3
autor: ejemplo
vistas:
  pide: rejilla  # 2d fija list
  hijo: trie  # 2d crea_nodo crece dos_indices list parejas salta2
  cuantos: lista  # 1d crece cuenta list
entrada: |
  6
  + 9
  + 6
  ? 3
  - 9
  ? 3
  ? 12
salida: |
  10
  5
  12
---"""
# Cada número baja por el trie según sus bits, y cada nodo cuenta cuántos números pasan por él. Para que
# el XOR salga grande se va, siempre que quede alguien, por el bit contrario.
def cambia(x, suma):
    u = 0
    for b in range(bits - 1, -1, -1):
        i = x >> b & 1
        if hijo[u][i] == 0:
            hijo[u][i] = len(hijo)
            hijo.append([0, 0])
            cuantos.append(0)
        u = hijo[u][i]
        cuantos[u] += suma


def mayor(x):
    u = res = 0
    for b in range(bits - 1, -1, -1):
        i = x >> b & 1
        otro = hijo[u][1 - i]
        if otro and cuantos[otro] > 0:
            res += 1 << b
            u = otro
        else:
            u = hijo[u][i]
    return res


pide = [input().split() for _ in range(int(input()))]
bits = max(1, max(int(x).bit_length() for que, x in pide))     # los del número más grande
hijo, cuantos = [[0, 0]], [0]
cambia(0, 1)                                # el 0 está siempre
for que, x in pide:
    if que == "+":
        cambia(int(x), 1)
    elif que == "-":
        cambia(int(x), -1)
    else:
        print(mayor(int(x)))
