/* ---
titulo: Mínimo de un tramo con un árbol de segmentos
problema: https://cses.fi/problemset/task/1647
original: Static Range Minimum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  tree: segmentos  # 1d hijos1 list
entrada: |
  5 2
  4 8 3 6 1
  1 3
  2 5
salida: |
  3
  1
--- */
// Cada nodo guarda el mínimo de un tramo, y sus hijos, el de cada mitad. Una consulta baja solo por los
// nodos que se cortan con ella: el que cae entero dentro responde sin bajar más.
#include <bits/stdc++.h>
using namespace std;

int n, q;
vector<int> a, tree;

void build(int v, int l, int r) {
    if (l == r) {
        tree[v] = a[l];
        return;
    }
    int mid = (l + r) / 2;
    build(2 * v, l, mid);
    build(2 * v + 1, mid + 1, r);
    tree[v] = min(tree[2 * v], tree[2 * v + 1]);
}

int query(int v, int l, int r, int x, int y) {
    if (y < l || r < x) return 1e9;
    if (x <= l && r <= y) return tree[v];
    int mid = (l + r) / 2;
    return min(query(2 * v, l, mid, x, y), query(2 * v + 1, mid + 1, r, x, y));
}

int main() {
    cin >> n >> q;
    a.resize(n + 1);
    tree.resize(4 * n);
    for (int i = 1; i <= n; i++) cin >> a[i];
    build(1, 1, n);
    while (q--) {
        int x, y;
        cin >> x >> y;
        cout << query(1, 1, n, x, y) << "\n";
    }
}
