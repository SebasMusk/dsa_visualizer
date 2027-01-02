/* ---
titulo: Jugadores de dos filas, sin repetir fila
problema: https://codeforces.com/problemset/problem/1195/C
original: Basketball Exercise
tema: dp
nivel: 2
autor: ejemplo
vistas:
  h: rejilla  # 2d dos_indices list
  d: rejilla  # 2d dos_indices list
entrada: |
  5
  4 7 1 6 3
  5 2 8 9 1
salida: |
  27
--- */
// d[f][i]: lo más que suman los elegidos de las i primeras columnas si el último es de la fila f. O el de la columna i no se coge, o el anterior era de la otra fila.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<vector<long long>> h(2, vector<long long>(n + 1)), d(2, vector<long long>(n + 1));
    for (int f = 0; f < 2; f++)
        for (int i = 1; i <= n; i++) cin >> h[f][i];
    for (int i = 1; i <= n; i++)
        for (int f = 0; f < 2; f++) d[f][i] = max(d[f][i - 1], d[1 - f][i - 1] + h[f][i]);
    cout << max(d[0][n], d[1][n]) << "\n";
}
