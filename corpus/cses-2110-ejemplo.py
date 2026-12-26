"""---
titulo: Cuántos trozos distintos hay de cada largo
problema: https://cses.fi/problemset/task/2110
original: Substring Distribution
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  largo: lista  # 1d crece list
  enlace: lista  # 1d crece list salta
  sig: trie  # crea_nodo crece dos_indices list salta2 structs
  dif: lista  # 1d cuenta list
  res: lista  # 1d crece list
entrada: |
  abaab
salida: |
  2 3 3 2 1
---"""
# Un estado del autómata de sufijos tiene un trozo de cada largo, desde uno más que su enlace hasta el
# suyo. Es sumar 1 en un tramo: se apunta dónde empieza y dónde acaba, y al final se acumula.
s = input()
largo, enlace, sig = [0], [-1], [{}]
ultimo = 0
for c in s:
    nuevo, p = len(sig), ultimo
    largo.append(largo[ultimo] + 1)
    enlace.append(0)
    sig.append({})
    while p != -1 and c not in sig[p]:
        sig[p][c] = nuevo
        p = enlace[p]
    if p != -1:
        q = sig[p][c]
        if largo[q] == largo[p] + 1:
            enlace[nuevo] = q
        else:
            copia = len(sig)
            largo.append(largo[p] + 1)
            enlace.append(enlace[q])
            sig.append(dict(sig[q]))
            while p != -1 and sig[p].get(c) == q:
                sig[p][c] = copia
                p = enlace[p]
            enlace[q] = enlace[nuevo] = copia
    ultimo = nuevo
n = len(s)
dif = [0] * (n + 2)
for u in range(1, len(sig)):
    dif[largo[enlace[u]] + 1] += 1
    dif[largo[u] + 1] -= 1
res = []
hay = 0
for k in range(1, n + 1):
    hay += dif[k]
    res.append(hay)
print(*res)
