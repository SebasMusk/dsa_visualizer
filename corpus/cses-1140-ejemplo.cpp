/* ---
titulo: Proyectos que no se pisan
problema: https://cses.fi/problemset/task/1140
original: Projects
tema: dp
nivel: 3
autor: ejemplo
vistas:
  p: rejilla  # 2d list ordena
  mejor: lista  # 1d list seguidos
entrada: |
  5
  2 4 4
  3 6 6
  6 8 2
  5 7 3
  9 9 4
salida: |
  11
--- */
// Ordenados por su final: con cada uno, o se deja, o se suma lo mejor de los que acaban antes de que empiece.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<array<int, 3>> p(n);
    for (auto& [fin, inicio, premio] : p) cin >> inicio >> fin >> premio;
    sort(p.begin(), p.end());
    vector<long long> mejor(n + 1);         // con los i primeros
    for (int i = 0; i < n; i++) {
        auto [fin, inicio, premio] = p[i];
        int antes = lower_bound(p.begin(), p.end(), array<int, 3>{inicio, 0, 0}) - p.begin();
        mejor[i + 1] = max(mejor[i], mejor[antes] + premio);
    }
    cout << mejor[n] << "\n";
}
