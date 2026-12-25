"""---
titulo: Dos grupos que suman lo mismo
problema: https://cses.fi/problemset/task/1092
original: Two Sets
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  uno: lista  # 1d crece list
  dos: lista  # 1d crece list
entrada: |
  7
salida: |
  YES
  3
  7 6 1
  4
  5 4 3 2
---"""
# Del más grande al más pequeño, cada número va al primer grupo si aún cabe.
n = int(input())
total = n * (n + 1) // 2
if total % 2 == 1:
    print("NO")
else:
    falta = total // 2
    uno, dos = [], []
    for x in range(n, 0, -1):
        if x <= falta:
            uno.append(x)
            falta -= x
        else:
            dos.append(x)
    print("YES")
    print(len(uno))
    print(*uno)
    print(len(dos))
    print(*dos)
