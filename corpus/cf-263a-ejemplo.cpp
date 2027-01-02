/* ---
titulo: Llevar el uno al centro
problema: https://codeforces.com/problemset/problem/263/A
original: Beautiful Matrix
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  a: rejilla  # 2d dos_indices list
entrada: |
  0 0 0 0 0
  0 0 0 0 1
  0 0 0 0 0
  0 0 0 0 0
  0 0 0 0 0
salida: |
  3
--- */
// Cada cambio de dos filas o de dos columnas vecinas acerca el uno un paso. Basta con ver dónde está y cuánto le falta en cada dirección.
#include <bits/stdc++.h>
using namespace std;

int main() {
    vector<vector<int>> a(5, vector<int>(5));
    int pasos = 0;
    for (int f = 0; f < 5; f++)
        for (int c = 0; c < 5; c++) {
            cin >> a[f][c];
            if (a[f][c] == 1) pasos = abs(f - 2) + abs(c - 2);
        }
    cout << pasos << "\n";
}
