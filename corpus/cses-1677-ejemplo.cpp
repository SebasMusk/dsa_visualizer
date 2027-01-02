/* ---
titulo: La red que se va rompiendo
problema: https://cses.fi/problemset/task/1677
original: Network Breakdown
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual
  conexiones: aristas  # 2d aristas crece parejas set
  rotas: aristas  # 2d aristas parejas tuple_list
  res: lista  # 1d list
entrada: |
  5 5 3
  1 2
  2 3
  1 3
  3 4
  4 5
  2 3
  4 5
  1 3
salida: |
  1 2 3
--- */
// Un DSU sabe juntar, pero no separar. Así que se mira la película al revés: se empieza sin las que se
// rompen, y se van arreglando desde la última.
#include <bits/stdc++.h>
using namespace std;

vector<int> padre;
int grupos;

int raiz(int u) {
    while (padre[u] != u) u = padre[u] = padre[padre[u]];
    return u;
}

void une(int a, int b) {
    a = raiz(a);
    b = raiz(b);
    if (a == b) return;
    padre[a] = b;
    grupos--;
}

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    set<pair<int, int>> conexiones;
    while (m--) {
        int a, b;
        cin >> a >> b;
        conexiones.insert(minmax(a, b));
    }
    vector<pair<int, int>> rotas(k);
    for (auto& [a, b] : rotas) {
        cin >> a >> b;
        if (a > b) swap(a, b);
        conexiones.erase({a, b});
    }
    padre.resize(n + 1);
    iota(padre.begin(), padre.end(), 0);
    grupos = n;
    for (auto [a, b] : conexiones) une(a, b);
    vector<int> res(k);
    for (int i = k - 1; i >= 0; i--) {
        res[i] = grupos;
        une(rotas[i].first, rotas[i].second);
    }
    for (int x : res) cout << x << " ";
    cout << "\n";
}
