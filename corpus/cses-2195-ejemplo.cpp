/* ---
titulo: La envolvente convexa
problema: https://cses.fi/problemset/task/2195
original: Convex Hull
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  p: puntos  # 2d geometria ordena parejas revuelve tuple_list
  casco: puntos  # 2d crece geometria mengua ordena parejas tuple_list
entrada: |
  8
  2 1
  2 5
  3 3
  4 3
  4 4
  6 3
  7 6
  8 1
salida: |
  4
  2 1
  2 5
  7 6
  8 1
--- */
// Con los puntos ordenados, se tiende la goma por abajo y luego por arriba: el último sobra mientras obligue a girar a la derecha.
#include <bits/stdc++.h>
using namespace std;

typedef pair<long long, long long> Punto;

long long cruz(Punto a, Punto b, Punto c) {
    return (b.first - a.first) * (c.second - a.second) - (b.second - a.second) * (c.first - a.first);
}

int main() {
    int n;
    cin >> n;
    vector<Punto> p(n), casco;
    for (auto& [x, y] : p) cin >> x >> y;
    sort(p.begin(), p.end());
    for (int vuelta = 0; vuelta < 2; vuelta++) {
        size_t base = casco.size();
        for (Punto q : p) {
            while (casco.size() >= base + 2 && cruz(casco[casco.size() - 2], casco.back(), q) < 0) casco.pop_back();
            casco.push_back(q);
        }
        casco.pop_back();                   // el último es el primero de la otra mitad
        reverse(p.begin(), p.end());
    }
    sort(casco.begin(), casco.end());       // con todos en línea saldrían repetidos
    casco.erase(unique(casco.begin(), casco.end()), casco.end());
    cout << casco.size() << "\n";
    for (auto [x, y] : casco) cout << x << " " << y << "\n";
}
