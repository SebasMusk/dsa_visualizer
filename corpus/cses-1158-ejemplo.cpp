/* ---
titulo: Mochila
problema: https://cses.fi/problemset/task/1158
original: Book Shop
tema: dp
nivel: 2
autor: ejemplo
vistas:
  h: lista  # 1d list
  s: lista  # 1d list
  dp: rejilla  # 2d dos_indices list
entrada: |
  4 10
  4 8 5 3
  5 12 8 1
salida: |
  13
--- */
// dp[i][j]: lo más que se consigue con los i primeros libros y j monedas. El libro i se deja (lo mismo que sin él) o se compra: entonces quedan j menos su precio para los
// de antes.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, W;
    cin >> n >> W;
    vector<int> h(n), s(n);
    for (int& x : h) cin >> x;
    for (int& x : s) cin >> x;
    vector<vector<int>> dp(n + 1, vector<int>(W + 1));
    for (int i = 1; i <= n; i++)
        for (int j = 0; j <= W; j++) {
            dp[i][j] = dp[i - 1][j];
            if (j >= h[i - 1]) dp[i][j] = max(dp[i][j], dp[i - 1][j - h[i - 1]] + s[i - 1]);
        }
    cout << dp[n][W] << "\n";
}
