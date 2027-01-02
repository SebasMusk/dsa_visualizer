"""---
titulo: Dónde aparece cada palabra por primera vez
problema: https://cses.fi/problemset/task/2104
original: Pattern Positions
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  largo: lista  # 1d crece list
  enlace: lista  # 1d crece list salta
  sig: trie  # crea_nodo crece dos_indices list salta2 structs
  primero: lista  # 1d crece list
  x: texto  # str texto
entrada: |
  abaab
  3
  aab
  b
  bb
salida: |
  3
  2
  -1
---"""
# En el autómata de sufijos del texto, cada trozo lleva a un estado. Todos los de un estado acaban en los
# mismos sitios, así que basta guardar el primero; la copia de un estado hereda el del original.
s = input()
largo, enlace, sig = [0], [-1], [{}]
primero = [-1]                              # dónde acaba la primera vez
ultimo = 0
for i, c in enumerate(s):
    nuevo, p = len(sig), ultimo
    largo.append(i + 1)
    enlace.append(0)
    primero.append(i)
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
            primero.append(primero[q])
            sig.append(dict(sig[q]))
            while p != -1 and sig[p].get(c) == q:
                sig[p][c] = copia
                p = enlace[p]
            enlace[q] = enlace[nuevo] = copia
    ultimo = nuevo
for _ in range(int(input())):
    x = input()
    u = 0
    for c in x:
        u = sig[u].get(c, -1)
        if u == -1:
            break
    print(-1 if u == -1 else primero[u] - len(x) + 2)
