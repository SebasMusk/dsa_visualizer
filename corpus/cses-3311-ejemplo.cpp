/* ---
titulo: Volver a pintar una rejilla
problema: https://cses.fi/problemset/task/3311
original: Grid Coloring I
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
entrada: |
  3 4
  AABB
  CCDD
  ABCD
salida: |
  BCAC
  DACA
  BCAC
--- */
// Como en un tablero de ajedrez: en las casillas blancas solo se usan A y B, y en las negras, C y D. Así dos vecinas
// nunca coinciden, y en cada una siempre queda un color distinto del que tenía.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto& fila : g) cin >> fila;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < m; j++) {
            if ((i + j) % 2 == 0) g[i][j] = g[i][j] == 'A' ? 'B' : 'A';
            else g[i][j] = g[i][j] == 'C' ? 'D' : 'C';
        }
    for (auto& fila : g) cout << fila << "\n";
}
