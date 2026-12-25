/* ---
titulo: Repartir manzanas: estrellas y barras
problema: https://cses.fi/problemset/task/1716
original: Distributing Apples
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  fila: lista  # 1d list
entrada: |
  3 4
salida: |
  15
--- */
// Repartir m manzanas entre n niños es colocar n - 1 barras entre m estrellas: C(n + m - 1, m).
#include <bits/stdc++.h>
using namespace std;

int main() {
    const long long MOD = 1e9 + 7;
    int n, m;
    cin >> n >> m;
    vector<long long> fila(m + 1);          // la fila n del triángulo de Pascal, sobre sí misma
    fila[0] = 1;
    for (int i = 0; i < n + m - 1; i++)
        for (int j = m; j >= 1; j--)
            fila[j] = (fila[j] + fila[j - 1]) % MOD;
    cout << fila[m] << "\n";
}
