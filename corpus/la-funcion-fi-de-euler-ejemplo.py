"""---
titulo: La función fi de Euler
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  fi: lista  # 1d identidad list raiz_igual
entrada: |
  16
salida: |
  1 1 2 2 4 2 6 4 6 4 10 4 12 6 8 8
---"""
# fi(n): cuántos números hasta n no comparten ningún primo con n. En una criba, cada primo p quita 1 de
# cada p.
n = int(input())
fi = list(range(n + 1))
for p in range(2, n + 1):
    if fi[p] != p:                          # no es primo: ya lo ha tocado otro
        continue
    for m in range(p, n + 1, p):
        fi[m] -= fi[m] // p
print(*fi[1:])
