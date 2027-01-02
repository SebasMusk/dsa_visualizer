/* ---
titulo: El siguiente primo
problema: https://cses.fi/problemset/task/3396
original: Next Prime
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  3
  1
  24
  113
salida: |
  2
  29
  127
--- */
// Entre un primo y el siguiente nunca hay mucho hueco: con números de doce cifras, unos cientos. Se prueban uno a uno, y para
// saber si es primo basta con dividir hasta su raíz.
#include <bits/stdc++.h>
using namespace std;

bool primo(long long n) {
    if (n < 2) return false;
    for (long long d = 2; d * d <= n; d++) if (n % d == 0) return false;
    return true;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long n;
        cin >> n;
        n++;
        while (!primo(n)) n++;
        cout << n << "\n";
    }
}
