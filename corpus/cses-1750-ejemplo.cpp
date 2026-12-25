/* ---
titulo: Muchos teletransportes: saltos de potencias de 2
problema: https://cses.fi/problemset/task/1750
original: Planets Queries I
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  salto: rejilla  # 2d dos_indices list
entrada: |
  6 3
  2 3 4 2 6 5
  1 5
  5 2
  4 13
salida: |
  3
  5
  2
--- */
// salto[j][u]: dónde se acaba tras 2^j teletransportes. Dos saltos de 2^(j-1) hacen uno de 2^j.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int LOG = 4;                      // hasta 15 saltos; en el juez, 30
    int n, q;
    cin >> n >> q;
    vector<vector<int>> salto(LOG, vector<int>(n + 1));
    for (int u = 1; u <= n; u++) cin >> salto[0][u];
    for (int j = 1; j < LOG; j++)
        for (int u = 1; u <= n; u++)
            salto[j][u] = salto[j - 1][salto[j - 1][u]];
    while (q--) {
        int u, k;
        cin >> u >> k;
        for (int j = 0; j < LOG; j++)
            if (k >> j & 1) u = salto[j][u];        // k en binario dice qué saltos dar
        cout << u << "\n";
    }
}
