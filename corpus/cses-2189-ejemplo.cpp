/* ---
titulo: A qué lado de una recta: producto vectorial
problema: https://cses.fi/problemset/task/2189
original: Point Location Test
tema: geometria
nivel: 1
autor: ejemplo
vistas:
  p: puntos  # geometria parejas structs
entrada: |
  3
  1 1 5 3 2 3
  1 1 5 3 4 1
  1 1 5 3 3 2
salida: |
  LEFT
  RIGHT
  TOUCH
--- */
// (b - a) × (c - a) es positivo si c queda a la izquierda al ir de a a b, negativo si a la derecha, y 0 si están en línea.
#include <bits/stdc++.h>
using namespace std;

struct Punto {
    long long x, y;
};

long long cruz(Punto a, Punto b, Punto c) {
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        vector<Punto> p(3);
        for (auto& q : p) cin >> q.x >> q.y;
        long long c = cruz(p[0], p[1], p[2]);
        if (c > 0) cout << "LEFT\n";
        else if (c < 0) cout << "RIGHT\n";
        else cout << "TOUCH\n";
    }
}
