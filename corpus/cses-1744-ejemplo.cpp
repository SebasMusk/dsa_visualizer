/* ---
titulo: Cortar un rectángulo en cuadrados
problema: https://cses.fi/problemset/task/1744
original: Rectangle Cutting
tema: dp
nivel: 2
autor: ejemplo
vistas:
  cortes: rejilla  # 2d dos_indices list
entrada: |
  3 5
salida: |
  3
--- */
// Un rectángulo a × b que no es cuadrado se corta en dos por algún sitio: se prueban todos los cortes.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int a, b;
    cin >> a >> b;
    vector<vector<int>> cortes(a + 1, vector<int>(b + 1, 1e9));
    for (int i = 1; i <= a; i++) {
        for (int j = 1; j <= b; j++) {
            if (i == j) cortes[i][j] = 0;
            for (int k = 1; k < i; k++) cortes[i][j] = min(cortes[i][j], cortes[k][j] + cortes[i - k][j] + 1);
            for (int k = 1; k < j; k++) cortes[i][j] = min(cortes[i][j], cortes[i][k] + cortes[i][j - k] + 1);
        }
    }
    cout << cortes[a][b] << "\n";
}
