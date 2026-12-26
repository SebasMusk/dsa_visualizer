/* ---
titulo: Tríos que van de mayor a menor
problema: https://codeforces.com/problemset/problem/61/E
original: Enemy is weak
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  bit: fenwick  # 1d cuenta list lowbit1
  a: lista  # 1d list
  orden: lista  # 1d list ordena
entrada: |
  6
  9 4 7 2 5 1
salida: |
  10
--- */
// Se cuenta por el de en medio: los mayores que tiene delante por los menores que tiene detrás. Con un Fenwick en el que se van apuntando los que ya han pasado salen los dos.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<int> bit;

void suma(int i) {
    for (; i <= n; i += i & -i) bit[i]++;
}
int hasta(int i) {
    int s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

int main() {
    cin >> n;
    vector<int> a(n), orden;
    for (int& x : a) cin >> x;
    orden = a;
    sort(orden.begin(), orden.end());
    bit.resize(n + 1);
    long long trios = 0;
    for (int i = 0; i < n; i++) {
        int k = lower_bound(orden.begin(), orden.end(), a[i]) - orden.begin() + 1;      // qué puesto ocupa, del 1 al n
        int menores = hasta(k), mayores = i - menores;                                  // de los que ya han pasado
        trios += (long long)mayores * (k - 1 - menores);
        suma(k);
    }
    cout << trios << "\n";
}
