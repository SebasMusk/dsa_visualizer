/* ---
titulo: Tapar casillas sin partir el laberinto
problema: https://codeforces.com/problemset/problem/377/A
original: Maze
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  mapa: rejilla  # dos_indices list textos
  libres: lista  # 2d crece parejas tuple_list
  visto: rejilla  # 2d dos_indices list
  di: oculta  # 1d desplaza fija list
  dj: oculta  # 1d desplaza fija list
  cola: cola  # 2d deque mengua parejas
entrada: |
  4 5 4
  #...#
  ..#..
  .##..
  ....#
salida: |
  #...#
  ..#..
  .##.X
  .XXX#
--- */
// Lo que visita una búsqueda siempre está unido. Se visitan todas las casillas libres menos k, y se tapan
// las que faltan.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    vector<string> mapa(n);
    for (string& fila : mapa) cin >> fila;
    vector<pair<int, int>> libres;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < m; j++)
            if (mapa[i][j] == '.') libres.push_back({i, j});
    int quedan = libres.size() - k;             // las que hay que visitar
    vector<vector<bool>> visto(n, vector<bool>(m));
    int di[] = {1, -1, 0, 0}, dj[] = {0, 0, 1, -1};
    queue<pair<int, int>> cola;
    cola.push(libres[0]);
    visto[libres[0].first][libres[0].second] = true;
    quedan--;
    while (!cola.empty()) {
        auto [i, j] = cola.front();
        cola.pop();
        for (int d = 0; d < 4 && quedan > 0; d++) {
            int ni = i + di[d], nj = j + dj[d];
            if (ni < 0 || nj < 0 || ni >= n || nj >= m || mapa[ni][nj] == '#' || visto[ni][nj]) continue;
            visto[ni][nj] = true;
            quedan--;
            cola.push({ni, nj});
        }
    }
    for (auto [i, j] : libres)
        if (!visto[i][j]) mapa[i][j] = 'X';
    for (string& fila : mapa) cout << fila << "\n";
}
