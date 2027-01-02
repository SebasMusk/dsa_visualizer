/* ---
titulo: Una rejilla con tantas marcas por fila y por columna
problema: https://cses.fi/problemset/task/2432
original: Grid Puzzle I
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  fila: lista  # 1d list
  falta: lista  # 1d list
  g: rejilla  # dos_indices list textos
  pq: prioridad  # 2d heap mengua parejas
entrada: |
  4
  2 1 3 2
  3 1 2 2
salida: |
  X..X
  ..X.
  X.XX
  XX..
--- */
// Fila a fila, las marcas van a las columnas a las que más les faltan. Si a alguna fila no le llegan las columnas, o al final a una columna le falta, no se puede de ninguna manera.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> fila(n), falta(n);
    for (auto& x : fila) cin >> x;
    for (auto& x : falta) cin >> x;
    vector<string> g(n, string(n, '.'));
    bool bien = true;
    for (int f = 0; f < n; f++) {
        priority_queue<pair<int, int>> pq;              // {lo que le falta, columna}
        for (int c = 0; c < n; c++) pq.push({falta[c], c});
        for (int k = 0; k < fila[f]; k++) {
            auto [cuantas, c] = pq.top();
            pq.pop();
            if (cuantas == 0) bien = false;
            g[f][c] = 'X';
            falta[c]--;
        }
    }
    for (int x : falta)
        if (x != 0) bien = false;
    if (!bien) cout << "-1\n";
    else
        for (auto& s : g) cout << s << "\n";
}
