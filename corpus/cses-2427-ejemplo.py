"""---
titulo: Llevar las letras de dos en dos hasta dejarlas ordenadas
problema: https://cses.fi/problemset/task/2427
original: Letter Pair Move Game
tema: completa
nivel: 3
autor: ejemplo
vistas:
  tablero: texto  # str texto
  antes: mapa  # map mapa salta
  q: cola  # crece deque mengua textos
  u: texto  # str texto
  camino: lista  # crece list textos
  pasos: lista  # crece list textos
entrada: |
  3
  BA..AB
salida: |
  2
  ..BAAB
  AAB..B
---"""
# Con pocas casillas, un BFS por todos los tableros. Con muchas, se quitan de los lados: dos B seguidas se
# llevan al final, o dos A al principio, y queda uno más corto. Si no hay dos iguales seguidas, otro BFS,
# solo con las diez últimas casillas, las encuentra.
from collections import deque


def cambia(s, i, h):                        # la pareja que empieza en i, a los huecos, que empiezan en h
    s = list(s)
    s[i], s[h] = s[h], s[i]
    s[i + 1], s[h + 1] = s[h + 1], s[i + 1]
    return "".join(s)


def lleva(de, a):
    global tablero
    tablero = cambia(tablero, de, a)
    pasos.append(tablero)


def ordenado(s):
    return "BA" not in s.replace(".", "")


def busca(l, r, vale):                      # mueve solo las casillas de l a r - 1, hasta que estén como se pide
    global tablero
    s = tablero[l:r]
    antes = {s: ""}
    q = deque([s])
    while q:
        u = q.popleft()
        if vale(u):
            break
        h = u.index(".")
        for i in range(r - l - 1):
            if "." in u[i:i + 2]:
                continue
            v = cambia(u, i, h)
            if v not in antes:
                antes[v] = u
                q.append(v)
    else:
        return False                        # no hay manera
    camino = []
    while u != s:
        camino.append(u)
        u = antes[u]
    for v in reversed(camino):
        tablero = tablero[:l] + v + tablero[r:]
        pasos.append(tablero)
    return True


n = int(input())
tablero = input()
pasos = []
l, r = 0, 2 * n                             # lo que queda por ordenar
while r - l > 10:
    s = tablero[l:r]
    c = "B" if s.count("B") >= s.count("A") else "A"
    dos = c + c
    meta, h = r - 2 if c == "B" else l, l + s.index(".")
    if tablero[meta:meta + 2] != dos:       # primero, los huecos a ese lado
        if abs(h - meta) == 1:              # pisan una de las dos: antes se apartan
            lejos = l if c == "B" else r - 2
            lleva(lejos, h)
            h = lejos
        if h != meta:
            lleva(meta, h)
        de = tablero[l:r].find(dos)
        if de >= 0:
            lleva(l + de, meta)
        elif c == "B":                      # van alternadas
            busca(r - 10, r, lambda u: u[8:] == dos)
        else:
            busca(l, l + 10, lambda u: u[:2] == dos)
    if c == "B":
        r -= 2
    else:
        l += 2
if busca(l, r, ordenado):
    print(len(pasos))
    for s in pasos:
        print(s)
else:
    print(-1)
