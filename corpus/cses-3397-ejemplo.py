"""---
titulo: La permutación número k, y al revés
problema: https://cses.fi/problemset/task/3397
original: Permutation Order
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  datos: lista  # 1d list
  quedan: lista  # 1d identidad list mengua
  res: lista  # 1d crece list
entrada: |
  2
  1 4 10
  2 4 2 3 4 1
salida: |
  2 3 4 1
  10
---"""
# Las que empiezan por el mismo número van juntas y son (n-1)!: al dividir k - 1 entre eso sale cuál es el primero de los que
# quedan. Con el resto, igual para el segundo. Al revés se multiplica.
def factorial(n):
    return 1 if n <= 1 else n * factorial(n - 1)


t = int(input())
for _ in range(t):
    que, n, *datos = map(int, input().split())
    quedan = list(range(1, n + 1))
    if que == 1:
        k, res = datos[0] - 1, []
        for i in range(n - 1, -1, -1):
            cual, k = divmod(k, factorial(i))
            res.append(quedan.pop(cual))
        print(*res)
    else:
        k = 0
        for x in datos:
            cual = quedan.index(x)
            quedan.pop(cual)
            k += cual * factorial(len(quedan))
        print(k + 1)
