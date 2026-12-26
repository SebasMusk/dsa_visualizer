/* ---
titulo: El caballo que pisa todas las casillas
problema: https://cses.fi/problemset/task/1689
original: Knight's Tour
tema: completa
nivel: 3
autor: ejemplo
vistas:
  DF: oculta  # 1d desplaza fija list
  DC: oculta  # 1d desplaza fija list
  tablero: rejilla  # 2d dos_indices filas_enteras list
  sigue: rejilla  # 2d crece list ordena
entrada: |
  1 1
salida: |
  1 20 9 14 3
  10 15 2 19 24
  21 8 23 4 13
  16 11 6 25 18
  7 22 17 12 5
--- */
// Vuelta atrás, eligiendo primero la casilla desde la que quedan menos saltos (regla de Warnsdorff): las
// difíciles, cuanto antes. Con eso casi nunca hay que volver atrás.
#include <bits/stdc++.h>
using namespace std;

const int N = 5;                                // en el juez, 8
const int DF[] = {-2, -2, -1, -1, 1, 1, 2, 2}, DC[] = {-1, 1, -2, 2, -2, 2, -1, 1};
int tablero[N][N];

bool libre(int f, int c) { return 0 <= f && f < N && 0 <= c && c < N && tablero[f][c] == 0; }

int saltos(int f, int c) {
    int hay = 0;
    for (int d = 0; d < 8; d++) hay += libre(f + DF[d], c + DC[d]);
    return hay;
}

bool va(int f, int c, int k) {
    tablero[f][c] = k;
    if (k == N * N) return true;
    vector<array<int, 3>> sigue;                // cuántos saltos quedan desde ella, fila y columna
    for (int d = 0; d < 8; d++) {
        int nf = f + DF[d], nc = c + DC[d];
        if (libre(nf, nc)) sigue.push_back({saltos(nf, nc), nf, nc});
    }
    sort(sigue.begin(), sigue.end());
    for (auto [quedan, nf, nc] : sigue)
        if (va(nf, nc, k + 1)) return true;
    tablero[f][c] = 0;
    return false;
}

int main() {
    int x, y;
    cin >> x >> y;
    va(y - 1, x - 1, 1);
    for (auto& fila : tablero) {
        for (int k : fila) cout << k << " ";
        cout << "\n";
    }
}
