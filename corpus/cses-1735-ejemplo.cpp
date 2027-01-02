/* ---
titulo: Árbol de segmentos perezoso
problema: https://cses.fi/problemset/task/1735
original: Range Updates and Sums
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # 1d cuenta hijos1 list
  sumar: lista  # 1d cuenta list
  poner: lista  # 1d cuenta list
entrada: |
  4 4
  2 3 1 5
  1 1 4 2
  3 2 3
  2 1 2 7
  3 2 4
salida: |
  8
  17
--- */
// Un cambio que cubre un nodo entero se apunta ahí y no baja hasta que haga falta: poner[v] y sumar[v] son lo pendiente.
#include <bits/stdc++.h>
using namespace std;

int n, q;
vector<long long> t, sumar, poner;          // poner = 0: nada pendiente

void aplica(int v, int l, int r, int tipo, long long x) {
    if (tipo == 1) {
        t[v] += x * (r - l);
        if (poner[v]) poner[v] += x;
        else sumar[v] += x;
    } else {
        t[v] = x * (r - l);
        poner[v] = x;
        sumar[v] = 0;
    }
}

void baja(int v, int l, int r) {
    int m = (l + r) / 2;
    for (auto [h, a, b] : {tuple(2 * v, l, m), tuple(2 * v + 1, m, r)}) {
        if (poner[v]) aplica(h, a, b, 2, poner[v]);
        if (sumar[v]) aplica(h, a, b, 1, sumar[v]);
    }
    poner[v] = sumar[v] = 0;
}

void cambia(int v, int l, int r, int a, int b, int tipo, long long x) {
    if (b <= l || r <= a) return;
    if (a <= l && r <= b) return aplica(v, l, r, tipo, x);
    baja(v, l, r);
    int m = (l + r) / 2;
    cambia(2 * v, l, m, a, b, tipo, x);
    cambia(2 * v + 1, m, r, a, b, tipo, x);
    t[v] = t[2 * v] + t[2 * v + 1];
}

long long suma(int v, int l, int r, int a, int b) {
    if (b <= l || r <= a) return 0;
    if (a <= l && r <= b) return t[v];
    baja(v, l, r);
    int m = (l + r) / 2;
    return suma(2 * v, l, m, a, b) + suma(2 * v + 1, m, r, a, b);
}

int main() {
    cin >> n >> q;
    t.resize(4 * n);
    sumar.resize(4 * n);
    poner.resize(4 * n);
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        cambia(1, 0, n, i, i + 1, 2, x);
    }
    while (q--) {
        int tipo, a, b;
        long long x;
        cin >> tipo >> a >> b;
        if (tipo == 3) cout << suma(1, 0, n, a - 1, b) << "\n";
        else {
            cin >> x;
            cambia(1, 0, n, a - 1, b, tipo, x);
        }
    }
}
