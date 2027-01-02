/* ---
titulo: Cuántas galletas salen, con un poco de magia
problema: https://codeforces.com/problemset/problem/670/D1
original: Magic Powder - 1
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  gasta: lista  # 1d list
  tiene: lista  # 1d list
entrada: |
  3 4
  2 1 3
  7 5 8
salida: |
  3
--- */
// ¿Salen c galletas? Se suma lo que falta de cada ingrediente y se mira si la magia lo cubre. Si salen c, también salen menos: búsqueda binaria en la respuesta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n, k;
    cin >> n >> k;
    vector<long long> gasta(n), tiene(n);
    for (auto& x : gasta) cin >> x;
    for (auto& x : tiene) cin >> x;
    auto salen = [&](long long c) {
        long long falta = 0;
        for (int i = 0; i < n; i++) falta += max(0LL, gasta[i] * c - tiene[i]);
        return falta <= k;
    };
    long long lo = 0, hi = 2000;                        // con tan pocos gramos no puede haber más
    while (lo < hi) {
        long long c = (lo + hi + 1) / 2;
        if (salen(c)) lo = c;
        else hi = c - 1;
    }
    cout << lo << "\n";
}
