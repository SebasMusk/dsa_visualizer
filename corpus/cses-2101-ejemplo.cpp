/* ---
titulo: Desde qué día se puede ir de a a b
problema: https://cses.fi/problemset/task/2101
original: New Roads Queries
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz identidad list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  dia: lista  # 1d list
entrada: |
  6 5 3
  1 2
  3 4
  2 4
  1 3
  5 4
  1 4
  5 2
  6 1
salida: |
  3
  5
  -1
--- */
// En un DSU sin acortar caminos, cada nodo guarda qué día se colgó de su padre, y al subir los días van a más. Para a y b se sube siempre por el que
// se colgó antes: cuando coinciden, el último día es la respuesta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, q;
    cin >> n >> m >> q;
    vector<int> padre(n + 1), tam(n + 1, 1), dia(n + 1, INT_MAX);
    iota(padre.begin(), padre.end(), 0);
    for (int d = 1; d <= m; d++) {
        int a, b;
        cin >> a >> b;
        while (padre[a] != a) a = padre[a];
        while (padre[b] != b) b = padre[b];
        if (a == b) continue;
        if (tam[a] > tam[b]) swap(a, b);        // el pequeño se cuelga del grande: así nadie queda muy abajo
        padre[a] = b;
        tam[b] += tam[a];
        dia[a] = d;
    }
    while (q--) {
        int a, b, res = 0;
        cin >> a >> b;
        while (a != b) {
            if (dia[a] > dia[b]) swap(a, b);
            if (dia[a] == INT_MAX) {            // las dos son raíces, y distintas
                res = -1;
                break;
            }
            res = dia[a];
            a = padre[a];
        }
        cout << res << "\n";
    }
}
