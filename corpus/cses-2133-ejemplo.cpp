/* ---
titulo: Carreteras que se abren y se cierran
problema: https://cses.fi/problemset/task/2133
original: Dynamic Connectivity
tema: conexion
nivel: 3
autor: ejemplo
vistas:
  padre: bosque  # 1d al_padre busca_raiz identidad list raiz_igual salta
  tam: lista  # 1d cuenta list
  t: segmentos  # 2d_desigual fila_crece filas_ajenas hijos1 por_niveles recorre_fila weighted_adj
  res: lista  # 1d list
  desde: mapa  # map mapa
  hechos: pila  # 1d crece list mengua solo_el_final
entrada: |
  4 2 3
  1 2
  3 4
  1 2 3
  2 1 2
  2 4 3
salida: |
  2 1 2 3
--- */
// Un DSU sabe unir y deshacer lo último, pero no quitar una arista cualquiera. Por eso se mira todo de una vez: cada arista vive en un tramo de
// tiempo, y se cuelga de los nodos de un árbol de segmentos que lo cubren. Al bajar por el árbol se une, y al volver se deshace.
#include <bits/stdc++.h>
using namespace std;

int n, m, k, grupos;
vector<int> padre, tam;
vector<vector<pair<int, int>>> t;               // en cada nodo, las aristas que viven durante todo su tramo
vector<int> res;

int raiz(int u) {
    while (padre[u] != u) u = padre[u];
    return u;
}

void pon(int p, int l, int r, int a, int b, pair<int, int> e) {
    if (b < l || r < a) return;
    if (a <= l && r <= b) {
        t[p].push_back(e);
        return;
    }
    int c = (l + r) / 2;
    pon(2 * p, l, c, a, b, e);
    pon(2 * p + 1, c + 1, r, a, b, e);
}

void recorre(int p, int l, int r) {
    vector<int> hechos;                         // los que se han colgado aquí
    for (auto [a, b] : t[p]) {
        a = raiz(a);
        b = raiz(b);
        if (a == b) continue;
        if (tam[a] > tam[b]) swap(a, b);
        padre[a] = b;
        tam[b] += tam[a];
        grupos--;
        hechos.push_back(a);
    }
    if (l == r) res[l] = grupos;
    else {
        int c = (l + r) / 2;
        recorre(2 * p, l, c);
        recorre(2 * p + 1, c + 1, r);
    }
    while (!hechos.empty()) {                   // se deshace en orden contrario
        int a = hechos.back();
        hechos.pop_back();
        tam[padre[a]] -= tam[a];
        padre[a] = a;
        grupos++;
    }
}

int main() {
    cin >> n >> m >> k;
    grupos = n;
    padre.resize(n + 1);
    iota(padre.begin(), padre.end(), 0);
    tam.assign(n + 1, 1);
    t.resize(4 * (k + 1));
    res.resize(k + 1);
    map<pair<int, int>, int> desde;             // las abiertas, y desde cuándo
    while (m--) {
        int a, b;
        cin >> a >> b;
        desde[minmax(a, b)] = 0;
    }
    for (int i = 1; i <= k; i++) {
        int que, a, b;
        cin >> que >> a >> b;
        pair<int, int> e = minmax(a, b);
        if (que == 1) desde[e] = i;
        else {
            pon(1, 0, k, desde[e], i - 1, e);
            desde.erase(e);
        }
    }
    for (auto [e, i] : desde) pon(1, 0, k, i, k, e);
    recorre(1, 0, k);
    for (int x : res) cout << x << " ";
    cout << "\n";
}
