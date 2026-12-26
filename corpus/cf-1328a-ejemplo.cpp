/* ---
titulo: Cuánto falta para el siguiente múltiplo
problema: https://codeforces.com/problemset/problem/1328/A
original: Divisibility Problem
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  10 4
  13 9
  12 3
  2 7
salida: |
  2
  5
  0
  5
--- */
// El resto es lo que se pasa del múltiplo anterior. Si no es cero, hasta el siguiente falta lo que le
// queda para llegar a b.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int a, b;
        cin >> a >> b;
        int resto = a % b;
        if (resto == 0) cout << 0 << "\n";
        else cout << b - resto << "\n";
    }
}
