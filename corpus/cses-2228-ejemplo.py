"""---
titulo: Sucesiones en las que salen todos
problema: https://cses.fi/problemset/task/2228
original: Counting Sequences
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  5 3
salida: |
  150
---"""
# De todas las sucesiones se quitan aquellas en las que falta alguno; las que tienen dos que faltan se han quitado dos veces, se devuelven… Con i que faltan seguro, quedan k - i para
# cada sitio.
MOD = 10**9 + 7
n, k = map(int, input().split())
total = 0
escoger = 1                             # C(k, i)
for i in range(k + 1):
    maneras = escoger * pow(k - i, n, MOD)
    total += maneras if i % 2 == 0 else -maneras
    escoger = escoger * (k - i) % MOD * pow(i + 1, MOD - 2, MOD) % MOD
print(total % MOD)
