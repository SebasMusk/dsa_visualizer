/* ---
titulo: Fenwick: sumas que cambian
problema: https://cses.fi/problemset/task/1648
original: Dynamic Range Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  f.bit: fenwick  # clase:BIT 1d cuenta list lowbit1
  a: lista  # 1d list
entrada: |
  8 3
  3 2 4 5 1 1 5 3
  2 1 4
  1 3 1
  2 1 8
salida: |
  14
  21
--- */
// bit[i] guarda la suma de un trozo que acaba en i y mide lo que diga su bit más bajo, i & -i. Para sumar hasta i se van quitando bits; para cambiar un valor se avanza por
// los trozos que lo contienen. Las dos cosas, en log n pasos.
#include <bits/stdc++.h>
using namespace std;

struct BIT {
    int n;
    vector<long long> bit;
    BIT(int n) : n(n), bit(n + 1) {}
    void add(int i, long long x) {
        for (; i <= n; i += i & -i) bit[i] += x;
    }
    long long sum(int i) {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += bit[i];
        return s;
    }
};

int main() {
    int n, q;
    cin >> n >> q;
    BIT f(n);
    vector<int> a(n + 1);
    for (int i = 1; i <= n; i++) {
        cin >> a[i];
        f.add(i, a[i]);
    }
    while (q--) {
        int t, x, y;
        cin >> t >> x >> y;
        if (t == 1) {
            f.add(x, y - a[x]);
            a[x] = y;
        } else cout << f.sum(y) - f.sum(x - 1) << "\n";
    }
}
