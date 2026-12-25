/* ---
titulo: El segmento más alto, en cada x
problema: https://cses.fi/problemset/task/3428
original: Line Segments Trace II
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # hijos1 intercambia parejas rectas structs
entrada: |
  3 6
  0 6 3 0
  1 1 5 5
  4 3 5 1
salida: |
  6 4 2 3 4 5 -1
--- */
// Árbol de Li Chao. Un segmento se reparte en tramos del árbol, y en cada uno se queda la recta que gana en el medio. La que pierde solo
// puede ganar en una de las dos mitades: se baja con ella a esa.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long k = 0, b = -1;                    // y = k · x + b
    long long en(long long x) const { return k * x + b; }
};

int n, m;
vector<Recta> t;

void compite(Recta r, int p, int l, int d) {
    int c = (l + d) / 2;
    if (r.en(c) > t[p].en(c)) swap(r, t[p]);
    if (l == d) return;
    if (r.en(l) > t[p].en(l)) compite(r, 2 * p, l, c);
    if (r.en(d) > t[p].en(d)) compite(r, 2 * p + 1, c + 1, d);
}

void pon(Recta r, int a, int b, int p, int l, int d) {
    if (b < l || d < a) return;
    if (a <= l && d <= b) return compite(r, p, l, d);
    int c = (l + d) / 2;
    pon(r, a, b, 2 * p, l, c);
    pon(r, a, b, 2 * p + 1, c + 1, d);
}

int main() {
    cin >> n >> m;
    t.resize(4 * (m + 1));
    while (n--) {
        long long x1, y1, x2, y2;
        cin >> x1 >> y1 >> x2 >> y2;
        long long k = (y2 - y1) / (x2 - x1);
        pon({k, y1 - k * x1}, x1, x2, 1, 0, m);
    }
    for (int x = 0; x <= m; x++) {
        long long y = -1;
        for (int p = 1, l = 0, d = m;;) {       // de la raíz a la hoja de x, el mejor de todos
            y = max(y, t[p].en(x));
            if (l == d) break;
            int c = (l + d) / 2;
            if (x <= c) p = 2 * p, d = c;
            else p = 2 * p + 1, l = c + 1;
        }
        cout << y << " ";
    }
    cout << "\n";
}
