/* ---
titulo: El trozo que más suma, con largo entre a y b
problema: https://cses.fi/problemset/task/1644
original: Maximum Subarray Sum II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  pre: lista  # 1d cuenta list
  ventana: lista  # 1d crece set
entrada: |
  8 2 4
  -1 3 -2 5 3 -5 2 2
salida: |
  9
--- */
// La suma de un trozo es una resta de prefijos. Para cada final hace falta el prefijo menor de entre los que dejan un
// largo permitido: esa ventana se mueve con el final, y un multiset da siempre su mínimo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, a, b;
    cin >> n >> a >> b;
    vector<long long> pre(n + 1);
    for (int i = 1; i <= n; i++) {
        cin >> pre[i];
        pre[i] += pre[i - 1];
    }
    multiset<long long> ventana;
    long long mejor = LLONG_MIN;
    for (int i = a; i <= n; i++) {
        ventana.insert(pre[i - a]);
        if (i > b) ventana.erase(ventana.find(pre[i - b - 1]));
        mejor = max(mejor, pre[i] - *ventana.begin());
    }
    cout << mejor << "\n";
}
