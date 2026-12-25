/* ---
titulo: El trozo que más suma dentro de un tramo
problema: https://cses.fi/problemset/task/3226
original: Subarray Sum Queries II
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  st: segmentos  # hijos1 structs
entrada: |
  7 3
  2 -3 4 -1 3 -6 5
  1 7
  2 5
  1 2
salida: |
  6
  6
  2
--- */
// De cada tramo se guardan cuatro cosas: lo que suma, su mejor comienzo, su mejor final y su mejor trozo. Al juntar dos,
// el mejor trozo está en uno, está en el otro, o es el final de uno pegado al comienzo del otro.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    long long suma = 0, ini = 0, fin = 0, mejor = 0;
};

Nodo junta(const Nodo& a, const Nodo& b) {
    return {a.suma + b.suma, max(a.ini, a.suma + b.ini), max(b.fin, b.suma + a.fin), max({a.mejor, b.mejor, a.fin + b.ini})};
}

int main() {
    int n, q, N = 1;
    cin >> n >> q;
    while (N < n) N *= 2;
    vector<Nodo> st(2 * N);
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        long long mas = max(0LL, x);
        st[N + i] = {x, mas, mas, mas};
    }
    for (int p = N - 1; p >= 1; p--) st[p] = junta(st[2 * p], st[2 * p + 1]);
    while (q--) {
        int a, b;
        cin >> a >> b;
        Nodo izq, der;                          // el orden importa: lo de la derecha se va poniendo delante
        for (int l = a - 1 + N, r = b + N; l < r; l /= 2, r /= 2) {
            if (l % 2) izq = junta(izq, st[l++]);
            if (r % 2) der = junta(st[--r], der);
        }
        cout << junta(izq, der).mejor << "\n";
    }
}
