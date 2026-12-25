/* ---
titulo: Cuatro reinas: vuelta atrás
problema: https://cses.fi/problemset/task/1624
tema: completa
nivel: 2
autor: ejemplo
vistas:
  tablero: rejilla  # dos_indices list textos
  col: lista  # 1d list no_enteros
  d1: lista  # 1d list no_enteros
  d2: lista  # 1d list no_enteros
entrada: |
  4
salida: |
  2
--- */
#include <bits/stdc++.h>
using namespace std;

int n, soluciones;
vector<string> tablero;
bool col[20], d1[40], d2[40];

void pon(int f) {
    if (f == n) {
        soluciones++;
        return;
    }
    for (int c = 0; c < n; c++) {
        if (col[c] || d1[f + c] || d2[f - c + n]) continue;
        col[c] = d1[f + c] = d2[f - c + n] = true;
        tablero[f][c] = 'Q';
        pon(f + 1);
        tablero[f][c] = '.';
        col[c] = d1[f + c] = d2[f - c + n] = false;
    }
}

int main() {
    cin >> n;
    tablero.assign(n, string(n, '.'));
    pon(0);
    cout << soluciones << "\n";
}
