/* ---
titulo: Sudoku de 4 × 4
tema: completa
nivel: 2
autor: ejemplo
vistas:
  t: rejilla  # 2d dos_indices filas_enteras list
entrada: |
  0 0 3 0
  3 0 0 2
  0 3 0 0
  4 0 0 3
salida: |
  1 2 3 4
  3 4 1 2
  2 3 4 1
  4 1 2 3
--- */
// Se rellena casilla a casilla. Si en una no cabe nada, la culpa es de una anterior: se vuelve atrás.
#include <bits/stdc++.h>
using namespace std;

int t[4][4];

bool cabe(int f, int c, int x) {
    for (int k = 0; k < 4; k++) {
        if (t[f][k] == x || t[k][c] == x) return false;
        if (t[f / 2 * 2 + k / 2][c / 2 * 2 + k % 2] == x) return false;
    }
    return true;
}

bool resuelve(int casilla) {
    if (casilla == 16) return true;
    int f = casilla / 4, c = casilla % 4;
    if (t[f][c] != 0) return resuelve(casilla + 1);
    for (int x = 1; x <= 4; x++) {
        if (!cabe(f, c, x)) continue;
        t[f][c] = x;
        if (resuelve(casilla + 1)) return true;
        t[f][c] = 0;
    }
    return false;
}

int main() {
    for (auto& fila : t)
        for (int& x : fila) cin >> x;
    resuelve(0);
    for (auto& fila : t) {
        for (int x : fila) cout << x << " ";
        cout << "\n";
    }
}
