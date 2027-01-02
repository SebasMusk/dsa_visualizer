/* ---
titulo: Una matriz en espiral
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  m: rejilla  # 2d dos_indices filas_enteras list
entrada: |
  5
salida: |
  1 2 3 4 5
  16 17 18 19 6
  15 24 25 20 7
  14 23 22 21 8
  13 12 11 10 9
--- */
// Se va dando la vuelta por el borde, y el borde se encoge después de cada lado.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<vector<int>> m(n, vector<int>(n));
    int arriba = 0, abajo = n - 1, izq = 0, der = n - 1, k = 1;
    while (arriba <= abajo && izq <= der) {
        for (int j = izq; j <= der; j++) m[arriba][j] = k++;
        arriba++;
        for (int i = arriba; i <= abajo; i++) m[i][der] = k++;
        der--;
        if (arriba <= abajo) {
            for (int j = der; j >= izq; j--) m[abajo][j] = k++;
            abajo--;
        }
        if (izq <= der) {
            for (int i = abajo; i >= arriba; i--) m[i][izq] = k++;
            izq++;
        }
    }
    for (auto& fila : m) {
        for (int x : fila) cout << x << " ";
        cout << "\n";
    }
}
