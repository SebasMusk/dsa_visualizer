/* ---
titulo: Inversos: dividir con módulo
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  inv: lista  # 1d list
entrada: |
  11 10
salida: |
  1 6 4 3 9 2 8 7 5 10
--- */
// inv[i] sale del inverso de MOD % i, que es más pequeño y ya está hecho.
// Con ellos, a / b módulo un primo es a · inv[b].
#include <bits/stdc++.h>
using namespace std;

int main() {
    int mod, n;
    cin >> mod >> n;
    vector<long long> inv(n + 1);
    inv[1] = 1;
    for (int i = 2; i <= n; i++) inv[i] = (mod - mod / i) * inv[mod % i] % mod;
    for (int i = 1; i <= n; i++) cout << inv[i] << " ";
    cout << "\n";
}
