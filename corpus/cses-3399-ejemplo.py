"""---
titulo: Un juego de cartas con el marcador ya puesto
problema: https://cses.fi/problemset/task/3399
original: Raab Game I
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  uno: lista  # 1d fija identidad list
  otro: lista  # 1d list
entrada: |
  2
  6 1 3
  3 2 0
salida: |
  YES
  1 2 3 4 5 6
  2 3 4 1 5 6
  NO
---"""
# Los empates se hacen con las cartas más altas, cada una contra la suya. En las demás, el segundo juega
# las mismas cartas corridas: en las b primeras saca una mayor y gana, y en las otras a le toca una menor.
for _ in range(int(input())):
    n, a, b = map(int, input().split())
    if a + b > n or (a == 0) != (b == 0):           # nadie gana siempre sin que el otro gane alguna vez
        print("NO")
        continue
    uno = list(range(1, n + 1))
    otro = uno[:]
    for i in range(a + b):
        if i < b:
            otro[i] = i + 1 + a
        else:
            otro[i] = i + 1 - b
    print("YES")
    print(*uno)
    print(*otro)
