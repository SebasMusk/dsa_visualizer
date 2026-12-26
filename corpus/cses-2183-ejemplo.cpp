/* ---
titulo: La menor suma que no se puede pagar
problema: https://cses.fi/problemset/task/2183
original: Missing Coin Sum
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  monedas: lista  # 1d list ordena
entrada: |
  6
  2 9 1 2 7 30
salida: |
  6
--- */
// Si se puede pagar todo hasta `hasta`, una moneda de hasta + 1 o menos lo amplía. Una mayor deja un
// hueco.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> monedas(n);
    for (auto& x : monedas) cin >> x;
    sort(monedas.begin(), monedas.end());
    long long hasta = 0;
    for (long long x : monedas) {
        if (x > hasta + 1) break;
        hasta += x;
    }
    cout << hasta + 1 << "\n";
}
