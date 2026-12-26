"""---
titulo: Deshacer la transformada de Burrows-Wheeler
problema: https://cses.fi/problemset/task/1113
original: String Transform
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  sig: funcional  # 1d fija leida list salta todos_saltan
  res: lista  # 1d crece list no_enteros
entrada: |
  anb#aa
salida: |
  ana#a
---"""
# Dan la última letra de cada giro, con los giros ordenados; ordenándolas salen las primeras. Las letras
# iguales van en el mismo orden en las dos columnas, y así se sabe de cada primera letra cuál es la que la
# sigue.
s = input()
sig = sorted(range(len(s)), key=lambda i: s[i])     # las que empatan se quedan en el orden en que estaban
i = sig[0]                                  # la fila que empieza por #
res = []
for _ in range(len(s) - 1):
    i = sig[i]
    res.append(s[i])
print("".join(res))
