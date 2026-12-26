/* ---
titulo: La suma de la conexión más lenta de cada pareja
problema: https://cses.fi/problemset/task/3111
original: Transfer Speeds Sum
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  aristas: aristas  # 2d aristas list ordena
  padre: bosque  # 1d al_padre busca_raiz comprime identidad list raiz_igual
  tam: lista  # 1d cuenta list
entrada: |
  5
  1 2 4
  2 3 7
  2 4 2
  4 5 5
salida: |
  32
--- */
// Se ponen las conexiones de la más rápida a la más lenta. Al poner una se juntan dos grupos, y es la más lenta del camino para todas las parejas con uno en
// cada lado: son tantas como el producto de sus tamaños.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<array<int, 3>> aristas(n - 1);       // (velocidad, a, b)
    for (auto& [x, a, b] : aristas) cin >> a >> b >> x;
    sort(aristas.rbegin(), aristas.rend());
    vector<int> padre(n + 1), tam(n + 1, 1);
    iota(padre.begin(), padre.end(), 0);
    auto raiz = [&](int u) {
        while (padre[u] != u) u = padre[u] = padre[padre[u]];
        return u;
    };
    long long total = 0;
    for (auto [x, a, b] : aristas) {
        a = raiz(a);
        b = raiz(b);
        total += (long long)x * tam[a] * tam[b];
        if (tam[a] > tam[b]) swap(a, b);
        padre[a] = b;
        tam[b] += tam[a];
    }
    cout << total << "\n";
}
