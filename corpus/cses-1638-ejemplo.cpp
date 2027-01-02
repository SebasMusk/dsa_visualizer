/* ---
titulo: Caminos en una rejilla con trampas
problema: https://cses.fi/problemset/task/1638
original: Grid Paths I
tema: dp
nivel: 1
autor: ejemplo
vistas:
  mapa: rejilla  # dos_indices list textos
  caminos: rejilla  # 2d cuenta dos_indices list
entrada: |
  5
  .....
  .*...
  ...*.
  *....
  .....
salida: |
  13
--- */
// A cada casilla se llega desde arriba o desde la izquierda.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n;
    cin >> n;
    vector<string> mapa(n);
    for (auto& fila : mapa) cin >> fila;
    vector<vector<int>> caminos(n, vector<int>(n));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            if (mapa[i][j] == '*') continue;
            if (i == 0 && j == 0) caminos[i][j] = 1;
            if (i > 0) caminos[i][j] += caminos[i - 1][j];
            if (j > 0) caminos[i][j] += caminos[i][j - 1];
            caminos[i][j] %= MOD;
        }
    }
    cout << caminos[n - 1][n - 1] << "\n";
}
