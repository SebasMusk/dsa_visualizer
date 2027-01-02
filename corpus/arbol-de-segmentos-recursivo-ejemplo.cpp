/* ---
titulo: Árbol de segmentos recursivo
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  t: segmentos  # 1d hijos1 list
entrada: |
  6 3
  4 1 5 2 6 3
  2 5
  1 6
  3 3
salida: |
  14
  21
  5
--- */
// Cada nodo guarda la suma de un tramo, y sus hijos, la de cada mitad. Una consulta baja solo por los nodos que se cortan con ella: el que cae entero dentro responde sin
// bajar más. En cada nivel se miran cuatro como mucho.
#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
int n, q;
long long a[N], t[4 * N];

void build(int v, int l, int r) {
    if (l == r) {
        t[v] = a[l];
        return;
    }
    int m = (l + r) / 2;
    build(2 * v, l, m);
    build(2 * v + 1, m + 1, r);
    t[v] = t[2 * v] + t[2 * v + 1];
}

long long query(int v, int l, int r, int x, int y) {
    if (y < l || r < x) return 0;
    if (x <= l && r <= y) return t[v];
    int m = (l + r) / 2;
    return query(2 * v, l, m, x, y) + query(2 * v + 1, m + 1, r, x, y);
}

int main() {
    cin >> n >> q;
    for (int i = 1; i <= n; i++) cin >> a[i];
    build(1, 1, n);
    while (q--) {
        int x, y;
        cin >> x >> y;
        cout << query(1, 1, n, x, y) << "\n";
    }
}
