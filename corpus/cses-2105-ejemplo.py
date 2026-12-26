"""---
titulo: Cuántos trozos distintos tiene: autómata de sufijos
problema: https://cses.fi/problemset/task/2105
original: Distinct Substrings
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  largo: lista  # 1d crece list
  enlace: lista  # 1d crece list salta
  sig: trie  # crea_nodo crece dos_indices list salta2 structs
entrada: |
  abaa
salida: |
  8
---"""
# Cada estado agrupa los trozos que acaban en los mismos sitios. Uno nuevo aporta los que no caben en su
# enlace: largo - largo[enlace]. Sumándolos salen todos los trozos distintos.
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
        else:                               # q mezcla trozos de dos clases: se separan
            copia = len(sig)
            largo.append(largo[p] + 1)
            enlace.append(enlace[q])
            sig.append(dict(sig[q]))
            while p != -1 and sig[p].get(c) == q:
                sig[p][c] = copia
                p = enlace[p]
            enlace[q] = enlace[nuevo] = copia
    ultimo = nuevo
print(sum(largo[v] - largo[enlace[v]] for v in range(1, len(sig))))
