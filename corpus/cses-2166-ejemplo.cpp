/* ---
titulo: El prefijo que más suma
problema: https://cses.fi/problemset/task/2166
original: Prefix Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  st: segmentos  # hijos1 parejas structs
entrada: |
  6 3
  2 -1 4 -9 5 3
  2 1 6
  1 4 -2
  2 2 6
salida: |
  5
  9
--- */
// Cada nodo guarda la suma de su tramo y la mejor suma empezando por su izquierda. Al juntar dos, el mejor comienzo o se
// queda en el izquierdo, o lo coge entero y sigue por el derecho.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    long long suma = 0, mejor = 0;
};

int n, q;
vector<Nodo> st;

Nodo junta(const Nodo& a, const Nodo& b) { return {a.suma + b.suma, max(a.mejor, a.suma + b.mejor)}; }

void pon(int p, int l, int r, int i, long long x) {
    if (l == r) {
        st[p] = {x, max(0LL, x)};
        return;
    }
    int m = (l + r) / 2;
    if (i <= m) pon(2 * p, l, m, i, x);
    else pon(2 * p + 1, m + 1, r, i, x);
    st[p] = junta(st[2 * p], st[2 * p + 1]);
}

Nodo pide(int p, int l, int r, int a, int b) {
    if (b < l || r < a) return {};
    if (a <= l && r <= b) return st[p];
    int m = (l + r) / 2;
    return junta(pide(2 * p, l, m, a, b), pide(2 * p + 1, m + 1, r, a, b));
}

int main() {
    cin >> n >> q;
    st.resize(4 * n);
    for (int i = 1; i <= n; i++) {
        long long x;
        cin >> x;
        pon(1, 1, n, i, x);
    }
    while (q--) {
        int que, a, b;
        cin >> que >> a >> b;
        if (que == 1) pon(1, 1, n, a, b);
        else cout << pide(1, 1, n, a, b).mejor << "\n";
    }
}
