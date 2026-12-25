/* ---
titulo: Romper los menos muros posibles: BFS 0-1
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  mapa: rejilla  # dos_indices list textos
  dist: rejilla  # 2d dos_indices list
  cola: cola  # 2d crece deque mengua parejas
entrada: |
  4 5
  .#...
  .#.#.
  .##..
  ...#.
salida: |
  1
--- */
// Pisar un hueco cuesta 0 y romper un muro, 1. Con dos costes no hace falta un montículo:
// lo que cuesta 0 entra por delante de la cola y lo que cuesta 1, por detrás.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<string> mapa(n);
    for (auto& fila : mapa) cin >> fila;
    vector<vector<int>> dist(n, vector<int>(m, 99));
    deque<pair<int, int>> cola = {{0, 0}};
    dist[0][0] = 0;
    while (!cola.empty()) {
        auto [i, j] = cola.front();
        cola.pop_front();
        for (auto [di, dj] : {pair{0, 1}, {1, 0}, {0, -1}, {-1, 0}}) {
            int ni = i + di, nj = j + dj;
            if (ni < 0 || nj < 0 || ni == n || nj == m) continue;
            int muro = mapa[ni][nj] == '#';
            if (dist[i][j] + muro >= dist[ni][nj]) continue;
            dist[ni][nj] = dist[i][j] + muro;
            if (muro) cola.push_back({ni, nj});
            else cola.push_front({ni, nj});
        }
    }
    cout << dist[n - 1][m - 1] << "\n";
}
