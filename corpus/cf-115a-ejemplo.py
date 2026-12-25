"""---
titulo: Jefes y empleados: cuántos niveles hay
problema: https://codeforces.com/problemset/problem/115/A
original: Party
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  jefe: bosque  # 1d fija leida list padres salta
entrada: |
  6
  -1
  1
  1
  3
  4
  -1
salida: |
  4
---"""
# El nivel de cada uno se cuenta subiendo de jefe en jefe hasta quien no tiene. La respuesta es el más hondo.
n = int(input())
jefe = [0] + [int(input()) for _ in range(n)]
hondo = 0
for i in range(1, n + 1):
    u = i
    nivel = 0
    while u != -1:
        nivel += 1
        u = jefe[u]
    hondo = max(hondo, nivel)
print(hondo)
