/* ---
titulo: Laberinto
problema: https://cses.fi/problemset/task/1193
original: Labyrinth
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  dx: oculta  # 1d desplaza fija list
  dy: oculta  # 1d desplaza fija list
  letra: texto  # desplaza fija str texto
  dist: rejilla  # 2d dos_indices list
  por: rejilla  # 2d dos_indices list
  q: cola  # 2d deque mengua parejas
  camino: texto  # revuelve str texto
entrada: |
  5 7
  #A..#..
  ..#.#.#
  #.#...B
  #...#.#
  ###....
salida: |
  YES
  7
  RRDDRRR
--- */
// Un BFS sobre las casillas: los vecinos son las cuatro de al lado. Se apunta con qué movimiento se llegó a cada una; al alcanzar B, el camino sale deshaciendo los
// movimientos hasta A.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto& f : g) cin >> f;
    int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
    string letra = "DURL";
    vector<vector<int>> dist(n, vector<int>(m, -1)), por = dist;        // por[x][y]: con qué movimiento se llegó
    queue<pair<int, int>> q;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < m; j++)
            if (g[i][j] == 'A') q.push({i, j}), dist[i][j] = 0;
    while (!q.empty()) {
        auto [x, y] = q.front();
        q.pop();
        if (g[x][y] == 'B') {
            string camino;
            while (g[x][y] != 'A') {
                int d = por[x][y];
                camino += letra[d];
                x -= dx[d];
                y -= dy[d];
            }
            reverse(camino.begin(), camino.end());
            cout << "YES\n" << camino.size() << "\n" << camino << "\n";
            return 0;
        }
        for (int d = 0; d < 4; d++) {
            int nx = x + dx[d], ny = y + dy[d];
            if (nx < 0 || ny < 0 || nx >= n || ny >= m) continue;
            if (g[nx][ny] == '#' || dist[nx][ny] != -1) continue;
            dist[nx][ny] = dist[x][y] + 1;
            por[nx][ny] = d;
            q.push({nx, ny});
        }
    }
    cout << "NO\n";
}
