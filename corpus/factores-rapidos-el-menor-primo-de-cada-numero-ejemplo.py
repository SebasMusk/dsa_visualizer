"""---
titulo: Factores rápidos: el menor primo de cada número
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  menor: lista  # 1d list
entrada: |
  3
  12
  30
  17
salida: |
  12 = 2 2 3
  30 = 2 3 5
  17 = 17
---"""
# La criba apunta en menor[x] el primo más pequeño que divide a x. Para descomponer x basta con ir
# dividiendo por él.
N = 30
menor = [0] * (N + 1)
for p in range(2, N + 1):
    if menor[p] != 0:                       # ya tachado: no es primo
        continue
    for m in range(p, N + 1, p):
        if menor[m] == 0:
            menor[m] = p
for _ in range(int(input())):
    x = int(input())
    print(x, "=", end="")
    while x > 1:
        print("", menor[x], end="")
        x //= menor[x]
    print()
