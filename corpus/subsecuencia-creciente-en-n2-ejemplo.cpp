/* ---
titulo: Subsecuencia creciente, en n²
tema: dp
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
  largo: lista  # 1d list
entrada: |
  7
  7 3 5 3 6 2 9
salida: |
  4
--- */
// largo[i]: la más larga que acaba en a[i]. Se alarga la mejor de las que acaban en uno menor.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n), largo(n, 1);
    for (int& x : a) cin >> x;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++)
            if (a[j] < a[i]) largo[i] = max(largo[i], largo[j] + 1);
    cout << *max_element(largo.begin(), largo.end()) << "\n";
}
