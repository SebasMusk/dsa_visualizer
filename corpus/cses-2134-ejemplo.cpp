/* ---
titulo: El máximo de un camino: descomposición en caminos pesados
problema: https://cses.fi/problemset/task/2134
original: Path Queries II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  adj: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: lista  # 1d list
  hondo: lista  # 1d list
  tam: lista  # 1d cuenta list
  cabeza: lista  # 1d list
  pos: lista  # 1d list
  t: segmentos  # 1d hijos1 list
  valor: lista  # 1d list
entrada: |
  7 3
  2 4 1 3 3 6 5
  1 2
  1 3
  2 4
  2 5
  3 6
  6 7
  2 5 3
  1 2 1
  2 4 5
salida: |
  4 3
--- */
// Cada nodo sigue por su hijo más grande: así, de cualquier nodo a la raíz se cambia de cadena pocas veces.
// Cada cadena ocupa un tramo seguido de un árbol de segmentos.
#include <bits/stdc++.h>
using namespace std;

int n, q, reloj = 0;
vector<vector<int>> adj;
vector<int> padre, hondo, tam, cabeza, pos, t;

void mide(int u, int p) {
    padre[u] = p;
    hondo[u] = hondo[p] + 1;
    tam[u] = 1;
    for (int v : adj[u]) {
        if (v == p) continue;
        mide(v, u);
        tam[u] += tam[v];
    }
}

void corta(int u, int c) {                  // c: el primero de su cadena
    cabeza[u] = c;
    pos[u] = reloj++;
    int pesado = 0;
    for (int v : adj[u])
        if (v != padre[u] && (!pesado || tam[v] > tam[pesado])) pesado = v;
    if (!pesado) return;
    corta(pesado, c);
    for (int v : adj[u])
        if (v != padre[u] && v != pesado) corta(v, v);
}

void pon(int i, int x) {
    for (t[i += n] = x; i > 1; i /= 2) t[i / 2] = max(t[i], t[i ^ 1]);
}

int maximo(int l, int r) {                  // de l a r, los dos incluidos
    int m = 0;
    for (l += n, r += n + 1; l < r; l /= 2, r /= 2) {
        if (l & 1) m = max(m, t[l++]);
        if (r & 1) m = max(m, t[--r]);
    }
    return m;
}

int main() {
    cin >> n >> q;
    adj.resize(n + 1);
    for (auto* v : {&padre, &hondo, &tam, &cabeza, &pos}) v->resize(n + 1);
    t.resize(2 * n);
    vector<int> valor(n + 1);
    for (int u = 1; u <= n; u++) cin >> valor[u];
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    mide(1, 0);
    corta(1, 1);
    for (int u = 1; u <= n; u++) pon(pos[u], valor[u]);
    while (q--) {
        int tipo, a, b;
        cin >> tipo >> a >> b;
        if (tipo == 1) {
            pon(pos[a], b);
            continue;
        }
        int m = 0;
        while (cabeza[a] != cabeza[b]) {    // sube el que tiene la cabeza más honda
            if (hondo[cabeza[a]] < hondo[cabeza[b]]) swap(a, b);
            m = max(m, maximo(pos[cabeza[a]], pos[a]));
            a = padre[cabeza[a]];
        }
        if (pos[a] > pos[b]) swap(a, b);
        cout << max(m, maximo(pos[a], pos[b])) << " ";
    }
    cout << "\n";
}
