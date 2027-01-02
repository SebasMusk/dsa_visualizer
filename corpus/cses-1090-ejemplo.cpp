/* ---
titulo: La noria: parejas que no pasen de x
problema: https://cses.fi/problemset/task/1090
original: Ferris Wheel
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  pesos: lista  # 1d list ordena
entrada: |
  6 10
  7 2 3 9 5 8
salida: |
  4
--- */
// El más pesado va con el más ligero si caben juntos; si no, va solo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    long long x;
    cin >> n >> x;
    vector<long long> pesos(n);
    for (auto& p : pesos) cin >> p;
    sort(pesos.begin(), pesos.end());
    int i = 0, j = n - 1, cabinas = 0;
    while (i <= j) {
        if (pesos[i] + pesos[j] <= x) i++;
        j--;
        cabinas++;
    }
    cout << cabinas << "\n";
}
