/* ---
titulo: El salto del caballo
problema: https://cses.fi/problemset/task/3217
original: Knight Moves Grid
tema: grafos
nivel: 1
autor: ejemplo
vistas:
  di: oculta  # 1d desplaza fija list
  dj: oculta  # 1d desplaza fija list
  dist: rejilla  # 2d dos_indices filas_enteras list
  cola: cola  # 2d deque mengua parejas
entrada: |
  5
salida: |
  0 3 2 3 2
  3 4 1 2 3
  2 1 4 3 2
  3 2 3 2 3
  2 3 2 3 4
--- */
// BFS en un tablero: las casillas son los nodos y los saltos del caballo, las aristas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    int di[] = {1, 2, 2, 1, -1, -2, -2, -1}, dj[] = {2, 1, -1, -2, -2, -1, 1, 2};
    vector<vector<int>> dist(n, vector<int>(n, -1));
    queue<pair<int, int>> cola;
    cola.push({0, 0});
    dist[0][0] = 0;
    while (!cola.empty()) {
        auto [i, j] = cola.front();
        cola.pop();
        for (int s = 0; s < 8; s++) {
            int ni = i + di[s], nj = j + dj[s];
            if (ni < 0 || nj < 0 || ni >= n || nj >= n || dist[ni][nj] != -1) continue;
            dist[ni][nj] = dist[i][j] + 1;
            cola.push({ni, nj});
        }
    }
    for (auto& fila : dist) {
        for (int x : fila) cout << x << " ";
        cout << "\n";
    }
}
