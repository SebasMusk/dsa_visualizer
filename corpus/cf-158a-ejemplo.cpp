/* ---
titulo: Quién pasa a la siguiente ronda
problema: https://codeforces.com/problemset/problem/158/A
original: Next Round
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
entrada: |
  8 4
  10 9 9 7 7 7 5 0
salida: |
  6
--- */
// Vienen de mayor a menor nota. Pasa quien llega a la nota del que va en la posición k, si no es un cero.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    int pasan = 0;
    for (int x : a)
        if (x > 0 && x >= a[k - 1]) pasan++;
    cout << pasan << "\n";
}
