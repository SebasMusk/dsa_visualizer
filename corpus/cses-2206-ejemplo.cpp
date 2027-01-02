/* ---
titulo: La pizza más barata, contando el viaje
problema: https://cses.fi/problemset/task/2206
original: Pizzeria Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  izq: segmentos  # 1d hijos1 list
  der: segmentos  # 1d hijos1 list
entrada: |
  6 3
  8 6 4 5 7 5
  2 2
  1 5 1
  2 2
salida: |
  5
  4
--- */
// Desde la casa k, una pizzería a la izquierda cuesta precio + k - i: el mejor i es el que tiene menor precio - i. Y a la
// derecha, el de menor precio + i. Son dos árboles de mínimos, y la casa se suma o se resta al final.
#include <bits/stdc++.h>
using namespace std;

int n, q, N = 1;
vector<int> izq, der;

void pon(int i, int precio) {
    int p = i + N;
    izq[p] = precio - i;
    der[p] = precio + i;
    for (p /= 2; p >= 1; p /= 2) {
        izq[p] = min(izq[2 * p], izq[2 * p + 1]);
        der[p] = min(der[2 * p], der[2 * p + 1]);
    }
}

int menor(vector<int>& t, int l, int r) {       // en [l, r]
    int res = 1e9;
    for (l += N, r += N + 1; l < r; l /= 2, r /= 2) {
        if (l % 2) res = min(res, t[l++]);
        if (r % 2) res = min(res, t[--r]);
    }
    return res;
}

int main() {
    cin >> n >> q;
    while (N < n + 1) N *= 2;
    izq.assign(2 * N, 1e9);
    der.assign(2 * N, 1e9);
    for (int i = 1; i <= n; i++) {
        int precio;
        cin >> precio;
        pon(i, precio);
    }
    while (q--) {
        int que, k, x;
        cin >> que >> k;
        if (que == 1) {
            cin >> x;
            pon(k, x);
        } else {
            cout << min(menor(izq, 1, k) + k, menor(der, k, n) - k) << "\n";
        }
    }
}
