"""---
titulo: Dar la vuelta y sumar: un splay
problema: https://cses.fi/problemset/task/2074
original: Reversals and Sums
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  5 4
  2 1 7 4 3
  2 2 4
  1 2 5
  2 2 3
  2 1 5
salida: |
  12
  7
  17
---"""
# Cada vez que se busca una posición, su nodo sube a la raíz a base de rotaciones, y así lo que se usa
# queda cerca. Con el nodo l-1 en la raíz y el r+1 debajo, todo el trozo [l, r] cuelga de un solo hijo:
# ahí se apunta el giro y se lee la suma.
def junta(t):
    tam[t] = tam[hijo[t][0]] + 1 + tam[hijo[t][1]]
    suma[t] = suma[hijo[t][0]] + valor[t] + suma[hijo[t][1]]


def baja(t):
    if not girar[t]:
        return
    hijo[t].reverse()
    for h in hijo[t]:
        girar[h] = not girar[h]
    girar[t] = False


def rota(x):                                # x sube un piso, y su padre baja
    y = padre[x]
    z = padre[y]
    lado = 1 if hijo[y][1] == x else 0
    otro = hijo[x][1 - lado]
    if z:
        hijo[z][1 if hijo[z][1] == y else 0] = x
    padre[x] = z
    hijo[y][lado] = otro
    padre[otro] = y
    hijo[x][1 - lado] = y
    padre[y] = x
    junta(y)
    junta(x)


def sube(x, hasta):                         # hasta que cuelgue de `hasta`; 0, hasta la raíz
    global raiz
    while padre[x] != hasta:
        y = padre[x]
        z = padre[y]
        if z != hasta:
            rota(y if (hijo[y][1] == x) == (hijo[z][1] == y) else x)
        rota(x)
    if hasta == 0:
        raiz = x


def busca(k):                               # el nodo que está en la posición k, desde 1
    t = raiz
    while True:
        baja(t)
        antes = tam[hijo[t][0]]
        if k == antes + 1:
            return t
        if k <= antes:
            t = hijo[t][0]
        else:
            k -= antes + 1
            t = hijo[t][1]


n, m = map(int, input().split())
valor = [0, 0] + list(map(int, input().split())) + [0]     # con uno de más a cada lado, siempre hay l-1 y r+1
hijo = [[0, 0] for _ in range(n + 3)]
padre, tam, suma = [0] * (n + 3), [0] * (n + 3), [0] * (n + 3)
girar = [False] * (n + 3)
for i in range(1, n + 3):
    padre[i] = i + 1 if i < n + 2 else 0
    hijo[i][0] = i - 1
    junta(i)
raiz = n + 2
for _ in range(m):
    que, l, r = map(int, input().split())
    a, b = busca(l), busca(r + 2)
    sube(a, 0)
    sube(b, a)
    trozo = hijo[b][0]
    if que == 1:
        girar[trozo] = not girar[trozo]
    else:
        print(suma[trozo])
    junta(b)
    junta(a)
