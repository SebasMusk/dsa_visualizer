/* ---
titulo: El tramo que más suma
problema: https://cses.fi/problemset/task/1643
original: Maximum Subarray Sum
tema: dp
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
entrada: |
  8
  -1 3 -2 5 3 -5 2 2
salida: |
  9
--- */
// La mejor suma que acaba en x: o sigue el tramo anterior, o empieza de nuevo en x.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    long long actual = a[0], mejor = a[0];
    for (int i = 1; i < n; i++) {
        actual = max(a[i], actual + a[i]);
        mejor = max(mejor, actual);
    }
    cout << mejor << "\n";
}
