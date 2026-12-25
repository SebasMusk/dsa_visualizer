/* ---
titulo: Cadenas que contienen un trozo dado
problema: https://cses.fi/problemset/task/1112
original: Required Substring
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  p: texto  # str texto
  sig: rejilla  # 2d dos_indices filas_ajenas list recorre_fila salta2
  dp: lista  # 1d list
  otra: lista  # 1d list
entrada: |
  4
  ABA
salida: |
  52
--- */
// Al escribir letra a letra basta saber cuántas del principio del trozo se llevan seguidas (KMP). dp[j] dice de cuántas maneras se
// llevan j; con las m ya está dentro, y lo que venga detrás da igual.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int n;
    string p;
    cin >> n >> p;
    int m = p.size();
    vector<array<int, 26>> sig(m + 1);          // sig[j][c]: llevando j, cuántas se llevan al escribir c
    for (int j = 0, borde = 0; j < m; j++) {
        if (j) {
            sig[j] = sig[borde];                // con una letra que no toca, como si se llevara solo el borde
            borde = sig[borde][p[j] - 'A'];
        }
        sig[j][p[j] - 'A'] = j + 1;
    }
    sig[m].fill(m);
    vector<int> dp(m + 1);
    dp[0] = 1;
    for (int i = 0; i < n; i++) {
        vector<int> otra(m + 1);
        for (int j = 0; j <= m; j++)
            for (int k : sig[j]) otra[k] = (otra[k] + dp[j]) % MOD;
        dp = otra;
    }
    cout << dp[m] << "\n";
}
