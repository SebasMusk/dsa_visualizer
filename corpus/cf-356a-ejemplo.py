"""---
titulo: Quién venció a cada caballero
problema: https://codeforces.com/problemset/problem/356/A
original: Knight Tournament
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  sigue: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
  vence: lista  # 1d list
entrada: |
  7 3
  2 4 3
  1 3 1
  1 7 6
salida: |
  6 3 1 3 6 0 6
---"""
# sigue[x] lleva al primero que queda en pie a partir de x, como en un union-find. En cada combate se salta de uno en otro dentro del tramo, y el que cae ya no se vuelve a mirar.
def busca(x):
    while sigue[x] != x:
        sigue[x] = sigue[sigue[x]]
        x = sigue[x]
    return x


n, m = map(int, input().split())
sigue = list(range(n + 2))                  # n + 1: ya no queda nadie
vence = [0] * (n + 1)
for _ in range(m):
    l, r, gana = map(int, input().split())
    x = busca(l)
    while x <= r:
        if x != gana:
            vence[x] = gana
            sigue[x] = x + 1
        x = busca(x + 1)
print(*vence[1:])
