/* ---
titulo: El camino con la palabra más pequeña
problema: https://cses.fi/problemset/task/3359
original: Minimal Grid Path
tema: dp
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  sigue: rejilla  # 2d dos_indices list
entrada: |
  4
  AACA
  BABC
  ABDA
  AACA
salida: |
  AAABACA
--- */
// Se avanza por diagonales con todas las casillas empatadas a la vez: de las que se alcanzan en un paso, solo siguen las
// que tienen la letra menor. Así nunca hace falta comparar palabras enteras.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<string> g(n);
    for (auto& fila : g) cin >> fila;
    vector<vector<bool>> sigue(n, vector<bool>(n));
    sigue[0][0] = true;
    string palabra(1, g[0][0]);
    for (int d = 1; d <= 2 * n - 2; d++) {
        char menor = 'Z';
        for (int i = max(0, d - n + 1); i <= min(d, n - 1); i++) {
            int j = d - i;
            if ((i && sigue[i - 1][j]) || (j && sigue[i][j - 1])) menor = min(menor, g[i][j]);
        }
        palabra += menor;
        for (int i = max(0, d - n + 1); i <= min(d, n - 1); i++) {
            int j = d - i;
            if (((i && sigue[i - 1][j]) || (j && sigue[i][j - 1])) && g[i][j] == menor) sigue[i][j] = true;
        }
    }
    cout << palabra << "\n";
}
