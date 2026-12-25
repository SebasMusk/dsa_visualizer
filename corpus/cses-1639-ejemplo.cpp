/* ---
titulo: Distancia de edición
problema: https://cses.fi/problemset/task/1639
original: Edit Distance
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
// dp[i][j]: lo que cuesta convertir las i primeras letras de una en las j primeras de la otra. La última letra se quita, se añade, se cambia o, si ya es igual, se deja
// gratis.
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
