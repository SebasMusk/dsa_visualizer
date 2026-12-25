/* ---
titulo: Orden topológico
problema: https://cses.fi/problemset/task/1679
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  orden: lista  # 1d crece list
  grado: lista  # 1d cuenta list
  cola: cola  # 1d deque mengua
entrada: |
  7 8
  1 3
  2 3
  3 4
  3 5
  4 6
  5 6
  6 7
  2 5
salida: |
  1 2 3 4 5 6 7
--- */
#include <bits/stdc++.h>
using namespace std;

vector<int> g[100005], orden;
int grado[100005];

int main() {
    int n, m;
    cin >> n >> m;
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        grado[b]++;
    }
    queue<int> cola;
    for (int i = 1; i <= n; i++)
        if (grado[i] == 0) cola.push(i);
    while (!cola.empty()) {
        int u = cola.front();
        cola.pop();
        orden.push_back(u);
        for (int v : g[u])
            if (--grado[v] == 0) cola.push(v);
    }
    if ((int)orden.size() < n) cout << "IMPOSSIBLE";
    for (int x : orden) cout << x << " ";
    cout << "\n";
}
