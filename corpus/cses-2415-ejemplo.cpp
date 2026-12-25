/* ---
titulo: Grafos en los que de cada uno sale una flecha
problema: https://cses.fi/problemset/task/2415
original: Functional Graph Distribution
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
  ciclos: rejilla  # 2d dos_indices list
  pot: lista  # 1d list
entrada: |
  4
salida: |
  142
  95
  18
  1
--- */
// Se decide cuáles están en los ciclos: m de los n. Esos forman una permutación, con k ciclos (números de Stirling), y los demás cuelgan de ellos: hay m · n^(n-m-1) bosques con m raíces
// fijas.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    vector<vector<long long>> c(n + 1, vector<long long>(n + 1)), ciclos = c;
    vector<long long> pot(n + 1, 1);
    for (int i = 0; i <= n; i++) {
        if (i) pot[i] = pot[i - 1] * n % MOD;
        c[i][0] = 1;
        for (int j = 1; j <= i; j++) c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD;
    }
    ciclos[0][0] = 1;                           // el nuevo, en un ciclo propio o detrás de cualquiera
    for (int m = 1; m <= n; m++)
        for (int k = 1; k <= m; k++) ciclos[m][k] = (ciclos[m - 1][k - 1] + (m - 1) * ciclos[m - 1][k]) % MOD;
    for (int k = 1; k <= n; k++) {
        long long total = 0;
        for (int m = k; m <= n; m++) {
            long long bosques = m == n ? 1 : m * pot[n - m - 1] % MOD;
            total = (total + c[n][m] * bosques % MOD * ciclos[m][k]) % MOD;
        }
        cout << total << "\n";
    }
}
