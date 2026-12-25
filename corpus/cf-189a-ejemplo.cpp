/* ---
titulo: Cortar una cinta en el mayor número de trozos
problema: https://codeforces.com/problemset/problem/189/A
original: Cut Ribbon
tema: dp
nivel: 1
autor: ejemplo
vistas:
  largos: lista  # 1d list
  mejor: lista  # 1d list
entrada: |
  11 5 3 4
salida: |
  3
--- */
// mejor[x]: en cuántos trozos se corta una cinta de largo x, o -1 si no sale justa.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    array<int, 3> largos;
    cin >> n;
    for (int& l : largos) cin >> l;
    vector<int> mejor(n + 1, -1);
    mejor[0] = 0;
    for (int x = 1; x <= n; x++)
        for (int l : largos)
            if (l <= x && mejor[x - l] != -1) mejor[x] = max(mejor[x], mejor[x - l] + 1);
    cout << mejor[n] << "\n";
}
