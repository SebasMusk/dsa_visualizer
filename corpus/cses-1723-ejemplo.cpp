/* ---
titulo: Caminos de exactamente k pasos
problema: https://cses.fi/problemset/task/1723
original: Graph Paths I
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  g: rejilla  # 2d cuenta dos_indices list
  res: rejilla  # 2d dos_indices list
  c: rejilla  # 2d dos_indices list
entrada: |
  3 4 5
  1 2
  2 3
  3 1
  3 2
salida: |
  1
--- */
// En la matriz del grafo, cuántas aristas hay de a a b. Su cuadrado dice cuántos caminos de 2 pasos, porque suma por todos los
// sitios donde se puede parar; y su potencia k, los de k.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;
using Matriz = vector<vector<long long>>;

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    Matriz g(n, vector<long long>(n)), res = g;
    while (m--) {
        int a, b;
        cin >> a >> b;
        g[a - 1][b - 1]++;
    }
    for (int i = 0; i < n; i++) res[i][i] = 1;
    auto por = [&](const Matriz& a, const Matriz& b) {
        Matriz c(n, vector<long long>(n));
        for (int i = 0; i < n; i++)
            for (int h = 0; h < n; h++)
                for (int j = 0; j < n; j++) c[i][j] = (c[i][j] + a[i][h] * b[h][j]) % MOD;
        return c;
    };
    while (k) {
        if (k & 1) res = por(res, g);
        g = por(g, g);
        k >>= 1;
    }
    cout << res[0][n - 1] << "\n";
}
