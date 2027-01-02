/* ---
titulo: Subconjuntos cuyo and es k
problema: https://cses.fi/problemset/task/3141
original: And Subset Count
tema: bits
nivel: 3
autor: ejemplo
vistas:
  c: lista  # 1d cuenta list
  pot: lista  # 1d list seguidos
entrada: |
  5
  3 1 5 3 4
salida: |
  14 11 0 3 2 1
--- */
// Primero, cuántos números tienen todos los bits de k (suma sobre los que lo contienen). Con c de esos hay 2^c - 1 subconjuntos cuyo and tiene al menos
// los bits de k; se quitan los que tienen alguno más, deshaciendo la misma suma.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    int tam = 1;
    while (tam <= n) tam *= 2;
    vector<int> c(tam), pot(n + 1, 1);
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        c[x]++;
        pot[i + 1] = pot[i] * 2 % MOD;
    }
    for (int bit = 1; bit < tam; bit *= 2)
        for (int k = 0; k < tam; k++) if (!(k & bit)) c[k] += c[k | bit];
    for (int& x : c) x = pot[x] - 1;
    for (int bit = 1; bit < tam; bit *= 2)
        for (int k = 0; k < tam; k++) if (!(k & bit)) c[k] = (c[k] - c[k | bit] + MOD) % MOD;
    for (int k = 0; k <= n; k++) cout << c[k] << " ";
    cout << "\n";
}
