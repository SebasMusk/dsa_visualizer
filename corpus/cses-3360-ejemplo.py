"""---
titulo: Cuatro esquinas con la misma letra
problema: https://cses.fi/problemset/task/3360
original: Corner Subgrid Check
tema: completa
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # dos_indices fija list textos
  quien: rejilla  # 2d dos_indices list
  aqui: lista  # 1d crece list
entrada: |
  4 3
  ABCA
  CBBC
  ABCB
  CCAA
salida: |
  NO
  NO
  NO
---"""
# En cada fila se miran las parejas de columnas que tienen la letra. Si una pareja ya había salido en otra
# fila, ahí está el rectángulo. Y no puede tardar mucho en repetirse: solo hay n(n-1)/2 parejas distintas.
def hay(c):
    for i in range(n):
        aqui = []
        for j in range(n):
            if g[i][j] != c:
                continue
            for a in aqui:
                if quien[a][j] == c:
                    return True
                quien[a][j] = c
            aqui.append(j)
    return False


n, k = map(int, input().split())
g = [input() for _ in range(n)]
quien = [["-"] * n for _ in range(n)]       # la última letra que ha tenido esa pareja de columnas
for letra in range(k):
    print("YES" if hay(chr(ord("A") + letra)) else "NO")
