"""---
titulo: Trie con diccionarios
tema: cadenas
nivel: 1
autor: ejemplo
vistas:
  palabra: texto  # str texto
entrada: |
  casa caso sol sala
salida: |
  12
---"""
trie = {}
for palabra in input().split():
    nodo = trie
    for letra in palabra:
        nodo = nodo.setdefault(letra, {})
    nodo["$"] = True


def cuenta(nodo):
    return sum(cuenta(h) for k, h in nodo.items() if k != "$") + 1


print(cuenta(trie))
