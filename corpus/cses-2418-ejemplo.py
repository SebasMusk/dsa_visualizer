"""---
titulo: Un camino que pasa por toda la rejilla, de un sitio a otro
problema: https://cses.fi/problemset/task/2418
original: Grid Path Construction
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: lista  # 2d crece dos_indices mengua parejas seguidos tuple_list
  visto: rejilla  # 2d dos_indices list
  abajo: lista  # 2d parejas tuple_list
  camino: lista  # 2d fija parejas tuple_list
  s: lista  # 1d crece list no_enteros
entrada: |
  2
  4 4 1 1 3 4
  2 3 1 2 2 2
salida: |
  YES
  RRRDLLLDDRURDRU
  NO
---"""
# Si abajo hay dos filas sin ninguno de los dos extremos, se resuelve sin ellas y luego se añaden: donde
# el camino va pegado a ese borde, se desvía y les da la vuelta. Si no, se corta la rejilla en dos, con un
# extremo en cada parte. Lo mismo vale girándola. Lo muy pequeño, probando.
def posible(n, m, a, b):
    if n > m:
        return posible(m, n, a[::-1], b[::-1])                  # de lado
    if a == b:
        return n * m == 1
    ca, cb = sum(a) % 2, sum(b) % 2                             # colores, como en un tablero: el camino los va alternando
    if (ca or cb) if n * m % 2 else ca == cb:
        return False
    (y1, x1), (y2, x2) = a, b
    if n == 1:
        return min(x1, x2) == 0 and max(x1, x2) == m - 1
    if n == 2 and x1 == x2 and 0 < x1 < m - 1:
        return False
    if n == 3 and m % 2 == 0:
        if ca == 0:
            y1, x1, x2 = y2, x2, x1
        if x1 < x2 if y1 == 1 else x1 < x2 - 1:                 # el de color distinto a las esquinas de su lado queda encerrado
            return False
    return True


def prueba(n, m, b, c, visto):
    if c[-1] == b:
        return len(c) == n * m
    y, x = c[-1]
    for p, q in (y + 1, x), (y, x + 1), (y - 1, x), (y, x - 1):
        if 0 <= p < n and 0 <= q < m and not visto[p][q]:
            visto[p][q] = True
            c.append((p, q))
            if prueba(n, m, b, c, visto):
                return True
            c.pop()
            visto[p][q] = False
    return False


def busca(n, m, a, b, giros=0):
    if n * m > 9 and giros < 4:
        if a[0] < n - 2 and b[0] < n - 2 and posible(n - 2, m, a, b):       # sin las dos de abajo
            c = busca(n - 2, m, a, b)
            for i in range(len(c) - 1):
                if c[i][0] != n - 3 or c[i + 1][0] != n - 3:
                    continue
                j = min(c[i][1], c[i + 1][1])
                vuelta = [(n - 2, x) for x in range(j, -1, -1)]
                vuelta += [(n - 1, x) for x in range(m)]
                vuelta += [(n - 2, x) for x in range(m - 1, j, -1)]
                if c[i][1] > j:
                    vuelta.reverse()
                return c[:i + 1] + vuelta + c[i + 1:]
        for f in range(a[0] + 1, b[0] + 1):     # cortando por encima de la fila f, con a arriba y b abajo
            for x in range(m):
                if posible(f, m, a, (f - 1, x)) and posible(n - f, m, (0, x), (b[0] - f, b[1])):
                    abajo = busca(n - f, m, (0, x), (b[0] - f, b[1]))
                    return busca(f, m, a, (f - 1, x)) + [(y + f, q) for y, q in abajo]
        c = busca(m, n, (a[1], n - 1 - a[0]), (b[1], n - 1 - b[0]), giros + 1)
        return [(n - 1 - x, y) for y, x in c]   # y se vuelve a girar
    c = [a]
    visto = [[False] * m for _ in range(n)]
    visto[a[0]][a[1]] = True
    prueba(n, m, b, c, visto)
    return c


for _ in range(int(input())):
    n, m, y1, x1, y2, x2 = map(int, input().split())
    a, b = (y1 - 1, x1 - 1), (y2 - 1, x2 - 1)
    if not posible(n, m, a, b):
        print("NO")
        continue
    camino = busca(n, m, a, b)
    s = []
    for (y, x), (p, q) in zip(camino, camino[1:]):
        if y == p:
            s.append("R" if x < q else "L")
        else:
            s.append("D" if y < p else "U")
    print("YES")
    print("".join(s))
