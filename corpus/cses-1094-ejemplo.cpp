/* ---
titulo: Que no baje nunca
problema: https://cses.fi/problemset/task/1094
original: Increasing Array
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d list ordena_a_mano
entrada: |
  7
  3 2 5 1 7 6 7
salida: |
  6
--- */
// Cada número tiene que ser al menos como el anterior: se le suma justo lo que le falta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    long long pasos = 0;
    for (int i = 1; i < n; i++)
        if (a[i] < a[i - 1]) {
            pasos += a[i - 1] - a[i];
            a[i] = a[i - 1];
        }
    cout << pasos << "\n";
}
