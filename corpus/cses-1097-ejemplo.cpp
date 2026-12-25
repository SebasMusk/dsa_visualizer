/* ---
titulo: Quitar de los extremos
problema: https://cses.fi/problemset/task/1097
original: Removal Game
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  dp: rejilla  # 2d dos_indices list seguidos
entrada: |
  5
  4 5 1 3 8
salida: |
  13
--- */
// dp[i][j]: cuánto saca de ventaja el que juega cuando quedan los de i a j. Lo que gana el otro después, se resta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    vector<vector<long long>> dp(n, vector<long long>(n));
    for (int i = n - 1; i >= 0; i--) {
        dp[i][i] = a[i];
        for (int j = i + 1; j < n; j++)
            dp[i][j] = max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1]);
    }
    long long total = accumulate(a.begin(), a.end(), 0LL);
    cout << (total + dp[0][n - 1]) / 2 << "\n";
}
