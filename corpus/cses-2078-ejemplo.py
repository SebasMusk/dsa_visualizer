"""---
titulo: Subgrafos con todos los grados pares
problema: https://cses.fi/problemset/task/2078
original: Eulerian Subgraphs
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  padre: bosque  # 1d al_padre busca_raiz comprime identidad list raiz_igual salta todos_saltan
entrada: |
  5 6
  1 2
  2 3
  3 1
  3 4
  4 5
  5 3
salida: |
  4
---"""
# En un árbol generador no hay ciclos. Cada arista que sobra se puede poner o no, a gusto, y entonces las del árbol quedan obligadas para que
# todos los grados salgan pares. Así que son 2 elevado a las que sobran.
MOD = 10**9 + 7
n, m = map(int, input().split())
padre = list(range(n + 1))


def raiz(u):
    while padre[u] != u:
        padre[u] = padre[padre[u]]
        u = padre[u]
    return u


sobran = 0
for _ in range(m):
    a, b = map(int, input().split())
    a, b = raiz(a), raiz(b)
    if a == b:
        sobran += 1
    else:
        padre[a] = b
print(pow(2, sobran, MOD))
