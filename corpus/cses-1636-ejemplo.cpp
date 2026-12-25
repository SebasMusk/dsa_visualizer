/* ---
titulo: Monedas sin importar el orden
problema: https://cses.fi/problemset/task/1636
original: Coin Combinations II
tema: dp
nivel: 2
autor: ejemplo
vistas:
  formas: lista  # 1d list
entrada: |
  3 9
  2 3 5
salida: |
  3
--- */
// Moneda a moneda: al mirar la de valor c, solo se añaden maneras que acaban en ella. Así 2 + 3 y 3 + 2 cuentan una vez.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n, x;
    cin >> n >> x;
    vector<int> formas(x + 1);
    formas[0] = 1;
    for (int i = 0; i < n; i++) {
        int c;
        cin >> c;
        for (int s = c; s <= x; s++)
            formas[s] = (formas[s] + formas[s - c]) % MOD;
    }
    cout << formas[x] << "\n";
}
