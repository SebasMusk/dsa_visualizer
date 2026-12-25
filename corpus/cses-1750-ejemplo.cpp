/* ---
titulo: Muchos teletransportes: saltos de potencias de 2
problema: https://cses.fi/problemset/task/1750
original: Planets Queries I
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  va: lista  # 1d list
  piden: lista  # 2d parejas tuple_list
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
    int n, q, lejos = 1;
    cin >> n >> q;
    vector<int> va(n + 1);
    for (int u = 1; u <= n; u++) cin >> va[u];
    vector<pair<int, int>> piden(q);
    for (auto& [u, k] : piden) cin >> u >> k, lejos = max(lejos, k);
    int LOG = __lg(lejos) + 1;              // los bits que tiene el viaje más largo
    vector<vector<int>> salto(LOG, va);
    for (int j = 1; j < LOG; j++)
        for (int u = 1; u <= n; u++)
            salto[j][u] = salto[j - 1][salto[j - 1][u]];
    for (auto [u, k] : piden) {
        for (int j = 0; j < LOG; j++)
            if (k >> j & 1) u = salto[j][u];        // k en binario dice qué saltos dar
        cout << u << "\n";
    }
}
