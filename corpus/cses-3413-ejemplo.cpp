/* ---
titulo: Cuadrados de una sola letra
problema: https://cses.fi/problemset/task/3413
original: Filled Subgrid Count I
tema: dp
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  dp: rejilla  # 2d dos_indices list
  cuantos: lista  # 1d cuenta list
entrada: |
  4 2
  AABB
  AAAB
  AAAB
  BAAA
salida: |
  15
  5
--- */
// dp[i][j]: el lado del cuadrado más grande de una sola letra que acaba en esa casilla. Si la de arriba, la de la izquierda y la de la esquina tienen la misma, es uno más que
// el menor de los tres. Y ahí acaban tantos cuadrados como mide el lado.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    vector<vector<int>> dp(n, vector<int>(n, 1));
    vector<long long> cuantos(k);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            char c = g[i][j];
            if (i && j && g[i - 1][j] == c && g[i][j - 1] == c && g[i - 1][j - 1] == c)
                dp[i][j] = 1 + min({dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]});
            cuantos[c - 'A'] += dp[i][j];
        }
    for (long long x : cuantos) cout << x << "\n";
}
