/* ---
titulo: Las menos conexiones para que nada se corte
problema: https://cses.fi/problemset/task/1704
original: Network Renovation
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hojas: lista  # 1d crece list
entrada: |
  7
  1 2
  1 3
  2 4
  2 5
  3 6
  3 7
salida: |
  2
  4 6
  5 7
--- */
// Cada hoja necesita una conexión más, así que hacen falta al menos la mitad de las hojas. Basta unir, en el orden en que se recorren, cada una con la que está media vuelta
// más allá: así, por debajo de cualquier arista siempre sale alguna hacia fuera.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> ady;
vector<int> hojas;

void dfs(int u, int padre) {
    if (ady[u].size() == 1) hojas.push_back(u);
    for (int v : ady[u]) if (v != padre) dfs(v, u);
}

int main() {
    cin >> n;
    ady.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    int raiz = 1;
    while (ady[raiz].size() == 1) raiz++;       // que no sea una hoja
    dfs(raiz, 0);
    int k = hojas.size(), mitad = k / 2;
    cout << (k + 1) / 2 << "\n";
    for (int i = 0; i < mitad; i++) cout << hojas[i] << " " << hojas[i + mitad] << "\n";
    if (k % 2) cout << hojas[k - 1] << " " << hojas[0] << "\n";
}
