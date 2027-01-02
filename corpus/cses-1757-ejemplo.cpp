/* ---
titulo: El curso 1 cuanto antes, y luego el 2…
problema: https://cses.fi/problemset/task/1757
original: Course Schedule II
tema: dirigidos
nivel: 2
autor: ejemplo
vistas:
  antes: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  faltan: lista  # 1d cuenta list
  q: prioridad  # 1d heap mengua
  orden: lista  # 1d crece list revuelve
entrada: |
  5 4
  4 1
  4 5
  3 2
  2 5
salida: |
  4 1 3 2 5
--- */
// Escoger siempre el menor que se pueda no vale: a veces hay que empezar por uno grande para llegar antes al 1. Se hace al revés, desde el final: el último
// será el mayor de los que nadie necesita después.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> antes(n + 1);           // antes[b]: los que hay que hacer antes que b
    vector<int> faltan(n + 1);                  // cuántos lo necesitan y aún no están puestos
    while (m--) {
        int a, b;
        cin >> a >> b;
        antes[b].push_back(a);
        faltan[a]++;
    }
    priority_queue<int> q;
    for (int u = 1; u <= n; u++) if (!faltan[u]) q.push(u);
    vector<int> orden;
    while (!q.empty()) {
        int u = q.top();
        q.pop();
        orden.push_back(u);
        for (int a : antes[u]) if (--faltan[a] == 0) q.push(a);
    }
    reverse(orden.begin(), orden.end());
    for (int u : orden) cout << u << " ";
    cout << "\n";
}
