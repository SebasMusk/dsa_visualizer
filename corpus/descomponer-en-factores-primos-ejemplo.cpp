/* ---
titulo: Descomponer en factores primos
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  factores: lista  # 1d crece list
entrada: |
  360
salida: |
  2 2 2 3 3 5
--- */
// Se prueba a dividir por 2, 3, 4… hasta la raíz. Si al final queda algo mayor que 1, es primo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n;
    cin >> n;
    vector<int> factores;
    for (long long d = 2; d * d <= n; d++) {
        while (n % d == 0) {
            factores.push_back(d);
            n /= d;
        }
    }
    if (n > 1) factores.push_back(n);
    for (int f : factores) cout << f << " ";
    cout << "\n";
}
