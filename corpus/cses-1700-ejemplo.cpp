/* ---
titulo: ¿Son el mismo árbol, con la misma raíz?
problema: https://cses.fi/problemset/task/1700
original: Tree Isomorphism I
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  numero: mapa  # map mapa
  res: lista  # 1d list
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  hijos: lista  # 1d crece list ordena
entrada: |
  1
  5
  1 2
  1 3
  3 4
  3 5
  1 4
  4 2
  1 3
  4 5
salida: |
  YES
--- */
// A cada nodo se le pone un número según cómo es lo que cuelga de él: los números de sus hijos, ordenados, dicen el suyo. Dos nodos con el mismo número tienen
// debajo lo mismo. Son iguales si las dos raíces coinciden.
#include <bits/stdc++.h>
using namespace std;

map<vector<int>, int> numero;                   // los números de los hijos → el suyo

int forma(const vector<vector<int>>& ady, int u, int padre) {
    vector<int> hijos;
    for (int v : ady[u]) if (v != padre) hijos.push_back(forma(ady, v, u));
    sort(hijos.begin(), hijos.end());
    auto it = numero.find(hijos);
    if (it != numero.end()) return it->second;
    int nuevo = numero.size();
    return numero[hijos] = nuevo;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, res[2];
        cin >> n;
        for (int k : {0, 1}) {
            vector<vector<int>> ady(n + 1);
            for (int i = 1; i < n; i++) {
                int a, b;
                cin >> a >> b;
                ady[a].push_back(b);
                ady[b].push_back(a);
            }
            res[k] = forma(ady, 1, 0);
        }
        cout << (res[0] == res[1] ? "YES" : "NO") << "\n";
    }
}
