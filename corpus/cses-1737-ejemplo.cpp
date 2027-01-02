/* ---
titulo: Árbol de segmentos persistente
problema: https://cses.fi/problemset/task/1737
original: Range Queries and Copies
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a[]: lista  # 1d list
entrada: |
  4 5
  2 3 1 5
  3 1
  1 1 2 7
  2 1 1 3
  2 2 1 3
  1 2 4 0
salida: |
  10
  6
--- */
// Cambiar una hoja solo crea los nodos del camino hasta ella; el resto se comparte. Copiar una versión es copiar un puntero.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    long long suma;
    Nodo *izq, *der;
};

int n, q;

Nodo* crea(const vector<int>& a, int l, int r) {
    if (r - l == 1) return new Nodo{a[l], nullptr, nullptr};
    int m = (l + r) / 2;
    Nodo *i = crea(a, l, m), *d = crea(a, m, r);
    return new Nodo{i->suma + d->suma, i, d};
}

Nodo* pon(Nodo* v, int l, int r, int k, int x) {
    if (r - l == 1) return new Nodo{x, nullptr, nullptr};
    int m = (l + r) / 2;
    Nodo *i = v->izq, *d = v->der;
    if (k < m) i = pon(i, l, m, k, x);
    else d = pon(d, m, r, k, x);
    return new Nodo{i->suma + d->suma, i, d};
}

long long suma(Nodo* v, int l, int r, int a, int b) {
    if (b <= l || r <= a) return 0;
    if (a <= l && r <= b) return v->suma;
    int m = (l + r) / 2;
    return suma(v->izq, l, m, a, b) + suma(v->der, m, r, a, b);
}

int main() {
    cin >> n >> q;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    vector<Nodo*> version = {crea(a, 0, n)};
    while (q--) {
        int tipo, k, x, y;
        cin >> tipo >> k;
        k--;
        if (tipo == 3) {
            version.push_back(version[k]);
            continue;
        }
        cin >> x >> y;
        if (tipo == 1) version[k] = pon(version[k], 0, n, x - 1, y);
        else cout << suma(version[k], 0, n, x - 1, y) << "\n";
    }
}
