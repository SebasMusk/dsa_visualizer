/* ---
titulo: k rutas sin repetir portal, y lo más cortas posible
problema: https://cses.fi/problemset/task/2130
original: Distinct Routes II
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  aristas: tabla  # crece de_un_grafo structs
  ady: grafo  # 2d_desigual cubetas fila_crece list no_nodos recorre_fila vecinos
  dist: lista  # 1d list
  por: lista  # 1d list raiz_negativa
  q: cola  # 1d deque mengua
  dentro: lista  # 1d list no_enteros
  camino: lista  # 1d crece list
entrada: |
  5 7 2
  1 2
  2 5
  1 3
  3 2
  3 4
  4 5
  2 4
salida: |
  5
  3
  1 2 5
  4
  1 3 4 5
--- */
// Flujo de coste mínimo. Cada arista deja pasar uno y cuesta 1, y su inversa deshace lo hecho y lo devuelve. Se buscan k caminos, cada vez el más
// barato con lo que queda; como hay costes negativos, con Bellman-Ford. Al final, las aristas usadas forman las rutas.
#include <bits/stdc++.h>
using namespace std;

struct Arista {
    int a, cabe, coste;
};

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    vector<Arista> aristas;
    vector<vector<int>> ady(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(aristas.size());
        aristas.push_back({b, 1, 1});
        ady[b].push_back(aristas.size());
        aristas.push_back({a, 0, -1});
    }
    int total = 0;
    for (int ruta = 0; ruta < k; ruta++) {
        vector<int> dist(n + 1, 1e9), por(n + 1, -1);
        queue<int> q;
        vector<bool> dentro(n + 1);
        dist[1] = 0;
        q.push(1);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            dentro[u] = false;
            for (int i : ady[u]) {
                auto [v, cabe, coste] = aristas[i];
                if (!cabe || dist[u] + coste >= dist[v]) continue;
                dist[v] = dist[u] + coste;
                por[v] = i;
                if (!dentro[v]) q.push(v);
                dentro[v] = true;
            }
        }
        if (por[n] < 0) {
            cout << -1 << "\n";
            return 0;
        }
        total += dist[n];
        for (int v = n; v != 1; v = aristas[por[v] ^ 1].a) {
            aristas[por[v]].cabe--;
            aristas[por[v] ^ 1].cabe++;
        }
    }
    cout << total << "\n";
    while (k--) {
        vector<int> camino = {1};
        while (camino.back() != n)
            for (int i : ady[camino.back()])
                if (i % 2 == 0 && aristas[i].cabe == 0) {       // una de las usadas: se gasta
                    aristas[i].cabe = 1;
                    camino.push_back(aristas[i].a);
                    break;
                }
        cout << camino.size() << "\n";
        for (int v : camino) cout << v << " ";
        cout << "\n";
    }
}
