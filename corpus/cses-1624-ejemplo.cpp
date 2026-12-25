/* ---
titulo: Cuatro reinas: vuelta atrás
problema: https://cses.fi/problemset/task/1624
original: Chessboard and Queens
tema: completa
nivel: 2
autor: ejemplo
vistas:
  tablero: rejilla  # crece dos_indices list textos
  col: lista  # 1d list no_enteros
  d1: lista  # 1d list no_enteros
  d2: lista  # 1d list no_enteros
entrada: |
  ....
  ....
  ...*
  ....
salida: |
  1
--- */
// Una reina por fila. En cada una se prueban las columnas que no ataca ninguna de antes; al volver, se quita y se prueba la siguiente. Dos casillas están en la misma
// diagonal si f + c, o f - c, vale lo mismo.
#include <bits/stdc++.h>
using namespace std;

int n, soluciones;
vector<string> tablero;                         // donde hay un * no se puede poner
bool col[20], d1[40], d2[40];

void pon(int f) {
    if (f == n) {
        soluciones++;
        return;
    }
    for (int c = 0; c < n; c++) {
        if (tablero[f][c] == '*' || col[c] || d1[f + c] || d2[f - c + n]) continue;
        col[c] = d1[f + c] = d2[f - c + n] = true;
        tablero[f][c] = 'Q';
        pon(f + 1);
        tablero[f][c] = '.';
        col[c] = d1[f + c] = d2[f - c + n] = false;
    }
}

int main() {
    string fila;
    while (cin >> fila) tablero.push_back(fila);        // en el juez es siempre de 8 × 8
    n = tablero.size();
    pon(0);
    cout << soluciones << "\n";
}
