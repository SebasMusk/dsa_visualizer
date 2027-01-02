/* ---
titulo: ¿Está dentro del polígono?
problema: https://cses.fi/problemset/task/2192
original: Point in Polygon
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  p: puntos  # 2d da_la_vuelta geometria parejas seguidos tuple_list
entrada: |
  5 3
  1 1
  6 2
  7 6
  4 3
  2 7
  3 3
  5 5
  1 4
salida: |
  INSIDE
  OUTSIDE
  OUTSIDE
--- */
// Se lanza un rayo hacia la derecha y se cuentan los lados que corta: impar, dentro; par, fuera.
#include <bits/stdc++.h>
using namespace std;

typedef pair<long long, long long> Punto;

long long cruz(Punto a, Punto b, Punto c) {
    return (b.first - a.first) * (c.second - a.second) - (b.second - a.second) * (c.first - a.first);
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<Punto> p(n);
    for (auto& [x, y] : p) cin >> x >> y;
    while (m--) {
        Punto q;
        cin >> q.first >> q.second;
        int cortes = 0;
        bool borde = false;
        for (int i = 0; i < n; i++) {
            Punto a = p[i], b = p[(i + 1) % n];
            if (a.second > b.second) swap(a, b);            // a, el de abajo
            long long c = cruz(a, b, q);
            if (c == 0 && min(a.first, b.first) <= q.first && q.first <= max(a.first, b.first) && a.second <= q.second && q.second <= b.second) borde = true;
            if (a.second <= q.second && q.second < b.second && c > 0) cortes++;
        }
        if (borde) cout << "BOUNDARY\n";
        else cout << (cortes % 2 ? "INSIDE" : "OUTSIDE") << "\n";
    }
}
