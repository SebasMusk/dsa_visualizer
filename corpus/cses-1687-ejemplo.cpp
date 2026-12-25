/* ---
titulo: El jefe que está k niveles por encima
problema: https://cses.fi/problemset/task/1687
original: Company Queries I
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  arriba: rejilla  # 2d dos_indices list
entrada: |
  7 4
  1 1 2 4 4 5
  7 3
  6 2
  3 2
  7 1
salida: |
  2
  2
  -1
  5
--- */
// arriba[j][u]: a quién se llega subiendo 2^j niveles. Para subir k, se dan los saltos que dicen los bits de k.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    int LOG = __lg(n) + 1;                      // más de n niveles no hay
    vector<vector<int>> arriba(LOG, vector<int>(n + 1));
    for (int u = 2; u <= n; u++) cin >> arriba[0][u];
    for (int j = 1; j < LOG; j++)
        for (int u = 1; u <= n; u++) arriba[j][u] = arriba[j - 1][arriba[j - 1][u]];
    while (q--) {
        int u, k;
        cin >> u >> k;
        for (int j = 0; j < LOG; j++) if (k >> j & 1) u = arriba[j][u];
        cout << (u ? u : -1) << "\n";
    }
}
