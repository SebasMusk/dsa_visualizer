"""---
titulo: Sin dos seguidos juntos, y la primera por orden
problema: https://cses.fi/problemset/task/3175
original: Beautiful Permutation II
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  res: lista  # 1d crece list mengua
  quedan: lista  # 1d crece identidad list mengua
entrada: |
  9
salida: |
  1 3 5 2 4 7 9 6 8
---"""
# De menor a mayor pero saltando, 1 3 5 2 4, y otra vez desde el 6. Solo hay que tener cuidado al final,
# para que no queden dos que no pueden ir juntos: los ocho últimos se prueban en orden, y se vuelve atrás
# si no salen.
def acaba():
    if not quedan:
        return True
    for i in range(len(quedan)):
        x = quedan[i]
        if res and abs(res[-1] - x) == 1:
            continue
        res.append(quedan.pop(i))
        if acaba():
            return True
        quedan.insert(i, res.pop())
    return False


n = int(input())
res = []
van = 0
while n - van > 8:
    for x in (1, 3, 5, 2, 4):
        res.append(van + x)
    van += 5
quedan = list(range(van + 1, n + 1))
if acaba():
    print(*res)
else:
    print("NO SOLUTION")
