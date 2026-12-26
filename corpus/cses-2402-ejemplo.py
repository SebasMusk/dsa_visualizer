"""---
titulo: Ordenar con dos pilas
problema: https://cses.fi/problemset/task/2402
original: Two Stacks Sorting
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d fija list
  debajo: lista  # 1d fija list
  distinto: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  nuevo.arriba: lista  # clase:Bloque 1d list
  nuevo.abajo: lista  # clase:Bloque 1d list
  bloques: tabla  # crece mengua solo_el_final structs
  b.arriba: lista  # clase:Bloque 1d list
  b.abajo: lista  # clase:Bloque 1d list
entrada: |
  6
  3 4 1 6 2 5
salida: |
  IMPOSSIBLE
---"""
# Dos números no pueden ir en la misma pila si el pequeño entra antes y sigue dentro cuando llega el
# grande. Los que están relacionados forman bloques: dos pilas que se pueden cambiar de lado. El nuevo
# junta todos los bloques en los que hay alguno menor que él; los menores tienen que quedar en el mismo
# lado, y él en el otro.
from collections import deque


class Bloque:
    def __init__(self):
        self.arriba = [0, 0]                # lo de encima y lo del fondo de cada pila; 0 si está vacía
        self.abajo = [0, 0]


def reparte():
    sale = 1                                # el siguiente que tiene que salir
    for v in x:
        nuevo = Bloque()                    # en la pila 0, los menores que v
        while bloques:
            b = bloques[-1]
            en0, en1 = 0 < b.arriba[0] < v, 0 < b.arriba[1] < v
            if not en0 and not en1:
                break
            if en0 and en1:
                return False
            if en1:
                b.arriba.reverse()
                b.abajo.reverse()
            distinto[v].append(b.arriba[0])
            distinto[b.arriba[0]].append(v)
            bloques.pop()
            for k in (0, 1):                # el de encima, sobre este
                if b.arriba[k] == 0:
                    continue
                if nuevo.arriba[k]:
                    debajo[nuevo.abajo[k]] = b.arriba[k]
                else:
                    nuevo.arriba[k] = b.arriba[k]
                nuevo.abajo[k] = b.abajo[k]
        debajo[v] = nuevo.arriba[1]
        if nuevo.arriba[1] == 0:
            nuevo.abajo[1] = v
        nuevo.arriba[1] = v
        bloques.append(nuevo)
        while bloques and sale in bloques[-1].arriba:       # salen los que se pueda
            b = bloques[-1]
            b.arriba[b.arriba.index(sale)] = debajo[sale]
            sale += 1
            if b.arriba == [0, 0]:
                bloques.pop()
    return True


n = int(input())
x = list(map(int, input().split()))
debajo = [0] * (n + 1)
distinto = [[] for _ in range(n + 1)]       # los que no pueden estar en la misma pila
bloques = []
if not reparte():
    print("IMPOSSIBLE")
else:
    pila = [0] * (n + 1)
    for i in range(1, n + 1):
        if pila[i]:
            continue
        pila[i] = 1
        q = deque([i])
        while q:
            u = q.popleft()
            for v in distinto[u]:
                if pila[v] == 0:
                    pila[v] = 3 - pila[u]
                    q.append(v)
    print(*[pila[v] for v in x])
