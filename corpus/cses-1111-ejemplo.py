"""---
titulo: El palíndromo más largo: Manacher
problema: https://cses.fi/problemset/task/1111
original: Longest Palindrome
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  t: texto  # fija str texto
  radio: lista  # 1d cuenta list
entrada: |
  aybabtu
salida: |
  bab
---"""
# Con un # entre cada dos letras, todos los palíndromos tienen centro. radio[i] se copia de su espejo
# respecto al palíndromo que llega más lejos, y solo se compara lo que se sale de él.
s = input()
t = "#" + "#".join(s) + "#"
n = len(t)
radio = [0] * n
centro = mejor = 0
for i in range(n):
    fin = centro + radio[centro]
    if i < fin:
        radio[i] = min(fin - i, radio[2 * centro - i])
    while i - radio[i] > 0 and i + radio[i] + 1 < n and t[i - radio[i] - 1] == t[i + radio[i] + 1]:
        radio[i] += 1
    if i + radio[i] > fin:
        centro = i
    if radio[i] > radio[mejor]:
        mejor = i
desde = (mejor - radio[mejor]) // 2
print(s[desde:desde + radio[mejor]])
