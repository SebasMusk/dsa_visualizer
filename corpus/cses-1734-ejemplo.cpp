/* ---
titulo: Cuántos distintos hay en un rango
problema: https://cses.fi/problemset/task/1734
original: Distinct Values Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  bit: fenwick  # 1d cuenta list lowbit1
  respuesta: lista  # 1d list
  acaban: cubetas  # 2d_desigual fila_crece filas_ajenas recorre_fila weighted_adj
  ultima: mapa  # map mapa
entrada: |
  7 3
  3 2 3 1 2 5 3
  1 3
  2 5
  1 7
salida: |
  2
  3
  4
--- */
// De izquierda a derecha, solo cuenta la última aparición de cada número. Las consultas se responden al llegar a su final.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<int> a(n + 1), bit(n + 1), respuesta(q);
    for (int i = 1; i <= n; i++) cin >> a[i];
    vector<vector<pair<int, int>>> acaban(n + 1);       // consultas por su extremo derecho
    for (int i = 0; i < q; i++) {
        int l, r;
        cin >> l >> r;
        acaban[r].push_back({l, i});
    }
    auto suma = [&](int i, int x) { for (; i <= n; i += i & -i) bit[i] += x; };
    auto hasta = [&](int i) { int s = 0; for (; i > 0; i -= i & -i) s += bit[i]; return s; };
    map<int, int> ultima;
    for (int r = 1; r <= n; r++) {
        if (ultima.count(a[r])) suma(ultima[a[r]], -1);
        ultima[a[r]] = r;
        suma(r, +1);
        for (auto [l, i] : acaban[r]) respuesta[i] = hasta(r) - hasta(l - 1);
    }
    for (int x : respuesta) cout << x << "\n";
}
