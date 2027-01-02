/* ---
titulo: Tabla dispersa: mínimos que no cambian
problema: https://cses.fi/problemset/task/1647
original: Static Range Minimum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  tabla: cubetas  # 2d_desigual crece dos_indices list no_nodos recorre_fila
entrada: |
  8 4
  3 2 4 5 1 1 5 3
  2 4
  5 6
  1 8
  3 3
salida: |
  2
  1
  1
  4
--- */
// tabla[k][i]: el mínimo de los 2^k que empiezan en i. Dos trozos que se pisan cubren cualquier rango.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<vector<int>> tabla(1, vector<int>(n));
    for (int& x : tabla[0]) cin >> x;
    for (int k = 1; (1 << k) <= n; k++) {
        tabla.push_back(vector<int>(n - (1 << k) + 1));
        for (int i = 0; i + (1 << k) <= n; i++)
            tabla[k][i] = min(tabla[k - 1][i], tabla[k - 1][i + (1 << (k - 1))]);
    }
    while (q--) {
        int a, b;
        cin >> a >> b;
        a--;                                // el rango es [a, b)
        int k = __lg(b - a);
        cout << min(tabla[k][a], tabla[k][b - (1 << k)]) << "\n";
    }
}
