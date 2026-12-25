/* ---
titulo: Dos equipos: colorear un grafo
problema: https://cses.fi/problemset/task/1668
original: Building Teams
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  color: lista  # 1d list
entrada: |
  6 6
  1 2
  1 3
  2 4
  3 4
  4 5
  5 6
salida: |
  1 2 2 1 2 1
--- */
// Al primero se le pone un equipo; a sus amigos, el otro; a los de estos, otra vez el primero… Si dos amigos acaban en el mismo equipo, no se puede. Y hay que empezar de
// nuevo en cada grupo suelto.
#include <bits/stdc++.h>
using namespace std;

vector<int> ady[100005];
int color[100005];
bool ok = true;

void dfs(int u, int c) {
    color[u] = c;
    for (int v : ady[u]) {
        if (!color[v]) dfs(v, 3 - c);
        else if (color[v] == c) ok = false;
    }
}

int main() {
    int n, m;
    cin >> n >> m;
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    for (int i = 1; i <= n; i++)
        if (!color[i]) dfs(i, 1);
    if (!ok) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    for (int i = 1; i <= n; i++) cout << color[i] << " ";
    cout << "\n";
}
