/* ---
titulo: Floyd-Warshall
problema: https://cses.fi/problemset/task/1672
original: Shortest Routes II
tema: caminos
nivel: 2
autor: ejemplo
vistas:
  d: rejilla  # 2d dos_indices list
entrada: |
  4 5 3
  1 2 5
  1 3 9
  2 3 3
  3 4 2
  1 4 12
  1 3
  1 4
  2 4
salida: |
  8
  10
  5
--- */
// La distancia entre todas las parejas a la vez. Tras la vuelta k, d[i][j] es lo que se tarda pasando solo por ciudades de la 1 a la k: o no se pasa por k, o se va hasta
// ella y de ella al final. El bucle de k tiene que ir fuera.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, q;
    cin >> n >> m >> q;
    vector<vector<long long>> d(n + 1, vector<long long>(n + 1, 1e18));
    for (int i = 1; i <= n; i++) d[i][i] = 0;
    for (int i = 0; i < m; i++) {
        long long a, b, c;
        cin >> a >> b >> c;
        d[a][b] = d[b][a] = min(d[a][b], c);
    }
    for (int k = 1; k <= n; k++)
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++)
                d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
    while (q--) {
        int a, b;
        cin >> a >> b;
        cout << (d[a][b] == (long long)1e18 ? -1 : d[a][b]) << "\n";
    }
}
