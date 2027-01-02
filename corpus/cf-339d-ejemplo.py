"""---
titulo: Un torneo de OR y XOR que cambia
problema: https://codeforces.com/problemset/problem/339/D
original: Xenia and Bit Operations
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  arbol: segmentos  # 1d hijos1 list
entrada: |
  3 3
  1 6 3 5 2 4 0 7
  1 4
  6 1
  3 3
salida: |
  1
  5
  5
---"""
# Los números son las hojas, y cada piso los junta de dos en dos, con OR o con XOR por turnos. Al cambiar
# una hoja solo hay que rehacer lo que tiene encima.
def junta(v, con_or):
    a, b = arbol[2 * v], arbol[2 * v + 1]
    arbol[v] = a | b if con_or else a ^ b


n, m = map(int, input().split())
hojas = 1 << n
arbol = [0] * hojas + list(map(int, input().split()))
con_or = True
piso = hojas // 2
while piso >= 1:
    for v in range(piso, 2 * piso):
        junta(v, con_or)
    con_or = not con_or
    piso //= 2
for _ in range(m):
    p, b = map(int, input().split())
    v = hojas + p - 1
    arbol[v] = b
    con_or = True
    while v > 1:
        v //= 2
        junta(v, con_or)
        con_or = not con_or
    print(arbol[1])
