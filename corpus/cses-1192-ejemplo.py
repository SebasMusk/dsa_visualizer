"""---
titulo: Contar habitaciones
problema: https://cses.fi/problemset/task/1192
original: Counting Rooms
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  grid: rejilla  # 2d dos_indices fija list
  seen: rejilla  # 2d dos_indices list
  stack: pila  # 2d crece mengua parejas solo_el_final tuple_list
entrada: |
  5 8
  ########
  #..#...#
  ####.#.#
  #..#...#
  ########
salida: |
  3
---"""
# Desde una casilla sin visitar se recorre todo lo que está unido a ella: eso es una habitación. Hay tantas como veces haya que empezar un recorrido nuevo.
n, m = map(int, input().split())
grid = [list(input()) for _ in range(n)]
seen = [[False] * m for _ in range(n)]
rooms = 0
for i in range(n):
    for j in range(m):
        if grid[i][j] == "#" or seen[i][j]:
            continue
        rooms += 1
        stack = [(i, j)]
        seen[i][j] = True
        while stack:
            r, c = stack.pop()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == "." and not seen[nr][nc]:
                    seen[nr][nc] = True
                    stack.append((nr, nc))
print(rooms)
