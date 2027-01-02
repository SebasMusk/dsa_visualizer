"""---
titulo: Algoritmo de Mo
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d fija list
  consultas: lista  # 2d crece ordena tuple_list
  veces: mapa  # map mapa
  respuesta: lista  # 1d list
entrada: |
  8 4
  3 2 3 1 2 5 3 1
  1 3
  5 8
  2 6
  4 7
salida: |
  2
  4
  4
  4
---"""
# Las consultas se ordenan para que los dos punteros se muevan poco: por bloques de l y, dentro, por r.
def mete(x):
    veces[x] = veces.get(x, 0) + 1


def saca(x):
    veces[x] -= 1
    if veces[x] == 0:
        del veces[x]


n, q = map(int, input().split())
a = list(map(int, input().split()))
B = max(1, int(n ** 0.5))
consultas = []
for i in range(q):
    l, r = map(int, input().split())
    consultas.append((l - 1, r, i))         # [l, r)
consultas.sort(key=lambda c: (c[0] // B, c[1]))
veces = {}
respuesta = [0] * q
l = r = 0
for ql, qr, i in consultas:
    while r < qr:
        mete(a[r])
        r += 1
    while l > ql:
        l -= 1
        mete(a[l])
    while r > qr:
        r -= 1
        saca(a[r])
    while l < ql:
        saca(a[l])
        l += 1
    respuesta[i] = len(veces)
print(*respuesta, sep="\n")
