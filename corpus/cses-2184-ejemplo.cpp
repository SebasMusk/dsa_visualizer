/* ---
titulo: La suma que no sale, por tramos
problema: https://cses.fi/problemset/task/2184
original: Missing Coin Sum Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  x[]: lista  # 1d list
  raiz: lista  # 1d list seguidos
  orden: lista  # 1d list ordena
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

vector<Nodo> t(1);

int pon(int antes, int l, int r, int i, int x) {      // una copia del camino hasta la hoja i
    int p = t.size();
    t.push_back(t[antes]);
    t[p].suma += x;
    if (l == r) return p;
    int m = (l + r) / 2;
    if (i <= m) {
        int h = pon(t[antes].izq, l, m, i, x);
        t[p].izq = h;
    } else {
        int h = pon(t[antes].der, m + 1, r, i, x);
        t[p].der = h;
    }
    return p;
}

long long hasta(int a, int b, int l, int r, int i) {      // lo que suman los i valores más pequeños en la versión b y no en la a
    if (i < l) return 0;
    if (r <= i) return t[b].suma - t[a].suma;
    int m = (l + r) / 2;
    return hasta(t[a].izq, t[b].izq, l, m, i) + hasta(t[a].der, t[b].der, m + 1, r, i);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    cin >> n >> q;
    vector<int> x(n), raiz(n + 1);
    for (int& v : x) cin >> v;
    vector<int> orden = x;                      // los valores, numerados de menor a mayor
    sort(orden.begin(), orden.end());
    orden.erase(unique(orden.begin(), orden.end()), orden.end());
    int N = orden.size();
    auto numero = [&](long long v) { return int(upper_bound(orden.begin(), orden.end(), v) - orden.begin()); };
    for (int i = 0; i < n; i++) raiz[i + 1] = pon(raiz[i], 1, N, numero(x[i]), x[i]);
    while (q--) {
        int a, b;
        cin >> a >> b;
        long long s = 0;
        while (true) {
            long long nueva = hasta(raiz[a - 1], raiz[b], 1, N, numero(s + 1));
            if (nueva == s) break;
            s = nueva;
        }
        cout << s + 1 << "\n";
    }
}
