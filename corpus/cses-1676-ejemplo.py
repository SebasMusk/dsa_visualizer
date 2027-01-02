"""---
titulo: DSU en una clase
problema: https://cses.fi/problemset/task/1676
original: Road Construction
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  dsu.parent: bosque  # clase:DSU 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
  dsu.size: lista  # clase:DSU 1d cuenta list
entrada: |
  6 5
  1 2
  3 4
  2 1
  4 1
  5 6
salida: |
  5 2
  4 2
  4 2
  3 4
  2 4
---"""
# Cada grupo es un árbol y su raíz lo representa: dos están juntos si suben a la misma raíz. Al buscar, todos los del camino se cuelgan de la raíz (así la próxima vez es
# inmediato), y al unir, el pequeño se cuelga del grande.
class DSU:
    def __init__(self, n):
        self.parent = list(range(n + 1))
        self.size = [1] * (n + 1)

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        return True


n, m = map(int, input().split())
dsu = DSU(n)
grupos, mayor = n, 1
for _ in range(m):
    a, b = map(int, input().split())
    if dsu.union(a, b):
        grupos -= 1
        mayor = max(mayor, dsu.size[dsu.find(a)])
    print(grupos, mayor)
