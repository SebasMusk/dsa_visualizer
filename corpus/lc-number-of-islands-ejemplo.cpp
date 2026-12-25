/* ---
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
--- */
// Se recorre el mapa. Al dar con tierra hay una isla nueva: se hunde entera, para no contarla otra vez.
class Solution {
public:
    int numIslands(vector<vector<char>>& grid) {
        int islas = 0;
        for (int f = 0; f < (int)grid.size(); f++)
            for (int c = 0; c < (int)grid[0].size(); c++)
                if (grid[f][c] == '1') {
                    islas++;
                    hunde(grid, f, c);
                }
        return islas;
    }

    void hunde(vector<vector<char>>& grid, int f, int c) {
        if (f < 0 || c < 0 || f >= (int)grid.size() || c >= (int)grid[0].size() || grid[f][c] != '1') return;
        grid[f][c] = '0';
        hunde(grid, f + 1, c);
        hunde(grid, f - 1, c);
        hunde(grid, f, c + 1);
        hunde(grid, f, c - 1);
    }
};
