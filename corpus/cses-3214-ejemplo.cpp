/* ---
titulo: Dos jarras: ¿se pueden medir x litros?
problema: https://cses.fi/problemset/task/3214
original: Water Containers Queries
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  8 6 4
  8 6 5
  3 7 1
  4 9 6
salida: |
  YES
  NO
  YES
  NO
--- */
// Con dos jarras de a y b litros, llenando, vaciando y pasando de una a otra, sale cualquier múltiplo de
// su máximo común divisor, y nada más. Y tiene que caber.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    while (n--) {
        long long a, b, x;
        cin >> a >> b >> x;
        bool se_puede = x <= a && x % gcd(a, b) == 0;
        cout << (se_puede ? "YES" : "NO") << "\n";
    }
}
