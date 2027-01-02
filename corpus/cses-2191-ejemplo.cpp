/* ---
titulo: El área de un polígono
problema: https://cses.fi/problemset/task/2191
original: Polygon Area
tema: geometria
nivel: 1
autor: ejemplo
vistas:
  p: puntos  # 2d da_la_vuelta geometria parejas seguidos tuple_list
entrada: |
  5
  1 1
  5 2
  6 5
  3 4
  1 6
salida: |
  28
--- */
// La fórmula del zapato: cada lado suma el producto vectorial de sus extremos. Lo de fuera se resta solo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<long long, long long>> p(n);
    for (auto& [x, y] : p) cin >> x >> y;
    long long doble = 0;
    for (int i = 0; i < n; i++) {
        auto [x1, y1] = p[i];
        auto [x2, y2] = p[(i + 1) % n];
        doble += x1 * y2 - x2 * y1;
    }
    cout << abs(doble) << "\n";         // el juez pide el doble, que siempre es entero
}
