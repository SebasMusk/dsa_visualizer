/* ---
titulo: LCA con saltos de potencias de 2
problema: https://cses.fi/problemset/task/1688
original: Company Queries II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  up: rejilla  # 2d dos_indices list salta2 salto_binario
  prof: lista  # 1d list
entrada: |
  8 3
  1 1 2 2 3 4 4
  7 8
  5 7
  6 8
salida: |
  4
  2
  1
--- */
// up[v][j]: a quién se llega subiendo 2^j desde v, que son dos subidas de 2^(j-1). Para un LCA se igualan las alturas y luego suben los dos a la vez, con los saltos más
// grandes que aún los dejen en sitios distintos: el de justo encima es la respuesta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    int LOG = __lg(n) + 1;                      // más de n niveles no hay
    vector<vector<int>> up(n + 1, vector<int>(LOG));
    vector<int> prof(n + 1);
    up[1][0] = 1;
    for (int v = 2; v <= n; v++) {
        cin >> up[v][0];
        prof[v] = prof[up[v][0]] + 1;
    }
    for (int j = 1; j < LOG; j++)
        for (int v = 1; v <= n; v++)
            up[v][j] = up[up[v][j - 1]][j - 1];
    while (q--) {
        int a, b;
        cin >> a >> b;
        if (prof[a] < prof[b]) swap(a, b);
        for (int j = LOG - 1; j >= 0; j--)
            if (prof[a] - (1 << j) >= prof[b]) a = up[a][j];
        if (a != b) {
            for (int j = LOG - 1; j >= 0; j--)
                if (up[a][j] != up[b][j]) a = up[a][j], b = up[b][j];
            a = up[a][0];
        }
        cout << a << "\n";
    }
}
