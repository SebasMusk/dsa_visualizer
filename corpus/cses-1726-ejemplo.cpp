/* ---
titulo: Casillas que se quedan vacías cuando todos se mueven
problema: https://cses.fi/problemset/task/1726
original: Moving Robots
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  p: rejilla  # 2d dos_indices list
  sig: rejilla  # 2d cuenta dos_indices list
  vacia: rejilla  # 2d dos_indices filas_enteras list
  DF: oculta  # 1d desplaza fija list
  DC: oculta  # 1d desplaza fija list
  va: lista  # 2d crece parejas tuple_list
entrada: |
  1
salida: |
  2.725309
--- */
// Cada robot se mueve por su cuenta, así que la probabilidad de que una casilla quede vacía es el producto de que no esté cada uno.
// Y la media de casillas vacías es la suma de esas probabilidades.
#include <bits/stdc++.h>
using namespace std;

const int N = 3;                                // en el juez, 8
double p[N][N], sig[N][N], vacia[N][N];

int main() {
    int k;
    cin >> k;
    for (auto& fila : vacia) for (double& x : fila) x = 1;
    int DF[] = {0, 1, 0, -1}, DC[] = {1, 0, -1, 0};
    for (int s = 0; s < N * N; s++) {           // el robot que empieza en la casilla s
        memset(p, 0, sizeof p);
        p[s / N][s % N] = 1;
        for (int t = 0; t < k; t++) {
            memset(sig, 0, sizeof sig);
            for (int f = 0; f < N; f++)
                for (int c = 0; c < N; c++) {
                    if (p[f][c] == 0) continue;
                    vector<pair<int, int>> va;
                    for (int d = 0; d < 4; d++) {
                        int nf = f + DF[d], nc = c + DC[d];
                        if (0 <= nf && nf < N && 0 <= nc && nc < N) va.push_back({nf, nc});
                    }
                    for (auto [nf, nc] : va) sig[nf][nc] += p[f][c] / va.size();
                }
            memcpy(p, sig, sizeof p);
        }
        for (int f = 0; f < N; f++)
            for (int c = 0; c < N; c++) vacia[f][c] *= 1 - p[f][c];
    }
    double total = 0;
    for (auto& fila : vacia) for (double x : fila) total += x;
    printf("%.6f\n", total);
}
