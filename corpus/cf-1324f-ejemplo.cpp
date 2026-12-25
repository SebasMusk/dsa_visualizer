/* ---
titulo: El mejor trozo de árbol para cada nodo
problema: https://codeforces.com/problemset/problem/1324/F
original: Maximum White Subtree
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  vale: lista  # 1d list
  abajo: lista  # 1d cuenta list
  mejor: lista  # 1d list
entrada: |
  7
  0 1 1 0 0 1 1
  1 2
  1 3
  2 4
  2 5
  3 6
  3 7
salida: |
  3 3 3 2 2 3 3
--- */
// abajo[u]: lo mejor que se saca con u y lo que cuelga de él, cogiendo solo los hijos que suman. Al bajar a un hijo, lo que queda del padre sin contarlo a él también le puede sumar: con
// dos recorridos salen todos.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> ady;
vector<int> vale, abajo, mejor;                         // vale: 1 si es blanco, -1 si es negro

void baja(int u, int padre) {
    abajo[u] = vale[u];
    for (int v : ady[u]) {
        if (v == padre) continue;
        baja(v, u);
        abajo[u] += max(0, abajo[v]);
    }
}

void cambia(int u, int padre) {
    for (int v : ady[u]) {
        if (v == padre) continue;
        int resto = mejor[u] - max(0, abajo[v]);        // lo de u sin lo de v
        mejor[v] = abajo[v] + max(0, resto);
        cambia(v, u);
    }
}

int main() {
    cin >> n;
    ady.resize(n + 1);
    vale.resize(n + 1);
    abajo.resize(n + 1);
    mejor.resize(n + 1);
    for (int u = 1; u <= n; u++) {
        int blanco;
        cin >> blanco;
        vale[u] = blanco ? 1 : -1;
    }
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    baja(1, 0);
    mejor[1] = abajo[1];
    cambia(1, 0);
    for (int u = 1; u <= n; u++) cout << mejor[u] << " ";
    cout << "\n";
}
