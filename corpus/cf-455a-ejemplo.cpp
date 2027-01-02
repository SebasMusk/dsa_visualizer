/* ---
titulo: Quedarse con un número y perder sus vecinos
problema: https://codeforces.com/problemset/problem/455/A
original: Boredom
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  cuantos: lista  # 1d cuenta list
  mejor: lista  # 1d list
entrada: |
  9
  1 2 1 3 2 2 2 2 5
salida: |
  15
--- */
// Quedarse con los x da x puntos por cada uno, pero prohíbe los x - 1: o se cogen los x, o se deja todo
// como estaba.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    int tope = *max_element(a.begin(), a.end());
    vector<long long> cuantos(tope + 1), mejor(tope + 1);
    for (int x : a) cuantos[x]++;
    mejor[1] = cuantos[1];
    for (int x = 2; x <= tope; x++) mejor[x] = max(mejor[x - 1], mejor[x - 2] + x * cuantos[x]);
    cout << mejor[tope] << "\n";
}
