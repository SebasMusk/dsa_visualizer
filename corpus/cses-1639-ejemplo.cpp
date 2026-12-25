/* ---
titulo: Distancia de edición
problema: https://cses.fi/problemset/task/1639
tema: dp
nivel: 2
autor: ejemplo
vistas:
  dp: rejilla  # 2d dos_indices list
  a: texto  # str texto
  b: texto  # str texto
entrada: |
  gato
  patos
salida: |
  2
--- */
#include <bits/stdc++.h>
using namespace std;

int dp[5005][5005];

int main() {
    string a, b;
    cin >> a >> b;
    int n = a.size(), m = b.size();
    for (int i = 0; i <= n; i++)
        for (int j = 0; j <= m; j++) {
            if (!i || !j) dp[i][j] = i + j;
            else dp[i][j] = min({dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (a[i - 1] != b[j - 1])});
        }
    cout << dp[n][m] << "\n";
}
