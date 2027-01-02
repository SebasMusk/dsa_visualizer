/* ---
titulo: Cuántos grupos tienen máximo común divisor k
problema: https://cses.fi/problemset/task/3161
original: GCD Subsets
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  veces: lista  # 1d cuenta list
  pot: lista  # 1d list
  grupos: lista  # 1d list
entrada: |
  6
  6 4 2 3 6 5
salida: |
  43 11 4 1 1 3
--- */
// De los múltiplos de k salen 2^c - 1 grupos, y su máximo común divisor es k o un múltiplo suyo. Empezando
// por el k más grande, esos otros ya se saben, y se restan.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    vector<int> veces(n + 1);
    vector<long long> pot(n + 1, 1), grupos(n + 1);
    for (int i = 1; i <= n; i++) {
        int v;
        cin >> v;
        veces[v]++;
        pot[i] = pot[i - 1] * 2 % MOD;
    }
    for (int k = n; k >= 1; k--) {
        int c = 0;
        for (int m = k; m <= n; m += k) c += veces[m];
        grupos[k] = pot[c] - 1;
        for (int m = 2 * k; m <= n; m += k) grupos[k] -= grupos[m];
        grupos[k] = (grupos[k] % MOD + MOD) % MOD;
    }
    for (int k = 1; k <= n; k++) cout << grupos[k] << " ";
    cout << "\n";
}
