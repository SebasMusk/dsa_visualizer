/* ---
titulo: Rectángulos con el borde de una sola letra
problema: https://cses.fi/problemset/task/3418
original: Border Subgrid Count II
tema: completa
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  cuantos: lista  # 1d cuenta list
  igual: lista  # 1d list no_enteros
entrada: |
  4 2
  AAAB
  ABAB
  AAAB
  BBBB
salida: |
  21
  20
--- */
// Con la fila de arriba y la de abajo fijas, se va por las columnas mientras las dos filas tengan la misma letra. De ellas sirven de lado las que la tienen también en todo lo de
// en medio; con s de esas en un trozo salen s(s+1)/2 rectángulos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    vector<long long> cuantos(k);
    for (int arriba = 0; arriba < n; arriba++) {
        vector<bool> igual(n, true);            // ¿la columna tiene la misma letra de arriba a abajo?
        for (int abajo = arriba; abajo < n; abajo++) {
            int lados = 0;
            for (int j = 0; j < n; j++) {
                char c = g[arriba][j];
                igual[j] = igual[j] && g[abajo][j] == c;
                if (g[abajo][j] != c || (j && c != g[arriba][j - 1])) lados = 0;
                if (igual[j]) cuantos[c - 'A'] += ++lados;
            }
        }
    }
    for (long long x : cuantos) cout << x << "\n";
}
