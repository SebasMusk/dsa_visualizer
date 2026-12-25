/* ---
titulo: Lo más lejos que se llega desde cada nodo
problema: https://cses.fi/problemset/task/1132
original: Tree Distances I
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  uno: lista  # 1d list
  dos: lista  # 1d list
  sube: lista  # 1d list
entrada: |
  6
  1 2
  1 3
  3 4
  3 5
  5 6
salida: |
  3 4 2 3 3 4
--- */
// Dos recorridos: hacia arriba, lo más hondo que baja cada nodo por sus hijos (y lo segundo, por otro hijo);
// hacia abajo, lo que puede subir por su padre. Es la técnica de cambiar de raíz.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> adj;
vector<int> uno, dos, sube;

void abajo(int u, int p) {
    for (int v : adj[u]) {
        if (v == p) continue;
        abajo(v, u);
        int d = uno[v] + 1;
        if (d > uno[u]) {
            dos[u] = uno[u];
            uno[u] = d;
        } else dos[u] = max(dos[u], d);
    }
}

void arriba(int u, int p) {
    for (int v : adj[u]) {
        if (v == p) continue;
        int otro = uno[v] + 1 == uno[u] ? dos[u] : uno[u];      // lo mejor de u sin pasar por v
        sube[v] = 1 + max(sube[u], otro);
        arriba(v, u);
    }
}

int main() {
    cin >> n;
    adj.resize(n + 1);
    uno.resize(n + 1);
    dos.resize(n + 1);
    sube.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    abajo(1, 0);
    arriba(1, 0);
    for (int u = 1; u <= n; u++) cout << max(uno[u], sube[u]) << " ";
    cout << "\n";
}
