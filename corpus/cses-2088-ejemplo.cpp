/* ---
titulo: Partir una lista pagando lo que suma: Knuth
problema: https://cses.fi/problemset/task/2088
original: Knuth Division
tema: dp
nivel: 3
autor: ejemplo
vistas:
  suma: lista  # 1d cuenta list
  coste: rejilla  # 2d dos_indices list
  corte: rejilla  # 2d dos_indices list seguidos
entrada: |
  5
  2 7 3 2 5
salida: |
  43
--- */
// coste[l][r]: lo mínimo para partir a[l..r) en piezas de uno. Partirlo cuesta lo que suma, se corte por donde se corte.
// El mejor corte de un tramo está entre los de sus dos tramos con uno menos: con eso casi no hay que buscar.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> suma(n + 1);
    for (int i = 1; i <= n; i++) {
        cin >> suma[i];
        suma[i] += suma[i - 1];
    }
    vector<vector<long long>> coste(n + 1, vector<long long>(n + 1));
    vector<vector<int>> corte(n + 1, vector<int>(n + 1));
    for (int i = 0; i < n; i++) corte[i][i + 1] = i;
    for (int largo = 2; largo <= n; largo++)
        for (int l = 0; l + largo <= n; l++) {
            int r = l + largo;
            coste[l][r] = LLONG_MAX;
            for (int k = max(l + 1, corte[l][r - 1]); k <= min(r - 1, corte[l + 1][r]); k++) {
                long long c = coste[l][k] + coste[k][r] + suma[r] - suma[l];
                if (c < coste[l][r]) {
                    coste[l][r] = c;
                    corte[l][r] = k;
                }
            }
        }
    cout << coste[0][n] << "\n";
}
