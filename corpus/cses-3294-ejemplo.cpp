/* ---
titulo: Una lista con las sumas que piden
problema: https://cses.fi/problemset/task/3294
original: Subarray Sum Constraints
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece recorre_fila vecinos weighted_adj
  pre: lista  # 1d list
  visto: lista  # 1d list no_enteros
  q: cola  # 1d deque mengua
entrada: |
  5 4
  1 3 6
  2 4 7
  4 4 2
  1 1 1
salida: |
  YES
  1 -1 6 2 -8
--- */
// Con sumas acumuladas, lo que suma el tramo de l a r es pre[r] - pre[l-1]: cada condición es una arista que dice cuánto se llevan esas dos. Se recorre el grafo poniendo valores,
// y si a una le tocan dos distintos, no se puede.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, long long>>> g(n + 1);
    for (int i = 0; i < m; i++) {
        long long l, r, s;
        cin >> l >> r >> s;
        g[l - 1].push_back({r, s});
        g[r].push_back({l - 1, -s});
    }
    vector<long long> pre(n + 1);
    vector<bool> visto(n + 1);
    for (int i = 0; i <= n; i++) {
        if (visto[i]) continue;
        visto[i] = true;                                // la primera de cada grupo, a cero
        queue<int> q;
        q.push(i);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (auto [v, d] : g[u]) {
                if (!visto[v]) {
                    visto[v] = true;
                    pre[v] = pre[u] + d;
                    q.push(v);
                } else if (pre[v] != pre[u] + d) {
                    cout << "NO\n";
                    return 0;
                }
            }
        }
    }
    cout << "YES\n";
    for (int i = 1; i <= n; i++) cout << pre[i] - pre[i - 1] << " ";
    cout << "\n";
}
