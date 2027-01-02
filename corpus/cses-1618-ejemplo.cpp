/* ---
titulo: Los ceros del final de un factorial
problema: https://cses.fi/problemset/task/1618
original: Trailing Zeros
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  137
salida: |
  33
--- */
// Un cero al final es un 2 por un 5, y cincos hay menos. Los múltiplos de 5 ponen uno; los de 25, otro
// más; los de 125…
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    int ceros = 0;
    while (n > 0) {
        n /= 5;
        ceros += n;
    }
    cout << ceros << "\n";
}
