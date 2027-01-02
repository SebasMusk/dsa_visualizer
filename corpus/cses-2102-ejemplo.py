"""---
titulo: Qué palabras aparecen en el texto
problema: https://cses.fi/problemset/task/2102
original: Finding Patterns
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  texto: texto  # fija str texto
  hijo: trie  # 2d crea_nodo crece dos_indices list salta2
  acaba: lista  # 1d crece list
  enlace: lista  # 1d list
  orden: lista  # 1d cola_a_mano crece list
  visto: lista  # 1d list no_enteros
entrada: |
  abaca
  3
  ac
  bac
  ca
salida: |
  YES
  YES
  YES
---"""
# Aho-Corasick: un trie con las palabras y, en cada nodo, un enlace al final más largo que también está en
# el trie. Se lee el texto una vez, y lo que se marca al pasar se marca también en su enlace.
texto = input()
hijo = [[0] * 26]
acaba = []
for _ in range(int(input())):
    u = 0
    for c in input():
        c = ord(c) - ord("a")
        if hijo[u][c] == 0:
            hijo[u][c] = len(hijo)
            hijo.append([0] * 26)
        u = hijo[u][c]
    acaba.append(u)
enlace = [0] * len(hijo)
orden = [0]
for u in orden:                             # va creciendo mientras se recorre: es la cola del BFS
    for c in range(26):
        v = hijo[u][c]
        e = hijo[enlace[u]][c] if u != 0 else 0
        if v != 0:
            enlace[v] = e
            orden.append(v)
        else:
            hijo[u][c] = e                  # si no hay hijo, se sigue por donde seguiría su enlace
visto = [False] * len(hijo)
u = 0
for c in texto:
    u = hijo[u][ord(c) - ord("a")]
    visto[u] = True
for u in reversed(orden[1:]):
    if visto[u]:
        visto[enlace[u]] = True
for u in acaba:
    print("YES" if visto[u] else "NO")
