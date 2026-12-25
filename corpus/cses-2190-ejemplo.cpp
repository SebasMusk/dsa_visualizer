/* ---
titulo: ¿Se cortan dos segmentos?
problema: https://cses.fi/problemset/task/2190
original: Line Segment Intersection
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  p[]: puntos  # geometria parejas structs
entrada: |
  3
  1 1 5 3 1 2 4 1
  1 1 5 3 1 1 4 3
  1 1 5 3 2 3 4 4
salida: |
  YES
  YES
  NO
--- */
// Se cortan si los extremos de cada uno quedan a lados distintos del otro.
// Si algún producto es 0, un extremo está en la recta del otro, y falta ver si cae dentro.
#include <bits/stdc++.h>
using namespace std;

struct Punto {
    long long x, y;
};

int lado(Punto a, Punto b, Punto c) {
    long long p = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    return (p > 0) - (p < 0);
}

bool dentro(Punto a, Punto b, Punto c) {    // c, que está en la recta ab, ¿cae entre a y b?
    return min(a.x, b.x) <= c.x && c.x <= max(a.x, b.x) && min(a.y, b.y) <= c.y && c.y <= max(a.y, b.y);
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        vector<Punto> p(4);
        for (auto& q : p) cin >> q.x >> q.y;
        int a = lado(p[0], p[1], p[2]), b = lado(p[0], p[1], p[3]);
        int c = lado(p[2], p[3], p[0]), d = lado(p[2], p[3], p[1]);
        bool corta = a * b < 0 && c * d < 0;
        if (a == 0 && dentro(p[0], p[1], p[2])) corta = true;
        if (b == 0 && dentro(p[0], p[1], p[3])) corta = true;
        if (c == 0 && dentro(p[2], p[3], p[0])) corta = true;
        if (d == 0 && dentro(p[2], p[3], p[1])) corta = true;
        cout << (corta ? "YES" : "NO") << "\n";
    }
}
