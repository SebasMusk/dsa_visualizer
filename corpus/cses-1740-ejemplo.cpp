/* ---
titulo: Cuántos cruces hay: línea de barrido
problema: https://cses.fi/problemset/task/1740
original: Intersection Points
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  bit: fenwick  # 1d cuenta list lowbit1
  sucesos: rejilla  # 2d aristas crece list ordena
  ys: lista  # 1d crece list ordena
entrada: |
  4
  1 3 8 3
  2 6 9 6
  4 1 4 8
  7 5 7 9
salida: |
  3
--- */
// Una línea vertical avanza por las x. Los segmentos horizontales se encienden y se apagan en un Fenwick, en su y;
// al llegar a uno vertical se pregunta cuántos hay encendidos entre sus extremos. De las y solo importa el orden: se numeran.
#include <bits/stdc++.h>
using namespace std;

vector<int> bit;

void suma(int i, int v) {
    for (; i < (int)bit.size(); i += i & -i) bit[i] += v;
}

int hasta(int i) {
    int s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

int main() {
    int n;
    cin >> n;
    vector<array<int, 4>> sucesos;          // (x, tipo, y1, y2)
    vector<int> ys;                         // las de los horizontales
    for (int i = 0; i < n; i++) {
        int x1, y1, x2, y2;
        cin >> x1 >> y1 >> x2 >> y2;
        if (y1 == y2) {
            sucesos.push_back({x1, 0, y1, 0});          // se enciende
            sucesos.push_back({x2, 2, y1, 0});          // se apaga
            ys.push_back(y1);
        } else sucesos.push_back({x1, 1, y1, y2});      // pregunta
    }
    sort(sucesos.begin(), sucesos.end());
    sort(ys.begin(), ys.end());
    bit.resize(ys.size() + 1);
    auto numero = [&](int y) { return upper_bound(ys.begin(), ys.end(), y) - ys.begin(); };      // cuántas no pasan de y
    long long cruces = 0;
    for (auto [x, tipo, a, b] : sucesos) {
        if (tipo == 0) suma(numero(a), 1);
        else if (tipo == 2) suma(numero(a), -1);
        else cruces += hasta(numero(b)) - hasta(numero(a - 1));
    }
    cout << cruces << "\n";
}
