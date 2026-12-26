/* ---
titulo: Sumas de tramos con un Fenwick
problema: https://cses.fi/problemset/task/1646
original: Static Range Sum Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  ft.tree: fenwick  # clase:Fenwick 1d cuenta list lowbit1
entrada: |
  8 2
  3 2 4 5 1 1 5 3
  2 4
  5 8
salida: |
  11
  10
--- */
// tree[i] guarda la suma de un trozo que acaba en i y mide lo que diga su bit más bajo, i & -i. Para sumar
// hasta i se van quitando bits; para cambiar un valor se avanza por los trozos que lo contienen.
#include <bits/stdc++.h>
using namespace std;

struct Fenwick {
    vector<long long> tree;
    Fenwick(int n) : tree(n + 1) {}
    void add(int i, long long x) {
        for (; i < (int)tree.size(); i += i & -i) tree[i] += x;
    }
    long long sum(int i) {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += tree[i];
        return s;
    }
};

int main() {
    int n, q;
    cin >> n >> q;
    Fenwick ft(n);
    for (int i = 1; i <= n; i++) {
        int x;
        cin >> x;
        ft.add(i, x);
    }
    while (q--) {
        int a, b;
        cin >> a >> b;
        cout << ft.sum(b) - ft.sum(a - 1) << "\n";
    }
}
