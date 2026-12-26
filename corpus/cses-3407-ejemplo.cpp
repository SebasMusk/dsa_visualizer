/* ---
titulo: ¿Puede estar esta arista en un árbol mínimo?
problema: https://cses.fi/problemset/task/3407
original: MST Edge Check
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  aristas: rejilla  # 2d aristas dos_indices list ordena
  padre: bosque  # 1d al_padre busca_raiz comprime identidad list raiz_igual
  puede: lista  # 1d list no_enteros
entrada: |
  4 5
  1 2 1
  2 3 2
  1 3 2
  3 4 3
  1 4 4
salida: |
  YES
  YES
  YES
  YES
  NO
--- */
// Kruskal las pone por peso. Una arista puede entrar si, puestas todas las más baratas, sus extremos siguen separados. Así que las del mismo peso se miran primero
// todas, y se unen después.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<array<int, 4>> aristas(m);           // (peso, a, b, número)
    for (int i = 0; i < m; i++) {
        auto& [w, a, b, num] = aristas[i];
        cin >> a >> b >> w;
        num = i;
    }
    sort(aristas.begin(), aristas.end());
    vector<int> padre(n + 1);
    iota(padre.begin(), padre.end(), 0);
    auto raiz = [&](int u) {
        while (padre[u] != u) u = padre[u] = padre[padre[u]];
        return u;
    };
    vector<bool> puede(m);
    for (int i = 0, j = 0; i < m; i = j) {
        while (j < m && aristas[j][0] == aristas[i][0]) j++;    // de i a j, todas pesan lo mismo
        for (int k = i; k < j; k++) {
            auto [w, a, b, num] = aristas[k];
            puede[num] = raiz(a) != raiz(b);
        }
        for (int k = i; k < j; k++) padre[raiz(aristas[k][1])] = raiz(aristas[k][2]);
    }
    for (bool x : puede) cout << (x ? "YES" : "NO") << "\n";
}
