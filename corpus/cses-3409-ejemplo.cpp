/* ---
titulo: El árbol mínimo si esta arista tiene que estar
problema: https://cses.fi/problemset/task/3409
original: MST Edge Cost
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  entrada: aristas  # 2d aristas list
  aristas: aristas  # 2d aristas list ordena
  padre: bosque  # 1d busca_raiz identidad list raiz_igual salta todos_saltan
  tam: lista  # 1d cuenta list
  con: lista  # 1d list
entrada: |
  4 5
  1 2 1
  2 3 2
  1 3 4
  3 4 3
  1 4 6
salida: |
  6
  6
  8
  6
  9
--- */
// Al meter una arista en el árbol mínimo se cierra un ciclo, y se quita la más cara de él: la del camino entre a y b. Sin acortar caminos, el DSU guarda con qué peso
// se colgó cada uno; subiendo por él aparece esa arista.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<array<int, 3>> entrada(m);
    for (auto& [w, a, b] : entrada) cin >> a >> b >> w;
    auto aristas = entrada;
    sort(aristas.begin(), aristas.end());
    vector<int> padre(n + 1), tam(n + 1, 1), con(n + 1, INT_MAX);       // con[u]: peso con el que u se colgó de su padre
    iota(padre.begin(), padre.end(), 0);
    long long total = 0;
    for (auto [w, a, b] : aristas) {
        while (padre[a] != a) a = padre[a];
        while (padre[b] != b) b = padre[b];
        if (a == b) continue;
        if (tam[a] > tam[b]) swap(a, b);
        padre[a] = b;
        tam[b] += tam[a];
        con[a] = w;
        total += w;
    }
    for (auto [w, a, b] : entrada) {
        int cara = 0;
        while (a != b) {                        // se sube por el que se colgó antes
            if (con[a] > con[b]) swap(a, b);
            cara = con[a];
            a = padre[a];
        }
        cout << total - cara + w << "\n";
    }
}
