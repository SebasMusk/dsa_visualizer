"""---
titulo: El trozo número k, contando los repetidos
problema: https://cses.fi/problemset/task/2109
original: Substring Order II
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  largo: lista  # 1d crece list
  enlace: lista  # 1d al_padre crece list salta
  veces: lista  # 1d crece cuenta list
  sig: trie  # crea_nodo crece dos_indices list recorre_fila salta2 structs vecinos
  orden: lista  # 1d fija list
  hay: lista  # 1d list
  res: lista  # 1d crece list no_enteros
entrada: |
  abaa
  6
salida: |
  aba
---"""
# En el autómata de sufijos, cada estado sabe cuántas veces sale su trozo, y cuántos hay siguiendo por él.
# Se baja letra a letra: si k no cabe en una rama, se resta lo que tiene y se prueba la siguiente.
def recorre(k):
    res = []
    u = 0
    while k > 0:
        for c in sorted(sig[u]):
            v = sig[u][c]
            if k <= hay[v]:
                res.append(c)
                u = v
                k -= veces[v]               # el trozo que acaba justo aquí
                break
            k -= hay[v]
    return "".join(res)


s = input()
k = int(input())
largo, enlace, veces, sig = [0], [-1], [0], [{}]
ultimo = 0
for c in s:
    nuevo, p = len(sig), ultimo
    largo.append(largo[ultimo] + 1)
    enlace.append(0)
    veces.append(1)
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
            veces.append(0)
            sig.append(dict(sig[q]))
            while p != -1 and sig[p].get(c) == q:
                sig[p][c] = copia
                p = enlace[p]
            enlace[q] = enlace[nuevo] = copia
    ultimo = nuevo
orden = sorted(range(1, len(sig)), key=lambda u: -largo[u])
hay = [0] * len(sig)                        # trozos que se leen pasando por aquí
for u in orden:
    veces[enlace[u]] += veces[u]
for u in orden:
    hay[u] = veces[u] + sum(hay[v] for v in sig[u].values())
print(recorre(k))
