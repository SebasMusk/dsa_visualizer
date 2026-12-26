/* ---
titulo: El triángulo de Pascal
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list recorre_fila
entrada: |
  6
salida: |
  1 6 15 20 15 6 1
--- */
// C(n, k) = C(n-1, k-1) + C(n-1, k): o se coge el último o no.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<vector<long long>> c(n + 1, vector<long long>(n + 1));
    for (int i = 0; i <= n; i++) {
        c[i][0] = 1;
        for (int j = 1; j <= i; j++) c[i][j] = c[i - 1][j - 1] + c[i - 1][j];
    }
    for (long long x : c[n]) cout << x << " ";
    cout << "\n";
}
