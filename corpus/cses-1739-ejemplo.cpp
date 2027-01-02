/* ---
titulo: El bosque que cambia: Fenwick en dos dimensiones
problema: https://cses.fi/problemset/task/1739
original: Forest Queries II
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  s: rejilla  # 2d cuenta dos_indices list lowbit1
  bosque: rejilla  # dos_indices list textos
entrada: |
  4 3
  .*..
  *.**
  **..
  ...*
  2 1 1 3 3
  1 2 2
  2 1 1 3 3
salida: |
  5
  6
--- */
// Un Fenwick en el que cada casilla es otro Fenwick: para sumar y para preguntar se salta en filas y en columnas.
#include <bits/stdc++.h>
using namespace std;

int n, q;
vector<vector<int>> s;

void suma(int y, int x, int v) {
    for (int i = y; i <= n; i += i & -i)
        for (int j = x; j <= n; j += j & -j) s[i][j] += v;
}

int hasta(int y, int x) {
    int total = 0;
    for (int i = y; i > 0; i -= i & -i)
        for (int j = x; j > 0; j -= j & -j) total += s[i][j];
    return total;
}

int main() {
    cin >> n >> q;
    s.assign(n + 1, vector<int>(n + 1));
    vector<string> bosque(n);
    for (string& fila : bosque) cin >> fila;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (bosque[i][j] == '*') suma(i + 1, j + 1, 1);
    while (q--) {
        int que, y, x, y2, x2;
        cin >> que >> y >> x;
        if (que == 1) {
            char& c = bosque[y - 1][x - 1];
            suma(y, x, c == '*' ? -1 : 1);
            c = c == '*' ? '.' : '*';
        } else {
            cin >> y2 >> x2;
            cout << hasta(y2, x2) - hasta(y - 1, x2) - hasta(y2, x - 1) + hasta(y - 1, x - 1) << "\n";
        }
    }
}
