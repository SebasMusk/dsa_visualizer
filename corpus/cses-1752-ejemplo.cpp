/* ---
titulo: Las más oficinas posibles, a distancia d
problema: https://cses.fi/problemset/task/1752
original: Creating Offices
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  orden: lista  # 1d cola_a_mano crece list
  padre: lista  # 1d list
  cerca: lista  # 1d list
  oficinas: lista  # 1d crece list
  q: cola  # 1d deque mengua
entrada: |
  7 3
  1 2
  2 3
  2 4
  1 5
  5 6
  6 7
salida: |
  2
  7 4
--- */
// Voraz: se miran las ciudades de la más honda a la menos, y se pone oficina si las que hay están lejos. La más honda que quede siempre se puede poner: si otra le estorbara
// después, estaría más arriba. cerca[u] es lo que hay de u a la oficina más cercana; al poner una solo se avisa a las que mejoran.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, d;
    cin >> n >> d;
    vector<vector<int>> ady(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    vector<int> orden = {1}, padre(n + 1);
    for (int i = 0; i < (int)orden.size(); i++)
        for (int v : ady[orden[i]])
            if (v != padre[orden[i]]) {
                padre[v] = orden[i];
                orden.push_back(v);
            }
    vector<int> cerca(n + 1, d), oficinas;
    for (int i = n - 1; i >= 0; i--) {
        if (cerca[orden[i]] < d) continue;
        oficinas.push_back(orden[i]);
        cerca[orden[i]] = 0;
        queue<int> q;
        q.push(orden[i]);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int v : ady[u])
                if (cerca[u] + 1 < cerca[v]) {
                    cerca[v] = cerca[u] + 1;
                    q.push(v);
                }
        }
    }
    cout << oficinas.size() << "\n";
    for (int u : oficinas) cout << u << " ";
    cout << "\n";
}
