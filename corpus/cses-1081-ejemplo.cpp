/* ---
titulo: El mayor divisor común de una pareja
problema: https://cses.fi/problemset/task/1081
original: Common Divisors
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  veces: lista  # 1d cuenta list
entrada: |
  5
  3 14 15 7 9
salida: |
  7
--- */
// Para cada d, del más grande al más pequeño, se cuentan sus múltiplos en la lista: con dos basta.
// Sumando n/1 + n/2 + n/3 + … salen unas n·log n vueltas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> veces(21);                  // números hasta 20; en el juez, hasta 10^6
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        veces[x]++;
    }
    for (int d = 20; d >= 1; d--) {
        int multiplos = 0;
        for (int m = d; m <= 20; m += d) multiplos += veces[m];
        if (multiplos >= 2) {
            cout << d << "\n";
            break;
        }
    }
}
