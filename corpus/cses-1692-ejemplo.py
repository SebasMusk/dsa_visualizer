"""---
titulo: Una clave que contiene todas: De Bruijn
problema: https://cses.fi/problemset/task/1692
original: De Bruijn Sequence
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  usadas: lista  # crece set textos
  bits: lista  # 1d crece list no_enteros
entrada: |
  3
salida: |
  0011101000
---"""
# Cada nodo son los n - 1 últimos bits y cada arista añade uno. Un circuito de Euler pasa por todas las claves una vez.
import sys

sys.setrecursionlimit(10**6)
n = int(input())
usadas = set()
bits = []


def dfs(nodo):
    for b in "01":
        clave = nodo + b
        if clave not in usadas:
            usadas.add(clave)
            dfs(clave[1:])
            bits.append(b)


dfs("0" * (n - 1))
print("".join(bits) + "0" * (n - 1))
