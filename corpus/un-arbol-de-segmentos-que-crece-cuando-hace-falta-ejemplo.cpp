/* ---
titulo: Un árbol de segmentos que crece cuando hace falta
tema: rangos
nivel: 3
autor: ejemplo
vistas:
entrada: |
  6
  + 3
  + 10
  ? 1 8
  + 4
  + 10
  ? 4 12
salida: |
  1
  3
--- */
// Con números hasta mil millones no cabe un árbol entero. Pero solo hacen falta los nodos por los que se pasa: se crean
// al llegar a ellos, y los hijos de cada uno se guardan aparte. El 0 es «aquí no hay nada».
#include <bits/stdc++.h>
using namespace std;

const int N = 200005 * 31, MAX = 16;            // en el juez, MAX = 1e9
int izq[N], der[N], cuantos[N], nodos;

void pon(int& t, int l, int r, int x) {
    if (!t) t = ++nodos;
    cuantos[t]++;
    if (l == r) return;
    int m = (l + r) / 2;
    if (x <= m) pon(izq[t], l, m, x);
    else pon(der[t], m + 1, r, x);
}

int cuenta(int t, int l, int r, int a, int b) { // cuántos hay entre a y b
    if (!t || b < l || r < a) return 0;
    if (a <= l && r <= b) return cuantos[t];
    int m = (l + r) / 2;
    return cuenta(izq[t], l, m, a, b) + cuenta(der[t], m + 1, r, a, b);
}

int main() {
    int q, raiz = 0;
    cin >> q;
    while (q--) {
        char que;
        int a, b;
        cin >> que >> a;
        if (que == '+') {
            pon(raiz, 1, MAX, a);
        } else {
            cin >> b;
            cout << cuenta(raiz, 1, MAX, a, b) << "\n";
        }
    }
}
