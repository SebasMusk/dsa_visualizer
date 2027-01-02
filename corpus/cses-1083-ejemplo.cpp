/* ---
titulo: El número que falta
problema: https://cses.fi/problemset/task/1083
original: Missing Number
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  6
  2 5 1 6 3
salida: |
  4
--- */
// La suma de 1 a n se sabe sin sumar: lo que falta para llegar a ella es el número perdido.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n, suma = 0;
    cin >> n;
    for (int i = 0; i < n - 1; i++) {
        int x;
        cin >> x;
        suma += x;
    }
    cout << n * (n + 1) / 2 - suma << "\n";
}
