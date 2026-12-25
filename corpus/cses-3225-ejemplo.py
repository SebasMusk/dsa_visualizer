"""---
titulo: Qué cadena tiene este orden de sufijos
problema: https://cses.fi/problemset/task/3225
original: Inverse Suffix Array
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  orden: lista  # 1d fija list
  sitio: lista  # 1d list
  res: lista  # 1d list no_enteros
entrada: |
  6
  6 4 1 5 2 3
salida: |
  abcaba
---"""
# Se ponen las letras en el orden de los sufijos, repitiendo la misma mientras se pueda. Dos seguidos pueden empezar por la misma letra
# si lo que queda al quitársela también está en orden.
n = int(input())
orden = [int(x) - 1 for x in input().split()]
sitio = [0] * n + [-1]                          # el sufijo vacío va antes que todos
for i, x in enumerate(orden):
    sitio[x] = i
letra = 0
res = [""] * n
for i, x in enumerate(orden):
    if i > 0 and sitio[orden[i - 1] + 1] > sitio[x + 1]:
        letra += 1
    if letra == 26:
        print(-1)
        break
    res[x] = chr(ord("a") + letra)
else:
    print("".join(res))
