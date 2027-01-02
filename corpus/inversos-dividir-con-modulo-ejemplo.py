"""---
titulo: Inversos: dividir con módulo
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  inv: lista  # 1d crece list
entrada: |
  11 10
salida: |
  1 6 4 3 9 2 8 7 5 10
---"""
# inv[i] sale del inverso de MOD % i, que es más pequeño y ya está hecho. Con ellos, a / b módulo un primo
# es a · inv[b].
mod, n = map(int, input().split())
inv = [0, 1]
for i in range(2, n + 1):
    inv.append((mod - mod // i) * inv[mod % i] % mod)
print(*inv[1:n + 1])
