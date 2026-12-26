/* ---
titulo: En cuántas pasadas se recogen
problema: https://cses.fi/problemset/task/3157
original: Collecting Numbers Distribution
tema: dp
nivel: 2
autor: ejemplo
vistas:
  dp: lista  # 1d list
  nuevo: lista  # 1d cuenta list
entrada: |
  5
salida: |
  1
  26
  66
  26
  1
--- */
// Hace falta otra pasada cada vez que i + 1 está a la izquierda de i. Al meter el siguiente número entre
// los que hay: si va detrás de su anterior no cambia nada, y si va delante, una pasada más… Contando los
// huecos sale la tabla de los números de Euler.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n;
    cin >> n;
    vector<long long> dp = {1};                 // dp[k]: con k + 1 pasadas
    for (int i = 2; i <= n; i++) {
        vector<long long> nuevo(i);
        for (int k = 0; k < i; k++) {
            if (k < i - 1) nuevo[k] += (k + 1) * dp[k];
            if (k > 0) nuevo[k] += (i - k) * dp[k - 1];
            nuevo[k] %= MOD;
        }
        dp = nuevo;
    }
    for (long long x : dp) cout << x << "\n";
}
