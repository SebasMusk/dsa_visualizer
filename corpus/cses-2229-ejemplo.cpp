/* ---
titulo: Cuántas permutaciones tienen k inversiones
problema: https://cses.fi/problemset/task/2229
original: Permutation Inversions
tema: dp
nivel: 2
autor: ejemplo
vistas:
  dp: lista  # 1d list
  nuevo: lista  # 1d list
entrada: |
  5 4
salida: |
  20
--- */
// Al meter el número i entre los i - 1 anteriores, que son menores, se crean de 0 a i - 1 inversiones,
// según dónde se ponga. dp[k] nuevo es la suma de los i últimos dp hasta k: una ventana que se desliza.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n, k;
    cin >> n >> k;
    vector<int> dp(k + 1);
    dp[0] = 1;
    for (int i = 2; i <= n; i++) {
        vector<int> nuevo(k + 1);
        long long ventana = 0;
        for (int j = 0; j <= k; j++) {
            ventana += dp[j];
            if (j >= i) ventana -= dp[j - i];
            nuevo[j] = ventana % MOD;
        }
        dp = nuevo;
    }
    cout << dp[k] << "\n";
}
