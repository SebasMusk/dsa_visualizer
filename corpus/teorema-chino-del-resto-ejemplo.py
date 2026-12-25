"""---
titulo: Teorema chino del resto
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  3
  2 3
  3 5
  2 7
salida: |
  23 105
---"""
# Se busca x sabiendo su resto al dividir por varios módulos sin factores comunes.
# x empieza cumpliendo el primero y va sumando el producto de los ya cumplidos, que no los estropea.
k = int(input())
x, paso = 0, 1
for _ in range(k):
    resto, mod = map(int, input().split())
    while x % mod != resto:
        x += paso
    paso *= mod
print(x, paso)
