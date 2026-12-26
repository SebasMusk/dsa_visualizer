"""---
titulo: Descubrir una permutación comparando
problema: https://cses.fi/problemset/task/3139
original: Hidden Permutation
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  orden: lista  # 1d crece list
  a: lista  # 1d list
juez: |
  n, *a = map(int, entrada.split())
  print(n)
  for _ in range(10001):
      que, *x = input().split()
      x = list(map(int, x))
      if que == "!":
          assert x == a, "la permutación no es esa"
          break
      assert que == "?" and len(x) == 2 and 1 <= min(x) and max(x) <= n, "se pregunta con ? y dos posiciones"
      print("YES" if a[x[0] - 1] < a[x[1] - 1] else "NO")
  else:
      assert False, "más de 10000 preguntas"
entrada: |
  6
  4 1 6 3 5 2
salida: |
  ? 1 2
  ? 1 3
  ? 1 4
  ? 2 4
  ? 1 5
  ? 3 5
  ? 1 6
  ? 4 6
  ? 2 6
  ! 4 1 6 3 5 2
---"""
# Cada respuesta dice cuál de dos números es menor, y eso es lo único que necesita una ordenación. Cada
# posición se mete en su sitio entre las que ya están en orden, y el sitio se busca por mitades: como
# mucho 10 preguntas por número, menos de 10000 en total.
def menor(i, j):
    print("?", i, j, flush=True)
    return input() == "YES"


n = int(input())
orden = []                                  # posiciones: primero la del número más pequeño
for i in range(1, n + 1):
    lo, hi = 0, len(orden)
    while lo < hi:
        m = (lo + hi) // 2
        if menor(orden[m], i):
            lo = m + 1
        else:
            hi = m
    orden.insert(lo, i)
a = [0] * (n + 1)
for k in range(n):
    a[orden[k]] = k + 1
print("!", *a[1:], flush=True)
