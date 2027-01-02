/* ---
titulo: Contar habitaciones
problema: https://cses.fi/problemset/task/1192
original: Counting Rooms
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  grid: rejilla  # dos_indices list textos
  seen: rejilla  # 2d dos_indices list
  dr: oculta  # 1d desplaza fija list
  dc: oculta  # 1d desplaza fija list
  st: pila  # 2d mengua parejas stack
entrada: |
  5 8
  ########
  #..#...#
  ####.#.#
  #..#...#
  ########
salida: |
  3
--- */
// Desde una casilla sin visitar se recorre todo lo que está unido a ella: eso es una habitación. Hay
// tantas como veces haya que empezar un recorrido nuevo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<string> grid(n);
    for (string& fila : grid) cin >> fila;
    vector<vector<bool>> seen(n, vector<bool>(m));
    int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
    int rooms = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < m; j++) {
            if (grid[i][j] == '#' || seen[i][j]) continue;
            rooms++;
            stack<pair<int, int>> st;
            st.push({i, j});
            seen[i][j] = true;
            while (!st.empty()) {
                auto [r, c] = st.top();
                st.pop();
                for (int d = 0; d < 4; d++) {
                    int nr = r + dr[d], nc = c + dc[d];
                    if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
                    if (grid[nr][nc] == '#' || seen[nr][nc]) continue;
                    seen[nr][nc] = true;
                    st.push({nr, nc});
                }
            }
        }
    cout << rooms << "\n";
}
