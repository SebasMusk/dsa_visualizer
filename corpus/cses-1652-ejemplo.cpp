/* ---
titulo: Árboles en un rectángulo del bosque
problema: https://cses.fi/problemset/task/1652
original: Forest Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  bosque: rejilla  # dos_indices list textos
  pre: rejilla  # 2d dos_indices list
entrada: |
  4 3
  .*..
  *.**
  **..
  ****
  2 2 3 4
  3 1 3 1
  1 1 2 2
salida: |
  3
  1
  2
--- */
// pre[i][j]: los que hay en el rectángulo desde la esquina. Cualquier otro sale sumando y restando cuatro.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<string> bosque(n);
    for (auto& fila : bosque) cin >> fila;
    vector<vector<int>> pre(n + 1, vector<int>(n + 1));
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++)
            pre[i][j] = pre[i - 1][j] + pre[i][j - 1] - pre[i - 1][j - 1] + (bosque[i - 1][j - 1] == '*');
    while (q--) {
        int y1, x1, y2, x2;
        cin >> y1 >> x1 >> y2 >> x2;
        cout << pre[y2][x2] - pre[y1 - 1][x2] - pre[y2][x1 - 1] + pre[y1 - 1][x1 - 1] << "\n";
    }
}
