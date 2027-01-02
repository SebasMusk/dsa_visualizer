/* ---
titulo: Comisarías que vigilen toda la ciudad
problema: https://codeforces.com/problemset/problem/427/C
original: Checkposts
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  coste: lista  # 1d list
  entra: lista  # 1d list
  bajo: lista  # 1d list
  dentro: lista  # 1d list no_enteros
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  6
  3 1 1 5 2 2
  7
  1 2
  2 3
  3 1
  3 4
  4 5
  5 6
  6 5
salida: |
  8 4
--- */
// Desde un cruce se vigilan los que se alcanzan y pueden volver: su componente fuerte. En cada una basta con el cruce más barato, y las maneras son tantas como cruces valgan eso,
// multiplicadas. Las componentes, con Tarjan.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;
int reloj = 0;
long long total = 0, maneras = 1;
vector<vector<int>> ady;
vector<int> coste, entra, bajo;
vector<bool> dentro;
vector<int> pila;

void dfs(int u) {
    entra[u] = bajo[u] = ++reloj;
    pila.push_back(u);
    dentro[u] = true;
    for (int v : ady[u]) {
        if (!entra[v]) {
            dfs(v);
            bajo[u] = min(bajo[u], bajo[v]);
        } else if (dentro[v]) {
            bajo[u] = min(bajo[u], entra[v]);
        }
    }
    if (bajo[u] < entra[u]) return;
    int barato = INT_MAX, cuantos = 0, v;               // u es el primero de su componente: se saca entera
    do {
        v = pila.back();
        pila.pop_back();
        dentro[v] = false;
        if (coste[v] < barato) {
            barato = coste[v];
            cuantos = 0;
        }
        if (coste[v] == barato) cuantos++;
    } while (v != u);
    total += barato;
    maneras = maneras * cuantos % MOD;
}

int main() {
    int n, m;
    cin >> n;
    ady.resize(n + 1);
    coste.resize(n + 1);
    entra.resize(n + 1);
    bajo.resize(n + 1);
    dentro.resize(n + 1);
    for (int u = 1; u <= n; u++) cin >> coste[u];
    cin >> m;
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
    }
    for (int u = 1; u <= n; u++)
        if (!entra[u]) dfs(u);
    cout << total << " " << maneras << "\n";
}
