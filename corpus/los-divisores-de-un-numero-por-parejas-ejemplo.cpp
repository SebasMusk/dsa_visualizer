/* ---
titulo: Los divisores de un número, por parejas
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  bajos: lista  # 1d crece list
  altos: lista  # 1d crece list revuelve
entrada: |
  36
salida: |
  1 2 3 4 6 9 12 18 36
--- */
// Los divisores van por parejas, d y x / d: basta con mirar hasta la raíz de x.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long x;
    cin >> x;
    vector<long long> bajos, altos;
    for (long long d = 1; d * d <= x; d++) {
        if (x % d != 0) continue;
        bajos.push_back(d);
        if (d * d != x) altos.push_back(x / d);
    }
    reverse(altos.begin(), altos.end());
    for (long long d : bajos) cout << d << " ";
    for (long long d : altos) cout << d << " ";
    cout << "\n";
}
