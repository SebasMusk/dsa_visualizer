/* ---
titulo: La rejilla del menor que falta
problema: https://cses.fi/problemset/task/3419
original: Mex Grid Construction
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  rejilla: rejilla  # 2d dos_indices filas_enteras list
  vistos: lista  # 1d crece set
entrada: |
  4
salida: |
  0 1 2 3
  1 0 3 2
  2 3 0 1
  3 2 1 0
--- */
// En cada casilla va el menor número que no está ni a su izquierda ni por encima. Se rellena en orden, buscándolo.
// (Fíjate en el dibujo: sale siempre i xor j.)
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<vector<int>> rejilla(n, vector<int>(n));
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            set<int> vistos;
            for (int k = 0; k < j; k++) vistos.insert(rejilla[i][k]);
            for (int k = 0; k < i; k++) vistos.insert(rejilla[k][j]);
            int x = 0;
            while (vistos.count(x)) x++;
            rejilla[i][j] = x;
        }
    for (auto& fila : rejilla) {
        for (int x : fila) cout << x << " ";
        cout << "\n";
    }
}
