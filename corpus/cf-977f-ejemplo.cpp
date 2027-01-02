/* ---
titulo: La subsecuencia más larga de números seguidos
problema: https://codeforces.com/problemset/problem/977/F
original: Consecutive Subsequence
tema: dp
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  largo: mapa  # map mapa
entrada: |
  8
  3 6 4 7 5 4 8 6
salida: |
  4
  1 3 5 8
--- */
// largo[x]: cuánto mide la mejor que acaba en el valor x. Cada x que llega alarga la que acababa en x - 1.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    map<int, int> largo;
    int fin = 0;
    for (int& x : a) {
        cin >> x;
        largo[x] = largo[x - 1] + 1;
        if (largo[x] > largo[fin]) fin = x;
    }
    cout << largo[fin] << "\n";
    int toca = fin - largo[fin] + 1;            // con el final y el largo se sabe dónde empieza
    for (int i = 0; i < n; i++)
        if (a[i] == toca) {
            cout << i + 1 << " ";
            toca++;
        }
}
