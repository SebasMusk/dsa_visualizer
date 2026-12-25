/* ---
titulo: Algoritmo raro: 3n + 1
problema: https://cses.fi/problemset/task/1068
original: Weird Algorithm
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  6
salida: |
  6 3 10 5 16 8 4 2 1
--- */
// Si n es par se divide entre 2, y si es impar se cambia por 3n + 1, hasta llegar a 1.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n;
    cin >> n;
    cout << n;
    while (n != 1) {
        if (n % 2 == 0) n /= 2;
        else n = 3 * n + 1;
        cout << " " << n;
    }
    cout << "\n";
}
