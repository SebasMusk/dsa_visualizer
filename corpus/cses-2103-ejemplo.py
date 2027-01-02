"""---
titulo: Muchos patrones a la vez: Aho-Corasick
problema: https://cses.fi/problemset/task/2103
original: Counting Patterns
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  texto: texto  # fija str texto
  hijo: trie  # crea_nodo crece dos_indices list recorre_fila salta2 structs vecinos
  acaba: lista  # 1d crece list
  enlace: lista  # 1d al_padre list salta
  pasa: lista  # 1d cuenta list
  q: cola  # 1d crece deque mengua
  orden: lista  # 1d crece list
entrada: |
  aybabtu
  3
  bab
  abc
  a
salida: |
  1
  0
  2
---"""
# Un trie con los patrones y, en cada nodo, un enlace al final más largo que también es principio de otro
# patrón. Al leer el texto solo se cuenta por dónde se pasa; luego cada nodo le pasa su cuenta a su
# enlace.
from collections import deque


def avanza(u, c):
    while u != 0 and c not in hijo[u]:
        u = enlace[u]
    return hijo[u].get(c, 0)


texto = input()
hijo = [{}]
acaba = []
for _ in range(int(input())):
    u = 0
    for c in input():
        if c not in hijo[u]:
            hijo[u][c] = len(hijo)
            hijo.append({})
        u = hijo[u][c]
    acaba.append(u)
n = len(hijo)
enlace, pasa, orden = [0] * n, [0] * n, []
q = deque([0])
while q:
    u = q.popleft()
    orden.append(u)
    for c, v in hijo[u].items():
        enlace[v] = avanza(enlace[u], c) if u != 0 else 0
        q.append(v)
u = 0
for c in texto:
    u = avanza(u, c)
    pasa[u] += 1
for u in reversed(orden[1:]):
    pasa[enlace[u]] += pasa[u]
for u in acaba:
    print(pasa[u])
