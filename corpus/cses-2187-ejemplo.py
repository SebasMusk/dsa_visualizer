"""---
titulo: Paréntesis que empiezan de una manera dada
problema: https://cses.fi/problemset/task/2187
original: Bracket Sequences II
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  s: texto  # fija str texto
  fact: lista  # 1d list
entrada: |
  8
  (()(
salida: |
  3
---"""
# Ya hay `abre` abiertos sin cerrar, y quedan k por escribir. De todas las maneras de colocar los que
# faltan se quitan las que se cierran de más en algún momento: reflejando el camino desde ahí, son tantas
# como otro número combinatorio.
MOD = 10**9 + 7


def c(a, b):
    if b < 0:
        return 0
    return fact[a] * pow(fact[b] * fact[a - b], MOD - 2, MOD) % MOD


n = int(input())
s = input()
fact = [1] * (n + 1)
for i in range(1, n + 1):
    fact[i] = fact[i - 1] * i % MOD
abre = 0
for x in s:
    abre += 1 if x == "(" else -1
    if abre < 0:
        break
k = n - len(s)
faltan = (k - abre) // 2                    # cuántos hay que abrir todavía
if n % 2 == 1 or abre < 0 or k < abre:
    print(0)
else:
    print((c(k, faltan) - c(k, faltan - 1)) % MOD)
