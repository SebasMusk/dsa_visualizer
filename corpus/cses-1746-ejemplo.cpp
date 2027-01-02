/* ---
titulo: Rellenar los huecos de una lista
problema: https://cses.fi/problemset/task/1746
original: Array Description
tema: dp
nivel: 2
autor: ejemplo
vistas:
  dp: rejilla  # 2d dos_indices list
entrada: |
  6 5
  0 2 0 0 4 0
salida: |
  27
--- */
// dp[i][x]: maneras de rellenar hasta i si en i va x. El anterior solo puede ser x - 1, x o x + 1.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n, m;
    cin >> n >> m;
    vector<vector<long long>> dp(n, vector<long long>(m + 2));      // las columnas 0 y m + 1, siempre a cero
    for (int i = 0; i < n; i++) {
        int a;
        cin >> a;
        for (int x = 1; x <= m; x++) {
            if (a != 0 && a != x) continue;
            if (i == 0) dp[i][x] = 1;
            else dp[i][x] = (dp[i - 1][x - 1] + dp[i - 1][x] + dp[i - 1][x + 1]) % MOD;
        }
    }
    long long total = 0;
    for (int x = 1; x <= m; x++) total += dp[n - 1][x];
    cout << total % MOD << "\n";
}
