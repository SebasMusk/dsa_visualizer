"""---
titulo: La subida o bajada más larga mide k
problema: https://cses.fi/problemset/task/2215
original: Monotone Subsequences
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  res: lista  # 1d list
entrada: |
  3
  8 3
  5 2
  4 4
salida: |
  6 7 8 3 4 5 1 2
  IMPOSSIBLE
  1 2 3 4
---"""
# Se parte en bloques de k que suben, y los bloques bajan: 7 8 9 4 5 6 1 2 3. Una subida cabe en un bloque, y una bajada coge uno de cada. Con más de
# k bloques no se puede: en k² + 1 números siempre hay una subida o una bajada de k + 1 (Erdős y Szekeres).
t = int(input())
for _ in range(t):
    n, k = map(int, input().split())
    if n > k * k:
        print("IMPOSSIBLE")
        continue
    res = []
    fin = n
    while fin > 0:
        desde = max(1, fin - k + 1)
        res += range(desde, fin + 1)
        fin = desde - 1
    print(*res)
