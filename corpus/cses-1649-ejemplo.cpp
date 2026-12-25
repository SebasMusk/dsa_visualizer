/* ---
titulo: Árbol de segmentos iterativo
problema: https://cses.fi/problemset/task/1649
original: Dynamic Range Minimum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  t.s: segmentos  # clase:Tree 1d hijos1 list
entrada: |
  8 3
  5 2 7 1 9 4 6 3
  2 1 3
  1 4 8
  2 3 6
salida: |
  2
  4
--- */
// Las hojas, de n a 2n - 1, son los valores, y cada nodo guarda el mínimo de sus dos hijos. Al cambiar uno se sube hasta la raíz. Para preguntar, los dos extremos suben a
// la vez, cogiendo el nodo que se quede fuera al subir.
#include <bits/stdc++.h>
using namespace std;

template <class T>
struct Tree {
    vector<T> s;
    int n;
    Tree(int n) : s(2 * n, 1e9), n(n) {}
    void update(int pos, T val) {
        for (s[pos += n] = val; pos /= 2;)
            s[pos] = min(s[pos * 2], s[pos * 2 + 1]);
    }
    T query(int b, int e) {
        T r = 1e9;
        for (b += n, e += n; b < e; b /= 2, e /= 2) {
            if (b % 2) r = min(r, s[b++]);
            if (e % 2) r = min(r, s[--e]);
        }
        return r;
    }
};

int main() {
    int n, q;
    scanf("%d %d", &n, &q);
    Tree<int> t(n);
    for (int i = 0; i < n; i++) {
        int x;
        scanf("%d", &x);
        t.update(i, x);
    }
    while (q--) {
        int op, a, b;
        scanf("%d %d %d", &op, &a, &b);
        if (op == 1) t.update(a - 1, b);
        else printf("%d\n", t.query(a - 1, b));
    }
}
