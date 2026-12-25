/* ---
titulo: La suma que no sale, por tramos
problema: https://cses.fi/problemset/task/2184
original: Missing Coin Sum Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  raiz: lista  # 1d list
entrada: |
  5 3
  2 9 1 2 7
  2 4
  4 4
  1 5
salida: |
  4
  1
  6
--- */
// Si con las monedas de hasta s se llega a todo lo menor que s + 1, se mira cuánto suman TODAS las del tramo que valen como
// mucho s + 1. Si no crece, esa es la que falta; y si crece, lo hace al doble cada dos veces: son pocas vueltas.
// Las sumas por posición y valor salen de un árbol de segmentos persistente: una versión por prefijo.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int izq = 0, der = 0;
    long long suma = 0;
};

const int MAX = 16;                             // en el juez, 10^9
vector<Nodo> t(1);

int pon(int antes, int l, int r, int x) {       // una copia del camino hasta x
    int p = t.size();
    t.push_back(t[antes]);
    t[p].suma += x;
    if (l == r) return p;
    int m = (l + r) / 2;
    if (x <= m) {
        int h = pon(t[antes].izq, l, m, x);
        t[p].izq = h;
    } else {
        int h = pon(t[antes].der, m + 1, r, x);
        t[p].der = h;
    }
    return p;
}

long long hasta(int a, int b, int l, int r, long long x) {      // lo que suman los de hasta x en la versión b y no en la a
    if (x < l) return 0;
    if (r <= x) return t[b].suma - t[a].suma;
    int m = (l + r) / 2;
    return hasta(t[a].izq, t[b].izq, l, m, x) + hasta(t[a].der, t[b].der, m + 1, r, x);
}

int main() {
    int n, q;
    cin >> n >> q;
    vector<int> raiz(n + 1);
    for (int i = 1; i <= n; i++) {
        int x;
        cin >> x;
        raiz[i] = pon(raiz[i - 1], 1, MAX, x);
    }
    while (q--) {
        int a, b;
        cin >> a >> b;
        long long s = 0;
        while (true) {
            long long nueva = hasta(raiz[a - 1], raiz[b], 1, MAX, s + 1);
            if (nueva == s) break;
            s = nueva;
        }
        cout << s + 1 << "\n";
    }
}
