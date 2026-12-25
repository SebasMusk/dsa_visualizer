/* ---
titulo: Sin vecinos seguidos
problema: https://cses.fi/problemset/task/1070
original: Permutations
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  p: lista  # 1d crece list
entrada: |
  7
salida: |
  2 4 6 1 3 5 7
--- */
// Primero los pares y luego los impares: solo se tocan números que se llevan 2, salvo en la unión.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    if (n == 2 || n == 3) {
        cout << "NO SOLUTION\n";
        return 0;
    }
    vector<int> p;
    for (int x = 2; x <= n; x += 2) p.push_back(x);
    for (int x = 1; x <= n; x += 2) p.push_back(x);
    for (int x : p) cout << x << " ";
    cout << "\n";
}
