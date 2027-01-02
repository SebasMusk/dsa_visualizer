/* ---
titulo: Patinar entre montones de nieve
problema: https://codeforces.com/problemset/problem/217/A
original: Ice Skating
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta
  p: lista  # 2d parejas tuple_list
entrada: |
  5
  2 1
  5 3
  2 4
  5 6
  1 3
salida: |
  1
--- */
// Se puede ir de un montón a otro si están en la misma fila o en la misma columna. Con un DSU se juntan los que se alcanzan: para unir los grupos que queden hace falta uno menos que
// grupos hay.
#include <bits/stdc++.h>
using namespace std;

vector<int> padre;

int raiz(int u) {
    if (padre[u] != u) padre[u] = raiz(padre[u]);
    return padre[u];
}

int main() {
    int n;
    cin >> n;
    vector<pair<int, int>> p(n);
    for (auto& [x, y] : p) cin >> x >> y;
    padre.resize(n);
    iota(padre.begin(), padre.end(), 0);
    int grupos = n;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++) {
            if (p[i].first != p[j].first && p[i].second != p[j].second) continue;
            int a = raiz(i), b = raiz(j);
            if (a == b) continue;
            padre[a] = b;
            grupos--;
        }
    cout << grupos - 1 << "\n";
}
