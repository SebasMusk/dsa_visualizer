/* ---
titulo: Subsecuencia común más larga
problema: https://cses.fi/problemset/task/3403
original: Longest Common Subsequence
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  b: lista  # 1d list
  dp: rejilla  # 2d dos_indices list
  comun: lista  # 1d crece list revuelve
entrada: |
  6 5
  3 1 3 2 7 4
  1 5 3 7 4
salida: |
  4
  1 3 7 4
--- */
// Si los últimos son iguales, se emparejan; si no, sobra uno de los dos. Luego se desanda para saber cuáles eran.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<int> a(n), b(m);
    for (int& x : a) cin >> x;
    for (int& x : b) cin >> x;
    vector<vector<int>> dp(n + 1, vector<int>(m + 1));
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            if (a[i - 1] == b[j - 1]) dp[i][j] = dp[i - 1][j - 1] + 1;
            else dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]);
        }
    }
    vector<int> comun;
    int i = n, j = m;
    while (i > 0 && j > 0) {
        if (a[i - 1] == b[j - 1]) {
            comun.push_back(a[i - 1]);
            i--, j--;
        } else if (dp[i - 1][j] >= dp[i][j - 1]) i--;
        else j--;
    }
    reverse(comun.begin(), comun.end());
    cout << comun.size() << "\n";
    for (int x : comun) cout << x << " ";
    cout << "\n";
}
