/* ---
titulo: Cuatro esquinas con la misma letra
problema: https://cses.fi/problemset/task/3360
original: Corner Subgrid Check
tema: completa
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  quien: rejilla  # 2d dos_indices list
  aqui: lista  # 1d crece list
entrada: |
  4 3
  ABCA
  CBBC
  ABCB
  CCAA
salida: |
  NO
  NO
  NO
--- */
// En cada fila se miran las parejas de columnas que tienen la letra. Si una pareja ya había salido en otra fila, ahí está el rectángulo. Y no
// puede tardar mucho en repetirse: solo hay n(n-1)/2 parejas distintas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    vector<vector<char>> quien(n, vector<char>(n, '-'));    // la última letra que ha tenido esa pareja de columnas
    for (char c = 'A'; c < 'A' + k; c++) {
        bool hay = false;
        for (int i = 0; i < n && !hay; i++) {
            vector<int> aqui;
            for (int j = 0; j < n && !hay; j++) {
                if (g[i][j] != c) continue;
                for (int a : aqui) {
                    if (quien[a][j] == c) hay = true;
                    quien[a][j] = c;
                }
                aqui.push_back(j);
            }
        }
        cout << (hay ? "YES" : "NO") << "\n";
    }
}
