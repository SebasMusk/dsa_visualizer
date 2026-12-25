/* ---
titulo: Filas sin demasiados iguales seguidos
problema: https://codeforces.com/problemset/problem/118/D
original: Caesar's Legions
tema: dp
nivel: 3
autor: ejemplo
vistas:
  formas: rejilla  # 2d dos_indices list
entrada: |
  3 4 2 2
salida: |
  18
--- */
// formas[a][b][c]: filas con a soldados y b jinetes que acaban en un bloque de soldados (c = 0) o de jinetes (c = 1).
// El último bloque mide de 1 a k, y lo de antes tiene que acabar en el otro tipo.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 100000000;

int main() {
    int n1, n2, k1, k2;
    cin >> n1 >> n2 >> k1 >> k2;
    vector<vector<array<int, 2>>> formas(n1 + 1, vector<array<int, 2>>(n2 + 1));
    formas[0][0] = {1, 1};
    for (int a = 0; a <= n1; a++)
        for (int b = 0; b <= n2; b++) {
            auto& [soldado, jinete] = formas[a][b];
            for (int l = 1; l <= min(a, k1); l++) soldado = (soldado + formas[a - l][b][1]) % MOD;
            for (int l = 1; l <= min(b, k2); l++) jinete = (jinete + formas[a][b - l][0]) % MOD;
        }
    cout << (formas[n1][n2][0] + formas[n1][n2][1]) % MOD << "\n";
}
