/* ---
titulo: Visitar todas las ciudades una vez
problema: https://cses.fi/problemset/task/1690
original: Hamiltonian Flights
tema: dp
nivel: 3
autor: ejemplo
vistas:
  entra: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  dp: rejilla  # 2d dos_indices list
entrada: |
  4 6
  1 2
  1 3
  2 3
  3 2
  2 4
  3 4
salida: |
  2
--- */
// dp[mask][v]: caminos que pasan justo por las ciudades de mask y acaban en v. Se llega a v desde otra de mask.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n, m;
    cin >> n >> m;
    vector<vector<int>> entra(n);           // de dónde se llega a cada ciudad
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        entra[b - 1].push_back(a - 1);
    }
    vector<vector<int>> dp(1 << n, vector<int>(n));
    dp[1][0] = 1;
    for (int mask = 2; mask < (1 << n); mask++) {
        if (!(mask & 1)) continue;          // siempre se sale de la primera
        for (int v = 1; v < n; v++) {
            if (!(mask >> v & 1)) continue;
            for (int u : entra[v])
                if (mask >> u & 1) dp[mask][v] = (dp[mask][v] + dp[mask ^ (1 << v)][u]) % MOD;
        }
    }
    cout << dp[(1 << n) - 1][n - 1] << "\n";
}
