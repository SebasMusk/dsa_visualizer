"""---
titulo: ¿Puede estar esta arista en un árbol mínimo?
problema: https://cses.fi/problemset/task/3407
original: MST Edge Check
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas crece dos_indices ordena tuple_list
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
  puede: lista  # 1d list no_enteros
entrada: |
  4 5
  1 2 1
  2 3 2
  1 3 2
  3 4 3
  1 4 4
salida: |
  YES
  YES
  YES
  YES
  NO
---"""
# Kruskal las pone por peso. Una arista puede entrar si, puestas todas las más baratas, sus extremos
# siguen separados. Así que las del mismo peso se miran primero todas, y se unen después.
def raiz(u):
    while padre[u] != u:
        padre[u] = padre[padre[u]]
        u = padre[u]
    return u


n, m = map(int, input().split())
aristas = []                                # (peso, a, b, número)
for num in range(m):
    a, b, w = map(int, input().split())
    aristas.append((w, a, b, num))
aristas.sort()
padre = list(range(n + 1))
puede = [False] * m
i = 0
while i < m:
    j = i
    while j < m and aristas[j][0] == aristas[i][0]:        # de i a j, todas pesan lo mismo
        j += 1
    for w, a, b, num in aristas[i:j]:
        puede[num] = raiz(a) != raiz(b)
    for w, a, b, num in aristas[i:j]:
        padre[raiz(a)] = raiz(b)
    i = j
for x in puede:
    print("YES" if x else "NO")
