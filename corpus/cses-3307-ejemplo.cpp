/* ---
titulo: A cuánto queda la plaza ocupada más cercana
problema: https://cses.fi/problemset/task/3307
original: Nearest Campsites II
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  p: rejilla  # 2d dos_indices list ordena
  res: lista  # 1d list
  mayor: fenwick  # 1d list lowbit1
entrada: |
  3 3
  2 3
  5 4
  9 6
  7 2
  6 6
  1 1
salida: |
  4
  3
  3
--- */
// De las que quedan a la izquierda y por debajo, la más cercana es la que tiene mayor x + y: se recorren por x, y un Fenwick guarda ese máximo según la y. Para las otras tres
// esquinas se hace lo mismo con el plano dado la vuelta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, lado = 0;
    cin >> n >> m;
    vector<array<int, 3>> p(n + m);             // x, y, y qué número tiene
    for (int i = 0; i < n + m; i++) {
        cin >> p[i][0] >> p[i][1];
        p[i][2] = i;
        lado = max({lado, p[i][0], p[i][1]});
    }
    vector<int> res(n + m, INT_MAX);
    for (int vuelta = 0; vuelta < 4; vuelta++) {
        vector<int> mayor(lado + 1, INT_MIN);
        sort(p.begin(), p.end());
        for (auto [x, y, i] : p) {
            if (i < n)
                for (int j = y; j <= lado; j += j & -j) mayor[j] = max(mayor[j], x + y);
            else
                for (int j = y; j > 0; j -= j & -j)
                    if (mayor[j] != INT_MIN) res[i] = min(res[i], x + y - mayor[j]);
        }
        for (auto& q : p) {                     // un cuarto de vuelta
            int x = q[0];
            q[0] = q[1];
            q[1] = lado + 1 - x;
        }
    }
    for (int i = n; i < n + m; i++) cout << res[i] << "\n";
}
