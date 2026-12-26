"""---
titulo: Quiénes pueden ir al zoo: grupos y mochila
problema: https://cses.fi/problemset/task/1706
original: School Excursion
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  hay: lista  # 1d cuenta list
  puede: lista  # 1d list no_enteros
entrada: |
  7 4
  1 2
  2 3
  5 6
  1 3
salida: |
  1111111
---"""
# Los que tienen que ir juntos forman grupos: DSU. Después, qué cantidades salen sumando grupos: una
# mochila. Si hay muchos del mismo tamaño se juntan de dos en dos, y así quedan pocos.
def raiz(u):
    while padre[u] != u:
        padre[u] = padre[padre[u]]
        u = padre[u]
    return u


n, m = map(int, input().split())
padre = list(range(n + 1))
for _ in range(m):
    a, b = map(int, input().split())
    padre[raiz(a)] = raiz(b)
tam, hay = [0] * (n + 1), [0] * (n + 1)     # hay[t]: cuántos grupos de t
for u in range(1, n + 1):
    tam[raiz(u)] += 1
for t in tam:
    if t > 0:
        hay[t] += 1
puede = [False] * (n + 1)
puede[0] = True
for t in range(1, n + 1):
    while hay[t] > 2:                       # dos de t valen por uno de 2t
        hay[t] -= 2
        hay[2 * t] += 1
    for _ in range(hay[t]):
        for s in range(n, t - 1, -1):
            if puede[s - t]:
                puede[s] = True
print("".join("1" if x else "0" for x in puede[1:]))
