/* ---
titulo: Cubrir un tablero con fichas de dominó
problema: https://cses.fi/problemset/task/2181
original: Counting Tilings
tema: dp
nivel: 3
autor: ejemplo
vistas:
  dp: lista  # 1d list
  sig: lista  # 1d list
entrada: |
  3 4
salida: |
  11
--- */
// Casilla a casilla. Los bits de mask dicen qué casillas de la frontera ya están tapadas por una ficha de antes.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n, m;
    cin >> n >> m;
    vector<int> dp(1 << n);
    dp[0] = 1;
    for (int j = 0; j < m; j++) {
        for (int i = 0; i < n; i++) {
            vector<int> sig(1 << n);
            for (int mask = 0; mask < (1 << n); mask++) {
                if (dp[mask] == 0) continue;
                auto suma = [&](int otra) { sig[otra] = (sig[otra] + dp[mask]) % MOD; };
                if (mask >> i & 1) suma(mask ^ (1 << i));                       // ya estaba tapada
                else {
                    suma(mask | (1 << i));                                      // ficha tumbada, hacia la columna siguiente
                    if (i + 1 < n && !(mask >> (i + 1) & 1)) suma(mask | (1 << (i + 1)));      // ficha de pie
                }
            }
            dp = sig;
        }
    }
    cout << dp[0] << "\n";
}
