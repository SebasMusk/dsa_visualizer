/* ---
titulo: Una espiral de números
problema: https://cses.fi/problemset/task/1071
original: Number Spiral
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  2 3
  1 1
  4 2
  3 4
salida: |
  8
  1
  15
  12
--- */
// La casilla está en el borde de un cuadrado de lado k = max(fila, columna), que acaba en k². Desde ahí se retrocede
// lo que falte: según k sea par o impar, el borde se recorre en un sentido o en el otro.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long fila, columna;
        cin >> fila >> columna;
        long long k = max(fila, columna), empieza = (k - 1) * (k - 1);
        long long pasos;
        if (k % 2 == 0) pasos = fila > columna ? 2 * k - columna : fila;
        else pasos = columna > fila ? 2 * k - fila : columna;
        cout << empieza + pasos << "\n";
    }
}
