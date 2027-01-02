"""---
titulo: Contar islas, en una clase
problema: https://leetcode.com/problems/number-of-islands/
original: Number of Islands
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  grid: rejilla  # 2d dos_indices list
entrada: |
  grid = [["1","1","0","0"],["0","1","0","1"],["0","0","0","1"]]
salida: |
  2
---"""
# Se recorre el mapa. Al dar con tierra hay una isla nueva: se hunde entera, para no contarla otra vez.
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        islas = 0
        for f in range(len(grid)):
            for c in range(len(grid[0])):
                if grid[f][c] == "1":
                    islas += 1
                    self.hunde(grid, f, c)
        return islas

    def hunde(self, grid, f, c):
        if f < 0 or c < 0 or f >= len(grid) or c >= len(grid[0]) or grid[f][c] != "1":
            return
        grid[f][c] = "0"
        self.hunde(grid, f + 1, c)
        self.hunde(grid, f - 1, c)
        self.hunde(grid, f, c + 1)
        self.hunde(grid, f, c - 1)
