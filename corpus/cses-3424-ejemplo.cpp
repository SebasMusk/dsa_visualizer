/* ---
titulo: Filas y columnas que suman todas distinto
problema: https://cses.fi/problemset/task/3424
original: Distinct Sums Grid
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # 2d dos_indices entre_si filas_enteras intercambia list
  fila: lista  # 1d cuenta list
  col: lista  # 1d cuenta list
  veces: mapa  # cuenta map mapa
entrada: |
  4
salida: |
  1 1 1 2
  1 2 3 3
  2 3 3 4
  2 4 4 4
--- */
// Se llena por diagonales, de los más pequeños a los más grandes: así ya casi no se repite ninguna suma. Las que se repitan se arreglan cambiando dos casillas al azar; si con el
// cambio se repiten más, se deshace.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    if (n < 4) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    vector<vector<int>> g(n, vector<int>(n));
    vector<int> fila(n), col(n);                // lo que suma cada una
    int k = 0;
    for (int d = 0; d < 2 * n - 1; d++)
        for (int i = max(0, d - n + 1); i <= min(d, n - 1); i++) {
            g[i][d - i] = k++ / n + 1;
            fila[i] += g[i][d - i];
            col[d - i] += g[i][d - i];
        }
    map<int, int> veces;                        // suma → cuántas filas y columnas la tienen
    int repetidas = 0;
    for (int s : fila) if (++veces[s] > 1) repetidas++;
    for (int s : col) if (++veces[s] > 1) repetidas++;
    auto cambia = [&](int& suma, int cuanto) {
        if (veces[suma]-- > 1) repetidas--;
        suma += cuanto;
        if (++veces[suma] > 1) repetidas++;
    };
    mt19937 azar(7);
    while (repetidas) {
        int a = azar() % n, b = azar() % n, c = azar() % n, d = azar() % n, antes = repetidas;
        for (int vez : {0, 1}) {
            int dif = g[c][d] - g[a][b];
            swap(g[a][b], g[c][d]);
            cambia(fila[a], dif);
            cambia(fila[c], -dif);
            cambia(col[b], dif);
            cambia(col[d], -dif);
            if (vez == 0 && repetidas <= antes) break;                  // no ha ido a peor: se queda
        }
    }
    for (auto& f : g) {
        for (int x : f) cout << x << " ";
        cout << "\n";
    }
}
