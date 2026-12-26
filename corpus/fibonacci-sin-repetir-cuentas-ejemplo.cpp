/* ---
titulo: Fibonacci sin repetir cuentas
tema: dp
nivel: 1
autor: ejemplo
vistas:
  memoria: mapa  # map mapa
entrada: |
  7
salida: |
  13
--- */
// La recursión sola repite las mismas llamadas una y otra vez. Con una memoria, cada valor se calcula una
// vez.
#include <bits/stdc++.h>
using namespace std;

map<int, long long> memoria = {{0, 0}, {1, 1}};

long long fib(int n) {
    if (!memoria.count(n)) memoria[n] = fib(n - 1) + fib(n - 2);
    return memoria[n];
}

int main() {
    int n;
    cin >> n;
    cout << fib(n) << "\n";
}
