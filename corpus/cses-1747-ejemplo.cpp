/* ---
titulo: Que suba hasta la cima y luego baje
problema: https://cses.fi/problemset/task/1747
original: Pyramid Array
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  bit: fenwick  # 1d cuenta list lowbit1
  x: lista  # 2d ordena parejas tuple_list
entrada: |
  6
  5 2 9 1 7 4
salida: |
  3
--- */
// De menor a mayor: cada número acaba en una de las dos puntas, y para llegar tiene que saltar a los mayores que haya en ese lado. Se lleva a la que menos cueste. Los que quedan
// por colocar se cuentan con un árbol de Fenwick.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<int> bit;

void suma(int i, int d) {
    for (; i <= n; i += i & -i) bit[i] += d;
}
int hasta(int i) {
    int s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

int main() {
    cin >> n;
    bit.resize(n + 1);
    vector<pair<int, int>> x(n);                        // {valor, sitio}
    for (int i = 0; i < n; i++) {
        cin >> x[i].first;
        x[i].second = i + 1;
        suma(i + 1, 1);
    }
    sort(x.begin(), x.end());
    long long total = 0;
    int quedan = n;
    for (auto [v, i] : x) {
        suma(i, -1);
        quedan--;
        int izq = hasta(i), der = quedan - izq;
        total += min(izq, der);
    }
    cout << total << "\n";
}
