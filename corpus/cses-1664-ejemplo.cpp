/* ---
titulo: Películas que caben en un rato
problema: https://cses.fi/problemset/task/1664
original: Movie Festival Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  salto: rejilla  # 2d dos_indices list
entrada: |
  5 3
  2 5
  6 10
  4 7
  9 10
  7 9
  5 9
  2 10
  7 10
salida: |
  1
  3
  2
--- */
// Estando libre en t, lo mejor es la película que antes acaba de las que empiezan desde t. Eso lleva a otro momento, y
// de ahí a otro: con saltos de 1, 2, 4, 8… películas, cada consulta son unos pocos saltos.
#include <bits/stdc++.h>
using namespace std;

const int MAX = 16, LOG = 4;                    // en el juez, 10^6 y 18
int salto[LOG][MAX + 2];

int main() {
    int n, q;
    cin >> n >> q;
    for (int t = 0; t <= MAX + 1; t++) salto[0][t] = MAX + 1;
    while (n--) {
        int a, b;
        cin >> a >> b;
        salto[0][a] = min(salto[0][a], b);
    }
    for (int t = MAX; t >= 0; t--) salto[0][t] = min(salto[0][t], salto[0][t + 1]);
    for (int k = 1; k < LOG; k++)
        for (int t = 0; t <= MAX + 1; t++) salto[k][t] = salto[k - 1][salto[k - 1][t]];
    while (q--) {
        int a, b, vistas = 0;
        cin >> a >> b;
        for (int k = LOG - 1; k >= 0; k--)
            if (salto[k][a] <= b) {
                a = salto[k][a];
                vistas += 1 << k;
            }
        cout << vistas << "\n";
    }
}
