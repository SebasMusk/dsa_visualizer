/* ---
titulo: Rectas que solo valen en un tramo
problema: https://cses.fi/problemset/task/3430
original: Lines and Queries II
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  pide: rejilla  # 2d list
entrada: |
  6
  1 1 0 0 7
  2 9
  1 -1 9 3 15
  2 3
  2 6
  2 9
salida: |
  NO
  6
  6
  0
--- */
// Li Chao con nodos que se crean cuando hacen falta. Cada recta se reparte entre los tramos que cubre enteros, y en cada uno compite por el
// punto medio: la que pierde baja a la mitad donde aún puede ganar.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long a, b;
    long long en(long long x) const { return a * x + b; }
};
struct Nodo {
    Recta r = {0, LLONG_MIN};                   // sin recta
    Nodo *izq = nullptr, *der = nullptr;
};

void pon(Nodo*& t, Recta r, int a, int b, int l, int d) {
    if (b < l || d < a) return;
    if (!t) t = new Nodo;
    int m = (l + d) / 2;
    if (a <= l && d <= b) {
        if (r.en(m) > t->r.en(m)) swap(r, t->r);
        if (l == d || r.b == LLONG_MIN) return;
        if (r.en(l) > t->r.en(l)) pon(t->izq, r, a, b, l, m);
        if (r.en(d) > t->r.en(d)) pon(t->der, r, a, b, m + 1, d);
        return;
    }
    pon(t->izq, r, a, b, l, m);
    pon(t->der, r, a, b, m + 1, d);
}

int main() {
    Nodo* raiz = nullptr;
    int n, fin = 0;                             // fin: la x más grande por la que se pregunta
    cin >> n;
    vector<array<int, 5>> pide(n);
    for (auto& [que, a, b, l, d] : pide) {
        cin >> que >> a;
        if (que == 1) cin >> b >> l >> d;
        else fin = max(fin, a);
    }
    for (auto [que, a, b, l, d] : pide) {
        if (que == 1) {
            pon(raiz, {a, b}, l, d, 0, fin);
            continue;
        }
        long long mejor = LLONG_MIN;
        int izq = 0, der = fin;
        for (Nodo* t = raiz; t;) {
            mejor = max(mejor, t->r.en(a));
            int m = (izq + der) / 2;
            if (a <= m) t = t->izq, der = m;
            else t = t->der, izq = m + 1;
        }
        if (mejor == LLONG_MIN) cout << "NO\n";
        else cout << mejor << "\n";
    }
}
