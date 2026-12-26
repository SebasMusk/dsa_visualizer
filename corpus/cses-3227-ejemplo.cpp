/* ---
titulo: El cartel más grande que cabe en cada trozo de valla
problema: https://cses.fi/problemset/task/3227
original: Sliding Window Advertisement
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # hijos1 intercambia parejas rectas structs
  h: lista  # 1d list
  izq: lista  # 1d list
  der: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  5 3
  2 4 3 1 5
salida: |
  6 6 5
--- */
// Cada tabla da un rectángulo con su altura, que llega hasta donde haya una más baja. La ventana que empieza en x corta de él h · (lo que se solapan):
// una recta que sube, un trozo llano y otra que baja. La mejor en cada x la dice un árbol de Li Chao.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long k = 0, b = 0;
    long long en(long long x) const { return k * x + b; }
};

int n, k, m;                                    // m: la última x donde cabe una ventana
vector<Recta> t;

void pon(Recta r, int a, int b, int p, int l, int d) {      // la recta r, solo entre a y b
    if (b < l || d < a || b < a) return;
    int c = (l + d) / 2;
    if (a <= l && d <= b) {
        if (r.en(c) > t[p].en(c)) swap(r, t[p]);
        if (l == d) return;
        if (r.en(l) > t[p].en(l)) pon(r, a, b, 2 * p, l, c);
        if (r.en(d) > t[p].en(d)) pon(r, a, b, 2 * p + 1, c + 1, d);
        return;
    }
    pon(r, a, b, 2 * p, l, c);
    pon(r, a, b, 2 * p + 1, c + 1, d);
}

int main() {
    cin >> n >> k;
    m = n - k;
    vector<long long> h(n);
    for (auto& x : h) cin >> x;
    vector<int> izq(n), der(n), pila;           // hasta dónde llega el rectángulo de cada una
    for (int i = 0; i <= n; i++) {
        while (!pila.empty() && (i == n || h[pila.back()] >= h[i])) {
            der[pila.back()] = i - 1;
            pila.pop_back();
        }
        if (i < n) izq[i] = pila.empty() ? 0 : pila.back() + 1;
        pila.push_back(i);
    }
    t.resize(4 * (m + 1));
    for (int i = 0; i < n; i++) {
        int l = izq[i], d = der[i], ancho = min(k, d - l + 1);
        pon({h[i], h[i] * (k - l)}, l - k + 1, l - k + ancho, 1, 0, m);     // entra por la derecha
        pon({0, h[i] * ancho}, l - k + ancho, d + 1 - ancho, 1, 0, m);
        pon({-h[i], h[i] * (d + 1)}, d + 1 - ancho, d, 1, 0, m);            // sale por la izquierda
    }
    for (int x = 0; x <= m; x++) {
        long long mejor = 0;
        for (int p = 1, l = 0, d = m;;) {
            mejor = max(mejor, t[p].en(x));
            if (l == d) break;
            int c = (l + d) / 2;
            if (x <= c) p = 2 * p, d = c;
            else p = 2 * p + 1, l = c + 1;
        }
        cout << mejor << " ";
    }
    cout << "\n";
}
