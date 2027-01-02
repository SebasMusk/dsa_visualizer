/* ---
titulo: Volver a pintar una rejilla con tres colores: 2-SAT
problema: https://cses.fi/problemset/task/3312
original: Grid Coloring II
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  num: lista  # 1d list
  bajo: lista  # 1d list
  grupo: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  mapa: rejilla  # dos_indices list textos
  nuevo: rejilla  # dos_indices list textos
entrada: |
  2 3
  ABA
  BBC
salida: |
  BAB
  ACA
--- */
// A cada casilla le quedan dos colores: es una variable que vale sí o no. Que dos vecinas no lleven el mismo son implicaciones, «si esta es A, esa tiene que ser la otra», y se resuelven con
// las componentes fuertes: si las dos opciones de una casilla están en la misma, no se puede.
#include <bits/stdc++.h>
using namespace std;

vector<vector<int>> g;
vector<int> num, bajo, grupo, pila;
int cuenta = 0, grupos = 0;

void tarjan(int u) {
    num[u] = bajo[u] = ++cuenta;
    pila.push_back(u);
    for (int v : g[u]) {
        if (!num[v]) tarjan(v);
        if (grupo[v] == -1) bajo[u] = min(bajo[u], bajo[v]);
    }
    if (bajo[u] < num[u]) return;
    for (int v = -1; v != u;) {
        v = pila.back();
        pila.pop_back();
        grupo[v] = grupos;
    }
    grupos++;
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<string> mapa(n);
    for (auto& f : mapa) cin >> f;
    auto letra = [&](int x, int cual) { return mapa[x / m][x % m] == 'A' ? "BC"[cual] : mapa[x / m][x % m] == 'B' ? "AC"[cual] : "AB"[cual]; };
    g.resize(2 * n * m);
    for (int x = 0; x < n * m; x++)
        for (bool abajo : {false, true}) {
            int y = abajo ? x + m : x + 1;
            if (abajo ? y >= n * m : y % m == 0) continue;
            for (int i : {0, 1})
                for (int j : {0, 1})
                    if (letra(x, i) == letra(y, j)) {
                        g[2 * x + i].push_back(2 * y + !j);
                        g[2 * y + j].push_back(2 * x + !i);
                    }
        }
    num.resize(2 * n * m), bajo.resize(2 * n * m), grupo.assign(2 * n * m, -1);
    for (int u = 0; u < 2 * n * m; u++)
        if (!num[u]) tarjan(u);
    vector<string> nuevo = mapa;
    for (int x = 0; x < n * m; x++) {
        if (grupo[2 * x] == grupo[2 * x + 1]) {
            cout << "IMPOSSIBLE\n";
            return 0;
        }
        nuevo[x / m][x % m] = letra(x, grupo[2 * x + 1] < grupo[2 * x]);        // la que se cierra antes no obliga a lo contrario
    }
    for (auto& f : nuevo) cout << f << "\n";
}
