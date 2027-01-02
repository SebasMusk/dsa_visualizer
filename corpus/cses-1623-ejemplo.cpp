/* ---
titulo: Repartir manzanas en dos montones
problema: https://cses.fi/problemset/task/1623
original: Apple Division
tema: completa
nivel: 1
autor: ejemplo
vistas:
  p: lista  # 1d list
entrada: |
  4
  3 2 7 5
salida: |
  1
--- */
// Con 20 manzanas hay un millón de repartos: se prueban todos. Los bits de mask dicen cuáles van al primero.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> p(n);
    for (auto& x : p) cin >> x;
    long long total = accumulate(p.begin(), p.end(), 0LL), mejor = total;
    for (int mask = 0; mask < (1 << n); mask++) {
        long long uno = 0;
        for (int i = 0; i < n; i++)
            if (mask >> i & 1) uno += p[i];
        mejor = min(mejor, abs(total - 2 * uno));
    }
    cout << mejor << "\n";
}
