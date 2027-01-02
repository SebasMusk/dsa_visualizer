/* ---
titulo: Tramos divisibles entre n
problema: https://cses.fi/problemset/task/1662
original: Subarray Divisibility
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  veces: lista  # 1d cuenta list
entrada: |
  5
  3 1 2 7 4
salida: |
  1
--- */
// Un tramo es divisible si empieza y acaba en sumas con el mismo resto.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> veces(n);
    veces[0] = 1;
    long long resto = 0, total = 0;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        resto = ((resto + x) % n + n) % n;      // en C++, el resto de un negativo es negativo
        total += veces[resto];
        veces[resto]++;
    }
    cout << total << "\n";
}
