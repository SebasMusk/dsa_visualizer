/* ---
titulo: Sumar a un rango, preguntar por uno
problema: https://cses.fi/problemset/task/1651
original: Range Update Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  bit: fenwick  # 1d cuenta list lowbit1
  x: lista  # 1d list
entrada: |
  8 4
  3 2 4 5 1 1 5 3
  2 4
  1 2 5 1
  2 4
  2 7
salida: |
  5
  6
  5
--- */
// Un Fenwick con las diferencias: sumar u a [a, b] es +u en a y -u en b + 1, y el valor de k es la suma hasta k.
#include <bits/stdc++.h>
using namespace std;

int n, q;
vector<long long> bit;

void suma(int i, long long u) {
    for (; i <= n; i += i & -i) bit[i] += u;
}

long long hasta(int i) {
    long long s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

int main() {
    cin >> n >> q;
    bit.resize(n + 1);
    vector<long long> x(n + 1);
    for (int i = 1; i <= n; i++) cin >> x[i];
    while (q--) {
        int tipo, a, b, u;
        cin >> tipo >> a;
        if (tipo == 1) {
            cin >> b >> u;
            suma(a, u);
            suma(b + 1, -u);
        } else cout << x[a] + hasta(a) << "\n";
    }
}
