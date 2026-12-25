/* ---
titulo: Rectángulos con las cuatro esquinas negras
problema: https://cses.fi/problemset/task/2137
original: Corner Subgrid Count
tema: bits
nivel: 2
autor: ejemplo
vistas:
  fila: lista  # list textos
entrada: |
  4
  1011
  0110
  1111
  1010
salida: |
  6
--- */
// Para dos filas, las columnas en las que las dos tienen un 1 se pueden combinar de dos en dos. Con cada fila en un bitset, contarlas es un
// & y un count: de 64 en 64 columnas.
#include <bits/stdc++.h>
using namespace std;

const int N = 5;                                // en el juez, 3000

int main() {
    int n;
    cin >> n;
    vector<bitset<N>> fila(n);
    for (auto& f : fila) cin >> f;
    long long total = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++) {
            long long c = (fila[i] & fila[j]).count();
            total += c * (c - 1) / 2;
        }
    cout << total << "\n";
}
