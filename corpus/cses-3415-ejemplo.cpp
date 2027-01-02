/* ---
titulo: Cuadrados con todas las letras
problema: https://cses.fi/problemset/task/3415
original: All Letter Subgrid Count I
tema: dp
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  hace: rejilla  # 2d dos_indices list
  lado: rejilla  # 2d dos_indices list
entrada: |
  4 2
  AAAA
  AABA
  AAAA
  BAAA
salida: |
  10
--- */
// Para cada letra, lo que tiene que medir el cuadrado que acaba en una casilla para contenerla: 1 si es ella, y si no, uno más que el menor de los tres vecinos. Hace falta el
// mayor de todas las letras; y a partir de ahí, cualquiera que quepa.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    vector<vector<int>> hace(n, vector<int>(n));        // el mayor de lo que piden las letras vistas
    for (char c = 'A'; c < 'A' + k; c++) {
        vector<vector<int>> lado(n, vector<int>(n, 1e9));
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) {
                if (g[i][j] == c) lado[i][j] = 1;
                else if (i && j) lado[i][j] = 1 + min({lado[i - 1][j], lado[i][j - 1], lado[i - 1][j - 1]});
                hace[i][j] = max(hace[i][j], lado[i][j]);
            }
    }
    long long total = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) total += max(0, min(i, j) + 1 - hace[i][j] + 1);
    cout << total << "\n";
}
