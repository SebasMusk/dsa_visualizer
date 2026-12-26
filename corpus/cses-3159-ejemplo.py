"""---
titulo: Restar de dos en dos hasta quedarse con un cero
problema: https://cses.fi/problemset/task/3159
original: Replace with Difference
tema: dp
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  ultimo: lista  # 1d list
  uno: lista  # 1d crece set
  grupo: cubetas  # 2d_desigual fila_crece fila_mengua list no_nodos recorre_fila
entrada: |
  5
  4 7 2 3 6
salida: |
  7 6
  1 3
  4 2
  2 2
---"""
# Acaba en 0 si los números se pueden repartir en dos grupos que sumen lo mismo: entonces se resta siempre uno de cada grupo, y las dos sumas bajan a la vez. El reparto es una
# mochila: los bits de un entero enorme dicen a qué sumas se llega, para cada una se apunta con qué número fue la primera vez, y se deshace el camino.
def reparte():
    llega = 1
    for i in range(n):
        nuevas = (llega << x[i]) & ~llega
        bits = bin(nuevas)[:1:-1]           # del revés: el bit s está en la posición s
        s = bits.find("1")
        while 0 <= s <= meta:
            ultimo[s] = i
            s = bits.find("1", s + 1)
        llega |= nuevas
    return sum(x) % 2 == 0 and llega >> meta & 1


n = int(input())
x = list(map(int, input().split()))
meta = sum(x) // 2
ultimo = [-1] * (meta + 1)                  # qué número se puso el último para llegar a esa suma
if not reparte():
    print(-1)
else:
    uno = set()
    s = meta
    while s > 0:
        uno.add(ultimo[s])
        s -= x[ultimo[s]]
    grupo = [[x[i] for i in range(n) if i not in uno], [x[i] for i in uno]]
    for k in range(n - 1):
        g = 1 if grupo[1] else 0            # si uno se acaba, en el otro solo hay ceros
        h = 0 if grupo[0] else 1
        a = grupo[g].pop()
        b = grupo[h].pop()
        print(a, b)
        grupo[g if a >= b else h].append(abs(a - b))
