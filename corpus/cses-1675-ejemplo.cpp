/* ---
titulo: Kruskal
problema: https://cses.fi/problemset/task/1675
original: Road Reparation
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz identidad list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  e: aristas  # aristas ordena structs
entrada: |
  6 8
  1 2 4
  1 3 3
  2 3 1
  2 4 7
  3 4 6
  4 5 2
  5 6 5
  4 6 8
salida: |
  17
--- */
// Las carreteras, de la más barata a la más cara. Cada una se arregla solo si une dos grupos que aún estaban separados; si no, cerraría un ciclo y sobra. Un DSU dice en qué
// grupo está cada ciudad.
#include <bits/stdc++.h>
using namespace std;

struct Arista {
    int u, v, w;
    bool operator<(const Arista& o) const { return w < o.w; }
};

int padre[100005], tam[100005];

int busca(int x) {
    while (x != padre[x]) x = padre[x];
    return x;
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<Arista> e(m);
    for (auto& [u, v, w] : e) cin >> u >> v >> w;
    sort(e.begin(), e.end());
    for (int i = 1; i <= n; i++) padre[i] = i, tam[i] = 1;
    long long total = 0;
    int grupos = n;
    for (int i = 0; i < m; i++) {
        int a = busca(e[i].u), b = busca(e[i].v);
        if (a == b) continue;
        if (tam[a] < tam[b]) swap(a, b);
        padre[b] = a;
        tam[a] += tam[b];
        total += e[i].w;
        grupos--;
    }
    if (grupos > 1) cout << "IMPOSSIBLE\n";
    else cout << total << "\n";
}
