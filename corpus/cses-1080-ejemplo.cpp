/* ---
titulo: De cuántas maneras se borra todo, de dos en dos
problema: https://cses.fi/problemset/task/1080
original: Empty String
tema: dp
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  dp: rejilla  # 2d dos_indices list seguidos
  c: rejilla  # 2d dos_indices list
entrada: |
  abbaaa
salida: |
  5
--- */
// dp[l][r]: maneras de borrar ese trozo. La primera letra se va con alguna igual, la de m: antes hay que borrar lo de en medio, y lo de detrás va aparte. Las dos partes se pueden
// mezclar en cualquier orden: un número combinatorio.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<vector<long long>> dp(n + 2, vector<long long>(n + 1)), c(n + 1, vector<long long>(n + 1));
    for (int i = 0; i <= n; i++) {
        c[i][0] = 1;
        for (int j = 1; j <= i; j++) c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD;
    }
    for (int i = 0; i <= n; i++) dp[i][i] = 1;  // dp[l][r]: de l a r - 1. Vacío, una manera: no hacer nada
    for (int largo = 2; largo <= n; largo += 2)
        for (int l = 0; l + largo <= n; l++) {
            int r = l + largo;
            for (int m = l + 1; m < r; m += 2)
                if (s[l] == s[m]) {
                    long long juntas = dp[l + 1][m] * dp[m + 1][r] % MOD;
                    dp[l][r] = (dp[l][r] + juntas * c[largo / 2][(m - l + 1) / 2]) % MOD;
                }
        }
    cout << dp[0][n] << "\n";
}
