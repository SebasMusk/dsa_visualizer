/* ---
titulo: El mejor tramo, con cambios
problema: https://cses.fi/problemset/task/1190
original: Subarray Sum Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # hijos1 structs
entrada: |
  5 3
  1 2 -3 5 -1
  2 6
  3 1
  2 -2
salida: |
  9
  13
  6
--- */
// Cada nodo sabe su suma, su mejor principio, su mejor final y su mejor tramo: con eso basta para juntar dos.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    long long suma = 0, pre = 0, suf = 0, mejor = 0;
};

Nodo junta(const Nodo& a, const Nodo& b) {
    Nodo c;
    c.suma = a.suma + b.suma;
    c.pre = max(a.pre, a.suma + b.pre);
    c.suf = max(b.suf, b.suma + a.suf);
    c.mejor = max({a.mejor, b.mejor, a.suf + b.pre});
    return c;
}

int main() {
    int n, m;
    cin >> n >> m;
    int hojas = 1;
    while (hojas < n) hojas *= 2;
    vector<Nodo> t(2 * hojas);
    auto pon = [&](int i, long long x) {
        t[hojas + i] = {x, max(x, 0LL), max(x, 0LL), max(x, 0LL)};
    };
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        pon(i, x);
    }
    for (int v = hojas - 1; v >= 1; v--) t[v] = junta(t[2 * v], t[2 * v + 1]);
    while (m--) {
        int k;
        long long x;
        cin >> k >> x;
        pon(k - 1, x);
        for (int v = (hojas + k - 1) / 2; v >= 1; v /= 2) t[v] = junta(t[2 * v], t[2 * v + 1]);
        cout << t[1].mejor << "\n";
    }
}
