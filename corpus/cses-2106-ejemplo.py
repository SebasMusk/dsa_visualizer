"""---
titulo: El trozo más largo que se repite
problema: https://cses.fi/problemset/task/2106
original: Repeating Substring
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  sa: lista  # 1d identidad list ordena
  clase: lista  # 1d list
  clave: lista  # 2d parejas tuple_list
  sitio: lista  # 1d list
  lcp: lista  # 1d list
entrada: |
  abaab
salida: |
  ab
---"""
# Si un trozo se repite, es el principio de dos sufijos. Con los sufijos ordenados, los que empiezan igual
# quedan juntos: basta mirar cuánto comparte cada uno con el anterior.
def sufijos(s):                             # en qué orden van los sufijos
    n = len(s)
    sa = list(range(n))
    clase = [ord(c) for c in s]
    k = 1
    while True:                             # ordenados por sus 2k primeras letras
        clave = [(clase[i], clase[i + k] if i + k < n else -1) for i in range(n)]
        sa.sort(key=lambda i: clave[i])
        clase[sa[0]] = 0
        for i in range(1, n):
            clase[sa[i]] = clase[sa[i - 1]] + (clave[sa[i - 1]] < clave[sa[i]])
        if clase[sa[-1]] == n - 1:
            return sa
        k *= 2


s = input()
n = len(s)
sa = sufijos(s)
sitio, lcp = [0] * n, [0] * n               # lcp[i]: cuántas letras comparten sa[i - 1] y sa[i]
for i in range(n):
    sitio[sa[i]] = i
k = 0
for i in range(n):                          # Kasai: al quitar la primera letra se pierde como mucho una
    if sitio[i] == 0:
        k = 0
        continue
    j = sa[sitio[i] - 1]
    while max(i, j) + k < n and s[i + k] == s[j + k]:
        k += 1
    lcp[sitio[i]] = k
    k = max(0, k - 1)
i = lcp.index(max(lcp))
print(s[sa[i]:sa[i] + lcp[i]] if lcp[i] > 0 else -1)
