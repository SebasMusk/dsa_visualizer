/* ---
titulo: El camino más corto de exactamente k pasos
problema: https://cses.fi/problemset/task/1724
original: Graph Paths II
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # 2d dos_indices list
  res: rejilla  # 2d dos_indices list
  c: rejilla  # 2d dos_indices list
entrada: |
  3 4 4
  1 2 4
  2 3 1
  3 1 2
  3 2 3
salida: |
  9
--- */
// Como contar caminos con potencias de matrices, pero cambiando la suma por el mínimo y el producto por la suma: de todos los
// sitios donde se puede parar a mitad, el que menos cueste.
#include <bits/stdc++.h>
using namespace std;

const long long INF = 4e18;
using Matriz = vector<vector<long long>>;

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    Matriz g(n, vector<long long>(n, INF)), res = g;
    while (m--) {
        int a, b;
        long long c;
        cin >> a >> b >> c;
        g[a - 1][b - 1] = min(g[a - 1][b - 1], c);
    }
    for (int i = 0; i < n; i++) res[i][i] = 0;
    auto por = [&](const Matriz& a, const Matriz& b) {
        Matriz c(n, vector<long long>(n, INF));
        for (int i = 0; i < n; i++)
            for (int h = 0; h < n; h++)
                for (int j = 0; j < n; j++)
                    if (a[i][h] < INF && b[h][j] < INF) c[i][j] = min(c[i][j], a[i][h] + b[h][j]);
        return c;
    };
    while (k) {
        if (k & 1) res = por(res, g);
        g = por(g, g);
        k >>= 1;
    }
    cout << (res[0][n - 1] < INF ? res[0][n - 1] : -1) << "\n";
}
