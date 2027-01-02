"""---
titulo: Cuántos palíndromos distintos hay: el árbol de palíndromos
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  largo: lista  # 1d crece list
  enlace: bosque  # 1d crece leida list padres salta
  sig: trie  # crea_nodo crece dos_indices list salta2 structs
entrada: |
  abaabb
salida: |
  6
---"""
# Un nodo por palíndromo, y una arista con la letra que se le pone a cada lado. Al leer una letra, el
# palíndromo más largo que acaba en ella sale de alargar uno que acababa justo antes: se prueban por el
# enlace, del más largo al más corto.
def cabe(p, i):                             # del palíndromo p al más largo que tenga a los dos lados la letra i
    while i - largo[p] - 1 < 0 or s[i - largo[p] - 1] != s[i]:
        p = enlace[p]
    return p


s = input()
largo = [-1, 0]                             # el 0: el de largo -1, del que salen los impares. El 1: el vacío
enlace = [0, 0]
sig = [{}, {}]
ultimo = 1
for i in range(len(s)):
    p = cabe(ultimo, i)
    if s[i] not in sig[p]:
        largo.append(largo[p] + 2)
        enlace.append(1 if p == 0 else sig[cabe(enlace[p], i)][s[i]])
        sig.append({})
        sig[p][s[i]] = len(sig) - 1
    ultimo = sig[p][s[i]]
print(len(largo) - 2)
