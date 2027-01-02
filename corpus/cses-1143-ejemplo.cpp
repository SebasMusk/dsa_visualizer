/* ---
titulo: El primer hotel donde caben
problema: https://cses.fi/problemset/task/1143
original: Hotel Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # 1d hijos1 list
entrada: |
  8 5
  3 2 4 1 5 5 2 6
  4 4 7 1 1
salida: |
  3 5 0 1 1
--- */
// Árbol de máximos: se baja a la izquierda siempre que ahí haya algún hotel con sitio.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    int hojas = 1;
    while (hojas < n) hojas *= 2;
    vector<int> t(2 * hojas);
    for (int i = 0; i < n; i++) cin >> t[hojas + i];
    for (int v = hojas - 1; v >= 1; v--) t[v] = max(t[2 * v], t[2 * v + 1]);
    while (m--) {
        int grupo;
        cin >> grupo;
        if (t[1] < grupo) {
            cout << 0 << " ";
            continue;
        }
        int v = 1;
        while (v < hojas) v = t[2 * v] >= grupo ? 2 * v : 2 * v + 1;
        cout << v - hojas + 1 << " ";
        t[v] -= grupo;
        for (v /= 2; v >= 1; v /= 2) t[v] = max(t[2 * v], t[2 * v + 1]);
    }
    cout << "\n";
}
