/* ---
titulo: Puntos enteros de un polígono: Pick
problema: https://cses.fi/problemset/task/2193
original: Polygon Lattice Points
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  p: puntos  # 2d da_la_vuelta geometria parejas seguidos tuple_list
entrada: |
  4
  1 1
  5 3
  3 5
  1 4
salida: |
  6 8
--- */
// En cada lado hay mcd(dx, dy) puntos enteros. Los de dentro salen del teorema de Pick: 2·área = 2·dentro
// + borde - 2.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<long long, long long>> p(n);
    for (auto& [x, y] : p) cin >> x >> y;
    long long doble = 0, borde = 0;
    for (int i = 0; i < n; i++) {
        auto [x1, y1] = p[i];
        auto [x2, y2] = p[(i + 1) % n];
        doble += x1 * y2 - x2 * y1;
        borde += gcd(abs(x2 - x1), abs(y2 - y1));
    }
    long long dentro = (abs(doble) - borde + 2) / 2;
    cout << dentro << " " << borde << "\n";
}
