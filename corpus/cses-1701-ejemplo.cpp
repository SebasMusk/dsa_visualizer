/* ---
titulo: ¿Son el mismo árbol, aunque no se sepa la raíz?
problema: https://cses.fi/problemset/task/1701
original: Tree Isomorphism II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  numero: mapa  # map mapa
  formas: rejilla  # 2d crece list parejas
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  grado: lista  # 1d list
  hojas: lista  # 1d crece list
  nuevas: lista  # 1d crece list
  hijos: lista  # 1d crece list ordena
  f: lista  # 1d crece set
entrada: |
  1
  5
  1 2
  2 3
  3 4
  3 5
  4 1
  5 4
  2 5
  3 4
salida: |
  YES
--- */
// Dos árboles iguales tienen el mismo centro: lo que queda al ir quitando las hojas, capa a capa. Pueden ser uno o dos nodos. Con el centro de raíz, se comparan como
// si la tuvieran.
#include <bits/stdc++.h>
using namespace std;

map<vector<int>, int> numero;

int forma(const vector<vector<int>>& ady, int u, int padre) {
    vector<int> hijos;
    for (int v : ady[u]) if (v != padre) hijos.push_back(forma(ady, v, u));
    sort(hijos.begin(), hijos.end());
    auto it = numero.find(hijos);
    if (it != numero.end()) return it->second;
    int nuevo = numero.size();
    return numero[hijos] = nuevo;
}

vector<int> centro(const vector<vector<int>>& ady) {
    int n = ady.size() - 1, quedan = n;
    vector<int> grado(n + 1), hojas;
    for (int u = 1; u <= n; u++) {
        grado[u] = ady[u].size();
        if (grado[u] <= 1) hojas.push_back(u);
    }
    while (quedan > 2) {
        vector<int> nuevas;
        quedan -= hojas.size();
        for (int u : hojas) for (int v : ady[u]) if (--grado[v] == 1) nuevas.push_back(v);
        hojas = nuevas;
    }
    return hojas;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n;
        cin >> n;
        set<int> formas[2];
        for (auto& f : formas) {
            vector<vector<int>> ady(n + 1);
            for (int i = 1; i < n; i++) {
                int a, b;
                cin >> a >> b;
                ady[a].push_back(b);
                ady[b].push_back(a);
            }
            for (int c : centro(ady)) f.insert(forma(ady, c, 0));
        }
        cout << (formas[0] == formas[1] ? "YES" : "NO") << "\n";
    }
}
