/* ---
titulo: Lo que tapan varios rectángulos
problema: https://cses.fi/problemset/task/1741
original: Area of Rectangles
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  ys: lista  # 1d crece list ordena
  veces: segmentos  # 1d cuenta hijos1 list
  cubre: segmentos  # 1d hijos1 list
  bordes: rejilla  # 2d crece dos_indices list ordena
entrada: |
  3
  1 1 4 4
  3 2 7 5
  5 0 6 3
salida: |
  21
--- */
// Una línea vertical barre el plano, y en cada momento hace falta cuánto mide lo que cubren los rectángulos abiertos. Lo lleva un árbol de
// segmentos sobre las alturas: en cada tramo, cuántos lo cubren entero y cuánto hay cubierto.
#include <bits/stdc++.h>
using namespace std;

vector<long long> ys;
vector<int> veces;
vector<long long> cubre;

void suma(int p, int l, int r, int a, int b, int x) {       // el nodo p va de ys[l] a ys[r]
    if (b <= l || r <= a) return;
    if (a <= l && r <= b) veces[p] += x;
    else {
        int m = (l + r) / 2;
        suma(2 * p, l, m, a, b, x);
        suma(2 * p + 1, m, r, a, b, x);
    }
    if (veces[p]) cubre[p] = ys[r] - ys[l];
    else if (r - l > 1) cubre[p] = cubre[2 * p] + cubre[2 * p + 1];
    else cubre[p] = 0;
}

int main() {
    int n;
    cin >> n;
    vector<array<long long, 4>> bordes;         // x, +1 si abre o -1 si cierra, y de abajo, y de arriba
    while (n--) {
        long long x1, y1, x2, y2;
        cin >> x1 >> y1 >> x2 >> y2;
        bordes.push_back({x1, 1, y1, y2});
        bordes.push_back({x2, -1, y1, y2});
        ys.push_back(y1);
        ys.push_back(y2);
    }
    sort(bordes.begin(), bordes.end());
    sort(ys.begin(), ys.end());
    ys.erase(unique(ys.begin(), ys.end()), ys.end());
    int k = ys.size() - 1;
    veces.resize(4 * k);
    cubre.resize(4 * k);
    long long area = 0, antes = bordes[0][0];
    for (auto [x, que, abajo, arriba] : bordes) {
        area += (x - antes) * cubre[1];
        antes = x;
        int a = lower_bound(ys.begin(), ys.end(), abajo) - ys.begin(), b = lower_bound(ys.begin(), ys.end(), arriba) - ys.begin();
        suma(1, 0, k, a, b, que);
    }
    cout << area << "\n";
}
