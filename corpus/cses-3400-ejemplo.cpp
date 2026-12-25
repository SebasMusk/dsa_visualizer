/* ---
titulo: Cuántas partidas acaban a a b
problema: https://cses.fi/problemset/task/3400
original: Raab Game II
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  piden: rejilla  # 2d list
  dp: rejilla  # 2d dos_indices list
  c: rejilla  # 2d dos_indices list
entrada: |
  3
  4 2 1
  3 0 0
  2 2 1
salida: |
  96
  6
  0
--- */
// El orden del primero da igual: n! maneras. Fijado, el otro es una permutación sin puntos fijos entre las que no empatan. dp[m][a]: permutaciones de m sin puntos fijos con a
// que suben. El último se mete en medio de una que sube, de una que baja, o hace pareja con otro.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

int main() {
    int t, N = 1;
    cin >> t;
    vector<array<int, 3>> piden(t);
    for (auto& [n, a, b] : piden) cin >> n >> a >> b, N = max(N, n);
    vector<vector<int>> dp(N + 1, vector<int>(N + 1)), c = dp;      // c: el triángulo de Pascal
    dp[0][0] = 1;
    for (int m = 2; m <= N; m++)
        for (int a = 1; a < m; a++)
            dp[m][a] = (1LL * a * dp[m - 1][a] + 1LL * (m - a) * dp[m - 1][a - 1] + (m - 1LL) * dp[m - 2][a - 1]) % MOD;
    for (int i = 0; i <= N; i++) {
        c[i][0] = 1;
        for (int j = 1; j <= i; j++) c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD;
    }
    for (auto [n, a, b] : piden) {
        long long res = a + b <= n ? 1LL * c[n][a + b] * dp[a + b][a] % MOD : 0;
        for (int i = 1; i <= n; i++) res = res * i % MOD;
        cout << res << "\n";
    }
}
