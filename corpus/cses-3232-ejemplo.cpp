/* ---
titulo: Torneos según sus grupos
problema: https://cses.fi/problemset/task/3232
original: Tournament Graph Distribution
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
  dp: rejilla  # 2d dos_indices list
  torneos: lista  # 1d list
  fuertes: lista  # 1d list
entrada: |
  4
salida: |
  24
  16
  0
  24
--- */
// En un torneo, los grupos en los que todos se alcanzan se ordenan en fila: los del primero ganan a todos los demás. fuertes[n]: torneos de n con un solo grupo, que son todos menos los que
// tienen un primer grupo más pequeño. Y con k grupos, el primero y k - 1 detrás.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    vector<vector<long long>> c(n + 1, vector<long long>(n + 1)), dp = c;
    vector<long long> torneos(n + 1, 1), fuertes(n + 1);
    for (int i = 0; i <= n; i++) {
        c[i][0] = 1;
        for (int j = 1; j <= i; j++) c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD;
        long long dos = 1;                      // con el jugador i hay i - 1 partidos más
        for (int j = 1; j < i; j++) dos = dos * 2 % MOD;
        if (i) torneos[i] = torneos[i - 1] * dos % MOD;
    }
    for (int m = 1; m <= n; m++) {
        fuertes[m] = torneos[m];
        for (int i = 1; i < m; i++) fuertes[m] = (fuertes[m] + MOD - c[m][i] * fuertes[i] % MOD * torneos[m - i] % MOD) % MOD;
    }
    dp[0][0] = 1;
    for (int k = 1; k <= n; k++) {
        for (int m = k; m <= n; m++)
            for (int i = 1; i <= m; i++) dp[k][m] = (dp[k][m] + c[m][i] * fuertes[i] % MOD * dp[k - 1][m - i]) % MOD;
        cout << dp[k][n] << "\n";
    }
}
