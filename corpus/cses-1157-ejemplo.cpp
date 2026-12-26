/* ---
titulo: La rejilla del mex es un XOR
problema: https://cses.fi/problemset/task/1157
original: Mex Grid Queries
tema: bits
nivel: 1
autor: ejemplo
vistas:
  rejilla: rejilla  # 2d cuenta dos_indices list
  vistos: lista  # 1d crece set
entrada: |
  6 4
salida: |
  6
--- */
// El menor número que no está ni a la izquierda ni encima es justo lo que vale una posición del Nim con
// dos montones: el XOR de la fila y la columna, contando desde 0. Rellenando una esquina se ve el dibujo,
// y con la fórmula no hace falta rellenar nada.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int y, x;
    cin >> y >> x;
    cout << ((y - 1) ^ (x - 1)) << "\n";

    const int lado = 8;
    vector<vector<int>> rejilla(lado, vector<int>(lado));
    for (int i = 0; i < lado; i++)
        for (int j = 0; j < lado; j++) {
            set<int> vistos;
            for (int k = 0; k < j; k++) vistos.insert(rejilla[i][k]);
            for (int k = 0; k < i; k++) vistos.insert(rejilla[k][j]);
            while (vistos.count(rejilla[i][j])) rejilla[i][j]++;
        }
}
