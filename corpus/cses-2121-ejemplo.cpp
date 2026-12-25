/* ---
titulo: Repartir paquetes al menor coste
problema: https://cses.fi/problemset/task/2121
original: Parcel Delivery
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  aristas: aristas  # aristas crece structs
  dist: lista  # 1d list
  por: lista  # 1d list
entrada: |
  4 5 3
  1 2 2 1
  1 3 2 5
  2 3 1 1
  2 4 1 7
  3 4 3 1
salida: |
  15
--- */
// Flujo de coste mínimo: k veces, el camino más barato con hueco. La vuelta de una arista
// devuelve el dinero, así que hay costes negativos y se busca con Bellman-Ford.
#include <bits/stdc++.h>
using namespace std;

struct Arista {
    int a, b, cap, coste;
};

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    vector<Arista> aristas;                 // la i y la i ^ 1 son la misma, de ida y de vuelta
    while (m--) {
        int a, b, c, d;
        cin >> a >> b >> c >> d;
        aristas.push_back({a, b, c, d});
        aristas.push_back({b, a, 0, -d});
    }
    const int INF = 1e9;
    int total = 0;
    while (k > 0) {
        vector<int> dist(n + 1, INF), por(n + 1, -1);
        dist[1] = 0;
        for (int vuelta = 1; vuelta < n; vuelta++) {
            for (int i = 0; i < (int)aristas.size(); i++) {
                auto [a, b, cap, coste] = aristas[i];
                if (cap == 0 || dist[a] == INF || dist[a] + coste >= dist[b]) continue;
                dist[b] = dist[a] + coste;
                por[b] = i;
            }
        }
        if (dist[n] == INF) {
            cout << -1 << "\n";
            return 0;
        }
        int pasa = k;
        for (int v = n; v != 1; v = aristas[por[v]].a) pasa = min(pasa, aristas[por[v]].cap);
        for (int v = n; v != 1; v = aristas[por[v]].a) {
            aristas[por[v]].cap -= pasa;
            aristas[por[v] ^ 1].cap += pasa;
        }
        k -= pasa;
        total += pasa * dist[n];
    }
    cout << total << "\n";
}
