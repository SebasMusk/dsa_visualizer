/* ---
titulo: Los dos puntos más cercanos
problema: https://cses.fi/problemset/task/2194
original: Minimum Euclidean Distance
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  p: puntos  # 2d geometria ordena parejas tuple_list
  cerca: lista  # 2d crece geometria parejas set
entrada: |
  8
  1 1
  9 3
  4 7
  6 2
  12 6
  3 4
  10 8
  7 5
salida: |
  8
--- */
// De izquierda a derecha, con un set de los puntos que aún pueden mejorar, ordenados por su y:
// solo hay que mirar los que están a menos de d en vertical, que son muy pocos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<long long, long long>> p(n);
    for (auto& [x, y] : p) cin >> x >> y;
    sort(p.begin(), p.end());
    set<pair<long long, long long>> cerca;  // (y, x)
    long long mejor = 8e18;                 // la distancia, al cuadrado
    int atras = 0;
    for (auto [x, y] : p) {
        long long d = ceil(sqrt((double)mejor));
        while (p[atras].first < x - d) {
            cerca.erase({p[atras].second, p[atras].first});
            atras++;
        }
        auto desde = cerca.lower_bound({y - d, 0}), hasta = cerca.upper_bound({y + d, 0});
        for (auto it = desde; it != hasta; ++it) {
            long long dx = x - it->second, dy = y - it->first;
            mejor = min(mejor, dx * dx + dy * dy);
        }
        cerca.insert({y, x});
    }
    cout << mejor << "\n";
}
