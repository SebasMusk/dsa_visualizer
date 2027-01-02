/* ---
titulo: De cuántas maneras se parten en dos grupos iguales
problema: https://cses.fi/problemset/task/1093
original: Two Sets II
tema: dp
nivel: 2
autor: ejemplo
vistas:
  formas: lista  # 1d list
entrada: |
  7
salida: |
  4
--- */
// formas[s]: de cuántas maneras suman s algunos de los números ya vistos. Cada reparto sale dos veces: se
// deja n en un lado fijo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n;
    cin >> n;
    int total = n * (n + 1) / 2;
    if (total % 2 == 1) {
        cout << 0 << "\n";
        return 0;
    }
    int mitad = total / 2;
    vector<int> formas(mitad + 1);
    formas[0] = 1;
    for (int x = 1; x < n; x++)
        for (int s = mitad; s >= x; s--) formas[s] = (formas[s] + formas[s - x]) % MOD;
    cout << formas[mitad] << "\n";
}
