"""---
titulo: El robot que se para al pisar por donde ya pasó
problema: https://cses.fi/problemset/task/1742
original: Robot Path
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  hacia: mapa  # fija grupos map mapa_listas
  vuelta: mapa  # fija map mapa
  t: lista  # 2d crece tuple_list
  esquina: lista  # 2d crece parejas tuple_list
  andado: lista  # 1d crece list
  ev: intervalos  # 2d crece intervalos ordena tuple_list
  alturas: lista  # 1d en_orden list mengua
entrada: |
  6
  U 3
  R 4
  D 2
  L 2
  U 4
  L 1
salida: |
  13
---"""
# Se busca en binario cuántas órdenes puede seguir sin pisar nada dos veces. Para comprobarlo, una línea vertical barre el plano: lleva ordenadas las
# alturas de los tramos horizontales que corta, y en cada tramo vertical mira si alguna cae dentro.
from bisect import bisect_left, insort


def choca(k):                               # ¿se pisan entre sí los k primeros?
    ev = []                                 # x; 0 empieza, 1 vertical, 2 acaba; y de abajo, y de arriba
    for x1, y1, x2, y2 in t[:k]:
        if y1 == y2:
            ev.append((x1, 0, y1, y1))
            ev.append((x2, 2, y1, y1))
        else:
            ev.append((x1, 1, y1, y2))
    ev.sort()
    alturas = []
    columna, tope = None, 0                 # la última vertical, y hasta dónde llegaba
    for x, que, a, b in ev:
        i = bisect_left(alturas, a)
        if que == 0:
            if i < len(alturas) and alturas[i] == a:
                return True
            insort(alturas, a)
        elif que == 2:
            alturas.pop(i)
        else:
            if i < len(alturas) and alturas[i] <= b:
                return True
            if x == columna and a <= tope:
                return True
            columna, tope = x, b
    return False


hacia = {"U": (0, 1), "D": (0, -1), "L": (-1, 0), "R": (1, 0)}
vuelta = {"U": "D", "D": "U", "L": "R", "R": "L"}
t = [(0, 0, 0, 0)]                          # cada tramo, sin el punto de salida, que es del anterior
esquina = [(0, 0)]                          # dónde acaba cada tramo
andado = [0]                                # y cuánto lleva andado al acabarlo
antes = ""
for _ in range(int(input())):
    d, k = input().split()
    k = int(k)
    if vuelta[d] == antes:                  # da media vuelta: ya está pisando lo suyo
        break
    antes = d
    x, y = esquina[-1]
    dx, dy = hacia[d]
    nx, ny = x + k * dx, y + k * dy
    t.append((min(x + dx, nx), min(y + dy, ny), max(x + dx, nx), max(y + dy, ny)))
    esquina.append((nx, ny))
    andado.append(andado[-1] + k)
bien, mal = 1, len(t) + 1
while mal - bien > 1:
    medio = (bien + mal) // 2
    if choca(medio):
        mal = medio
    else:
        bien = medio
if bien == len(t):
    print(andado[-1])
else:                                       # el primero que choca: ¿cuánto anda hasta el choque?
    x1, y1, x2, y2 = t[bien]
    x, y = esquina[bien - 1]
    falta = min(max(a1 - x, x - a2, b1 - y, y - b2) for a1, b1, a2, b2 in t[:bien]
                if a2 >= x1 and x2 >= a1 and b2 >= y1 and y2 >= b1)
    print(andado[bien - 1] + falta)
